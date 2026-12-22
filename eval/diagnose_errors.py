"""Analyze lm-eval outputs for BILGEM Turkish benchmarks and generate error diagnostics."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import re
import sys
from typing import Any, Dict, List, Optional, Tuple

# Ensure local utils can be imported regardless of current working directory.
_TASK_DIR = Path(__file__).resolve().parent / "tasks" / "bilgem_tr"
if str(_TASK_DIR) not in sys.path:
    sys.path.insert(0, str(_TASK_DIR))

import utils as task_utils  # noqa: E402

OFFICIAL_BILGE_9B_SCORES: Dict[str, float] = {
    "bilgem_arc_challenge_tr": 54.35,
    "bilgem_gsm8k_tr": 51.48,
    "bilgem_hellaswag_tr": 58.40,
    "bilgem_piqa_tr": 72.91,
}
OFFICIAL_BILGE_AVG = 59.29

TASK_DISPLAY_NAMES: Dict[str, str] = {
    "bilgem_arc_challenge_tr": "ARC-Challenge-TR",
    "bilgem_gsm8k_tr": "GSM8K-TR",
    "bilgem_hellaswag_tr": "Hellaswag-TR",
    "bilgem_piqa_tr": "PIQA-TR",
}

MC_CHOICE_EXTRACTORS = {
    "bilgem_arc_challenge_tr": task_utils.arc_doc_to_choice,
    "bilgem_hellaswag_tr": task_utils.hellaswag_doc_to_choice,
    "bilgem_piqa_tr": task_utils.piqa_doc_to_choice,
}

MC_TEXT_EXTRACTORS = {
    "bilgem_arc_challenge_tr": task_utils.arc_doc_to_text,
    "bilgem_hellaswag_tr": task_utils.hellaswag_doc_to_text,
    "bilgem_piqa_tr": task_utils.piqa_doc_to_text,
}


def find_latest_results_file(results_dir: Path) -> Optional[Path]:
    """Locate the newest lm-eval results JSON file under results_dir."""
    candidates = sorted(
        results_dir.rglob("results*.json"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    return candidates[0] if candidates else None


def find_sample_files(results_dir: Path) -> Dict[str, Path]:
    """Map each known task name to its newest samples_*.jsonl file."""
    found: Dict[str, Path] = {}
    all_files = sorted(
        results_dir.rglob("samples_*.jsonl"),
        key=lambda p: p.stat().st_mtime,
        reverse=True,
    )
    for task_name in TASK_DISPLAY_NAMES:
        for path in all_files:
            if task_name in path.name:
                found[task_name] = path
                break
    return found


def _extract_primary_metric(task_name: str, metrics: Dict[str, Any]) -> Tuple[Optional[float], str]:
    """Extract the primary percentage score (0-100) and metric label from lm-eval results."""
    if task_name == "bilgem_gsm8k_tr":
        preferred = [
            "exact_match,strict-match",
            "exact_match,flexible-extract",
            "exact_match,none",
            "exact_match",
        ]
    else:
        preferred = [
            "acc_norm,none",
            "acc_norm",
            "acc,none",
            "acc",
        ]
    for key in preferred:
        if key in metrics and isinstance(metrics[key], (int, float)):
            return round(float(metrics[key]) * 100.0, 2), key
    return None, "missing"


def build_score_comparison(results_payload: Optional[Dict[str, Any]]) -> Dict[str, Any]:
    """Build per-task and average comparison against published Bilge-9B-base scores."""
    task_results = (results_payload or {}).get("results", {})
    rows: List[Dict[str, Any]] = []
    reproduced_vals: List[float] = []

    for task_name, display_name in TASK_DISPLAY_NAMES.items():
        raw_metrics = task_results.get(task_name, {})
        score, metric_key = _extract_primary_metric(task_name, raw_metrics)
        official = OFFICIAL_BILGE_9B_SCORES[task_name]
        delta = round(score - official, 2) if score is not None else None
        if score is not None:
            reproduced_vals.append(score)
        rows.append(
            {
                "task": task_name,
                "display_name": display_name,
                "metric_key": metric_key,
                "reproduced": score,
                "official_bilge_9b": official,
                "delta": delta,
            }
        )

    reproduced_avg = (
        round(sum(reproduced_vals) / len(reproduced_vals), 2)
        if len(reproduced_vals) == len(TASK_DISPLAY_NAMES)
        else None
    )
    avg_delta = round(reproduced_avg - OFFICIAL_BILGE_AVG, 2) if reproduced_avg is not None else None
    return {
        "tasks": rows,
        "reproduced_avg": reproduced_avg,
        "official_avg": OFFICIAL_BILGE_AVG,
        "avg_delta": avg_delta,
    }


def _load_jsonl(path: Path) -> List[Dict[str, Any]]:
    records: List[Dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as handle:
        for line in handle:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


def _extract_response_text(record: Dict[str, Any]) -> str:
    resps = record.get("resps", [])
    if not resps:
        return ""
    first = resps[0]
    if isinstance(first, list) and first:
        return str(first[0])
    return str(first)


def _normalize_num_str(value: Any) -> str:
    text = str(value).strip().replace(",", "").replace("$", "")
    if text.endswith("."):
        text = text[:-1]
    return text.strip()


def _gold_in_text(gold_num: str, text: str) -> bool:
    if not gold_num or not text:
        return False
    norm_gold = _normalize_num_str(gold_num)
    if not norm_gold:
        return False
    pattern = rf"(?<![0-9.]){re.escape(norm_gold)}(?![0-9.])"
    return re.search(pattern, text.replace(",", "")) is not None


def _length_bucket(word_count: int) -> str:
    if word_count < 30:
        return "<30_words"
    if word_count <= 60:
        return "30_60_words"
    return ">60_words"


def _step_bucket(step_count: int) -> str:
    if step_count <= 3:
        return "1_3_steps"
    if step_count <= 5:
        return "4_5_steps"
    return "6plus_steps"


def analyze_gsm8k_samples(sample_path: Path) -> Dict[str, Any]:
    """Categorize GSM8K-TR outputs into strict, format, truncation, and reasoning errors."""
    raw_records = _load_jsonl(sample_path)
    grouped: Dict[Any, Dict[str, Dict[str, Any]]] = defaultdict(dict)
    for idx, rec in enumerate(raw_records):
        doc_id = rec.get("doc_id", idx)
        filt = rec.get("filter", "default")
        grouped[doc_id][filt] = rec

    taxonomy = Counter()
    by_q_len: Dict[str, Dict[str, int]] = defaultdict(lambda: {"total": 0, "correct": 0})
    by_steps: Dict[str, Dict[str, int]] = defaultdict(lambda: {"total": 0, "correct": 0})
    failure_examples: List[Dict[str, Any]] = []

    for doc_id, filter_map in grouped.items():
        strict_rec = (
            filter_map.get("strict-match")
            or filter_map.get("none")
            or filter_map.get("default")
            or next(iter(filter_map.values()))
        )
        flex_rec = filter_map.get("flexible-extract")

        doc = strict_rec.get("doc", {})
        question = str(doc.get("question translated") or doc.get("question") or "").strip()
        gold_answer = _normalize_num_str(doc.get("gold_answer") or strict_rec.get("target", "").split("####")[-1])
        answer_text = str(doc.get("answer translated") or doc.get("answer") or "")
        step_lines = [ln for ln in answer_text.splitlines() if ln.strip() and not ln.strip().startswith("####")]
        step_count = max(len(step_lines), 1)
        q_words = len(question.split())

        response = _extract_response_text(strict_rec)
        strict_score = float(strict_rec.get("exact_match", 0.0))
        flex_score = float(flex_rec.get("exact_match", 0.0)) if flex_rec else 0.0

        is_strict_correct = strict_score >= 0.5
        if is_strict_correct:
            bucket = "correct_strict"
        elif flex_score >= 0.5 or _gold_in_text(gold_answer, response):
            bucket = "format_or_extraction_failure"
        elif (not response.strip()) or (
            "####" not in response and not response.rstrip().endswith((".", "!", "?"))
        ):
            bucket = "truncation_or_empty_failure"
        else:
            bucket = "reasoning_or_arithmetic_failure"

        taxonomy[bucket] += 1

        q_bkt = _length_bucket(q_words)
        s_bkt = _step_bucket(step_count)
        by_q_len[q_bkt]["total"] += 1
        by_steps[s_bkt]["total"] += 1
        if is_strict_correct:
            by_q_len[q_bkt]["correct"] += 1
            by_steps[s_bkt]["correct"] += 1
        elif len(failure_examples) < 15:
            failure_examples.append(
                {
                    "doc_id": doc_id,
                    "bucket": bucket,
                    "question": question[:300],
                    "gold_answer": gold_answer,
                    "response": response[:400],
                }
            )

    total = sum(taxonomy.values())

    def _acc_summary(buckets: Dict[str, Dict[str, int]]) -> Dict[str, Any]:
        out: Dict[str, Any] = {}
        for k, v in buckets.items():
            acc = round(100.0 * v["correct"] / v["total"], 2) if v["total"] else 0.0
            out[k] = {"total": v["total"], "correct": v["correct"], "acc_pct": acc}
        return out

    return {
        "total": total,
        "taxonomy": dict(taxonomy),
        "taxonomy_pct": {
            k: round(100.0 * v / total, 2) if total else 0.0 for k, v in taxonomy.items()
        },
        "accuracy_by_question_length": _acc_summary(by_q_len),
        "accuracy_by_solution_steps": _acc_summary(by_steps),
        "sample_failures": failure_examples,
    }


def _parse_mc_logprobs(resps: List[Any]) -> List[float]:
    """Parse log-likelihoods from lm-eval multiple_choice resps field."""
    scores: List[float] = []
    for item in resps:
        val = item
        while isinstance(val, list) and val and isinstance(val[0], list):
            val = val[0]
        if isinstance(val, list) and val:
            scores.append(float(val[0]))
        elif isinstance(val, (int, float)):
            scores.append(float(val))
    return scores


def analyze_mc_samples(task_name: str, sample_path: Path) -> Dict[str, Any]:
    """Analyze multiple-choice errors, near-misses, gold ranks, and high-confidence mistakes."""
    records = _load_jsonl(sample_path)
    choice_fn = MC_CHOICE_EXTRACTORS[task_name]
    text_fn = MC_TEXT_EXTRACTORS[task_name]

    total = 0
    correct_raw = 0
    correct_norm = 0
    margin_buckets = Counter()
    gold_ranks = Counter()
    high_conf_errors: List[Dict[str, Any]] = []

    for idx, rec in enumerate(records):
        doc = rec.get("doc", {})
        try:
            choices = choice_fn(doc)
            prompt_text = text_fn(doc)
        except Exception:
            choices = []
            prompt_text = str(doc.get("question") or doc.get("goal_tr") or "")

        lls = _parse_mc_logprobs(rec.get("resps", []))
        if not lls:
            continue
        if not choices or len(choices) != len(lls):
            choices = [f"choice_{i}" for i in range(len(lls))]

        target_raw = rec.get("target")
        gold_idx = int(target_raw) if target_raw is not None else 0
        if gold_idx < 0 or gold_idx >= len(lls):
            continue

        norm_lls = [ll / max(len(ch), 1) for ll, ch in zip(lls, choices)]
        pred_raw = max(range(len(lls)), key=lambda i: lls[i])
        pred_norm = max(range(len(norm_lls)), key=lambda i: norm_lls[i])

        total += 1
        if pred_raw == gold_idx:
            correct_raw += 1
        if pred_norm == gold_idx:
            correct_norm += 1
        else:
            sorted_indices = sorted(range(len(norm_lls)), key=lambda i: norm_lls[i], reverse=True)
            rank = sorted_indices.index(gold_idx) + 1
            gold_ranks[f"rank_{rank}"] += 1

            margin = norm_lls[pred_norm] - norm_lls[gold_idx]
            if margin < 0.05:
                margin_buckets["near_miss (<0.05)"] += 1
            elif margin < 0.25:
                margin_buckets["close (<0.25)"] += 1
            else:
                margin_buckets["clear_miss (>=0.25)"] += 1

            high_conf_errors.append(
                {
                    "doc_id": rec.get("doc_id", idx),
                    "margin": round(margin, 4),
                    "gold_rank": rank,
                    "prompt": prompt_text[:240],
                    "gold_choice": choices[gold_idx][:180],
                    "predicted_choice": choices[pred_norm][:180],
                }
            )

    high_conf_errors.sort(key=lambda x: x["margin"], reverse=True)
    return {
        "total": total,
        "acc_pct": round(100.0 * correct_raw / total, 2) if total else 0.0,
        "acc_norm_pct": round(100.0 * correct_norm / total, 2) if total else 0.0,
        "num_errors": total - correct_norm,
        "margin_buckets": dict(margin_buckets),
        "gold_ranks_on_errors": dict(gold_ranks),
        "top_high_confidence_errors": high_conf_errors[:10],
    }


def build_recommendations(summary: Dict[str, Any]) -> List[str]:
    """Generate Phase 2 training recommendations grounded in observed error buckets."""
    recs: List[str] = []
    gsm = summary.get("gsm8k_diagnostics")
    if gsm and gsm.get("total", 0) > 0:
        pct = gsm["taxonomy_pct"]
        fmt_pct = pct.get("format_or_extraction_failure", 0.0)
        trunc_pct = pct.get("truncation_or_empty_failure", 0.0)
        reas_pct = pct.get("reasoning_or_arithmetic_failure", 0.0)
        if fmt_pct >= 5.0:
            recs.append(
                f"GSM8K-TR has {fmt_pct:.1f}% format/extraction failures: lightweight Chat/Instruct SFT with strict '#### <answer>' supervision can unlock immediate points without altering core reasoning."
            )
        if trunc_pct >= 5.0:
            recs.append(
                f"GSM8K-TR has {trunc_pct:.1f}% truncation/empty failures: ensure stop tokens and max_gen_toks >= 512, and train concise step-by-step Turkish CoT."
            )
        if reas_pct >= 15.0:
            recs.append(
                f"GSM8K-TR has {reas_pct:.1f}% reasoning/arithmetic failures: apply Google Sleep Consolidation (frozen base + math LoRA expert) combined with verified Dreaming (ReST-EM / GRPO on BILGE math training data)."
            )

    mc = summary.get("mc_diagnostics", {})
    near_miss_tasks = []
    clear_miss_tasks = []
    for task_name, stats in mc.items():
        errs = stats.get("num_errors", 0)
        if errs <= 0:
            continue
        near = stats.get("margin_buckets", {}).get("near_miss (<0.05)", 0)
        clear = stats.get("margin_buckets", {}).get("clear_miss (>=0.25)", 0)
        if near / errs >= 0.35:
            near_miss_tasks.append(TASK_DISPLAY_NAMES.get(task_name, task_name))
        if clear / errs >= 0.40:
            clear_miss_tasks.append(TASK_DISPLAY_NAMES.get(task_name, task_name))

    if near_miss_tasks:
        recs.append(
            f"High near-miss rate (<0.05 norm logprob margin) on {', '.join(near_miss_tasks)}: prioritize calibration-preserving Sleep Consolidation or DPO/choice-margin tuning while avoiding destructive full-weight updates."
        )
    if clear_miss_tasks:
        recs.append(
            f"Substantial clear misses (>=0.25 margin) on {', '.join(clear_miss_tasks)}: supplement with domain knowledge rehearsal (e.g., BILGE-Wiki-Tr-Plus science/world-knowledge QA) during the Sleep Consolidation mix."
        )
    if not recs:
        recs.append(
            "Run full lm-eval with --log_samples across all 4 tasks to populate sample-level diagnostics and calibrate Phase 2."
        )
    return recs


def render_markdown_report(summary: Dict[str, Any]) -> str:
    """Format diagnostics_summary into a concise markdown report."""
    lines: List[str] = [
        "# BILGEM-AI Turkish Benchmark Diagnostics Report",
        "",
        "## 1. Score Comparison vs Published `Bilge-9B-base`",
        "",
        "| Benchmark | Metric | Reproduced | Bilge-9B-base (Official) | Delta |",
        "| :--- | :--- | ---: | ---: | ---: |",
    ]
    comp = summary["score_comparison"]
    for row in comp["tasks"]:
        rep = f"{row['reproduced']:.2f}" if row["reproduced"] is not None else "-"
        off = f"{row['official_bilge_9b']:.2f}"
        dlt = f"{row['delta']:+.2f}" if row["delta"] is not None else "-"
        lines.append(f"| {row['display_name']} | `{row['metric_key']}` | {rep} | {off} | {dlt} |")

    rep_avg = f"{comp['reproduced_avg']:.2f}" if comp["reproduced_avg"] is not None else "-"
    avg_dlt = f"{comp['avg_delta']:+.2f}" if comp["avg_delta"] is not None else "-"
    lines.append(
        f"| **Average (4 tasks)** | - | **{rep_avg}** | **{comp['official_avg']:.2f}** | **{avg_dlt}** |"
    )

    gsm = summary.get("gsm8k_diagnostics")
    if gsm:
        lines.extend(["", "## 2. GSM8K-TR Error Anatomy", ""])
        lines.append(f"Total evaluated samples: **{gsm['total']}**")
        lines.append("")
        lines.append("| Error Bucket | Count | Share (%) |")
        lines.append("| :--- | ---: | ---: |")
        for bucket, count in gsm["taxonomy"].items():
            pct = gsm["taxonomy_pct"].get(bucket, 0.0)
            lines.append(f"| `{bucket}` | {count} | {pct:.2f}% |")

        lines.extend(["", "### Accuracy by Solution Step Count", "", "| Step Bucket | Correct / Total | Accuracy (%) |", "| :--- | ---: | ---: |"])
        for bkt, stats in gsm["accuracy_by_solution_steps"].items():
            lines.append(f"| `{bkt}` | {stats['correct']} / {stats['total']} | {stats['acc_pct']:.2f}% |")

        lines.extend(["", "### Accuracy by Question Length", "", "| Length Bucket | Correct / Total | Accuracy (%) |", "| :--- | ---: | ---: |"])
        for bkt, stats in gsm["accuracy_by_question_length"].items():
            lines.append(f"| `{bkt}` | {stats['correct']} / {stats['total']} | {stats['acc_pct']:.2f}% |")

        if gsm["sample_failures"]:
            lines.extend(["", "### Sample Failures (up to 15)", ""])
            for item in gsm["sample_failures"]:
                lines.append(
                    f"- **doc {item['doc_id']} (`{item['bucket']}`)** | Gold: `{item['gold_answer']}` | Q: {item['question']}"
                )
                lines.append(f"  - Model output: `{item['response']}`")

    mc = summary.get("mc_diagnostics", {})
    if mc:
        lines.extend(["", "## 3. Multiple-Choice Error Margin & Rank Analysis", ""])
        for task_name, stats in mc.items():
            display = TASK_DISPLAY_NAMES.get(task_name, task_name)
            lines.append(
                f"### {display} (n={stats['total']}, acc={stats['acc_pct']:.2f}%, acc_norm={stats['acc_norm_pct']:.2f}%, errors={stats['num_errors']})"
            )
            lines.append("")
            lines.append("| Margin Bucket | Count |")
            lines.append("| :--- | ---: |")
            for k, v in stats["margin_buckets"].items():
                lines.append(f"| `{k}` | {v} |")
            if stats["gold_ranks_on_errors"]:
                rank_str = ", ".join(f"{k}: {v}" for k, v in sorted(stats["gold_ranks_on_errors"].items()))
                lines.append("")
                lines.append(f"- Gold choice ranks on errors: {rank_str}")
            if stats["top_high_confidence_errors"]:
                lines.append("- Top high-confidence mistakes:")
                for err in stats["top_high_confidence_errors"][:5]:
                    lines.append(
                        f"  - doc {err['doc_id']} (margin={err['margin']}, gold_rank={err['gold_rank']}): {err['prompt']} | Pred: `{err['predicted_choice']}` vs Gold: `{err['gold_choice']}`"
                    )
            lines.append("")

    lines.extend(["## 4. Phase 2 Actionable Recommendations", ""])
    for rec in summary.get("recommendations", []):
        lines.append(f"- {rec}")

    return "\n".join(lines) + "\n"


def run_diagnostics(results_dir: Path, output_dir: Path) -> Dict[str, Any]:
    """Run full diagnostic pipeline and write summary JSON + markdown report."""
    output_dir.mkdir(parents=True, exist_ok=True)
    results_file = find_latest_results_file(results_dir)
    results_payload = json.loads(results_file.read_text(encoding="utf-8")) if results_file else None
    score_comparison = build_score_comparison(results_payload)

    sample_files = find_sample_files(results_dir)
    gsm8k_diag = (
        analyze_gsm8k_samples(sample_files["bilgem_gsm8k_tr"])
        if "bilgem_gsm8k_tr" in sample_files
        else None
    )

    mc_diag: Dict[str, Any] = {}
    for task_name in ("bilgem_arc_challenge_tr", "bilgem_hellaswag_tr", "bilgem_piqa_tr"):
        if task_name in sample_files:
            mc_diag[task_name] = analyze_mc_samples(task_name, sample_files[task_name])

    summary: Dict[str, Any] = {
        "results_file": str(results_file) if results_file else None,
        "sample_files": {k: str(v) for k, v in sample_files.items()},
        "score_comparison": score_comparison,
        "gsm8k_diagnostics": gsm8k_diag,
        "mc_diagnostics": mc_diag,
    }
    summary["recommendations"] = build_recommendations(summary)

    (output_dir / "diagnostics_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    (output_dir / "diagnostics_report.md").write_text(
        render_markdown_report(summary), encoding="utf-8"
    )
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Analyze lm-eval outputs for BILGEM Turkish benchmarks."
    )
    parser.add_argument(
        "--results_dir",
        type=Path,
        required=True,
        help="Directory containing lm-eval results*.json and samples_*.jsonl files.",
    )
    parser.add_argument(
        "--output_dir",
        type=Path,
        default=None,
        help="Output directory for diagnostics_summary.json and diagnostics_report.md (defaults to results_dir).",
    )
    args = parser.parse_args()
    out_dir = args.output_dir or args.results_dir
    summary = run_diagnostics(args.results_dir, out_dir)
    print(f"Diagnostics written to: {out_dir}")
    comp = summary["score_comparison"]
    print(f"Reproduced avg: {comp['reproduced_avg']} | Official Bilge-9B-base avg: {comp['official_avg']}")


if __name__ == "__main__":
    main()
