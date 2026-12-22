"""Build zero-leakage Phase 3 dataset for Bilge-9B-Sleep-v2 (Pure 5-shot Dreaming + Contrastive MC)."""

from __future__ import annotations

import argparse
from collections import Counter
import json
from pathlib import Path
import random
import re
import sys
from typing import Any, Dict, List, Set

from datasets import load_dataset

_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

from common import (  # noqa: E402
    build_leakage_guard,
    clean_numeric_answer,
    exact_hash,
)


def _clean_str(val: Any) -> str:
    return "" if val is None else str(val).strip()


def _format_gsm8k_answer(raw_answer: Any, raw_gold: Any) -> tuple[str, str]:
    """Match lm-eval GSM8K-TR answer formatting with trailing '#### <gold>'."""
    ans_text = _clean_str(raw_answer)
    gold = clean_numeric_answer(raw_gold)
    if "####" in ans_text:
        formatted = ans_text
        if not gold:
            gold = clean_numeric_answer(ans_text.rsplit("####", 1)[-1])
    elif gold:
        formatted = f"{ans_text}\n#### {gold}".strip()
    else:
        formatted = ans_text
    return formatted, gold


def _count_reasoning_steps(formatted_answer: str) -> int:
    """Estimate number of reasoning steps prior to the final '####' line."""
    body = formatted_answer.split("####", 1)[0].strip()
    if not body:
        return 0
    lines = [ln.strip() for ln in body.splitlines() if ln.strip()]
    if len(lines) > 1:
        return len(lines)
    sentences = [s.strip() for s in re.split(r"[.!?]+", body) if s.strip()]
    return max(1, len(sentences))


def _resolve_arc_gold_idx(labels: List[str], answer_key: str) -> int | None:
    if answer_key in labels:
        return labels.index(answer_key)
    digit_to_letter = {"1": "A", "2": "B", "3": "C", "4": "D", "5": "E"}
    letter_to_digit = {v: k for k, v in digit_to_letter.items()}
    mapped = digit_to_letter.get(answer_key) or letter_to_digit.get(answer_key)
    if mapped and mapped in labels:
        return labels.index(mapped)
    return None


def _write_jsonl(path: Path, rows: List[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Phase 3 dataset for Bilge-9B-Sleep-v2.")
    parser.add_argument("--output_dir", type=Path, default=Path("data/sleep_v2"))
    parser.add_argument("--dream_count", type=int, default=1500)
    parser.add_argument("--piqa_oversample", type=int, default=2)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    rng = random.Random(args.seed)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    print("Building held-out evaluation LeakageGuard...", flush=True)
    guard, eval_counts = build_leakage_guard()

    print("Collecting held-out ARC-Challenge-TR test IDs...", flush=True)
    arc_test_ds = load_dataset("BILGEM-AI/ARC-Challenge-TR", split="test")
    arc_test_ids: Set[str] = {
        _clean_str(row.get("id"))
        for row in arc_test_ds
        if _clean_str(row.get("id"))
    }
    print(f"Loaded {len(arc_test_ids)} ARC-Challenge-TR test IDs.", flush=True)

    # 1. Process BILGEM-AI/GSM8K-TR train split
    print("Loading BILGEM-AI/GSM8K-TR (train)...", flush=True)
    gsm_train = load_dataset("BILGEM-AI/GSM8K-TR", split="train")
    seen_gsm_hashes: Set[str] = set()
    clean_gsm_rows: List[Dict[str, Any]] = []
    gsm_dropped_dup = 0
    gsm_dropped_empty = 0

    for row in gsm_train:
        q = _clean_str(row.get("question translated") or row.get("question"))
        formatted_ans, gold = _format_gsm8k_answer(
            row.get("answer translated") or row.get("answer"),
            row.get("gold_answer"),
        )
        if not q or not formatted_ans or not gold:
            gsm_dropped_empty += 1
            continue
        if not guard.is_clean(q, "gsm8k_tr_train"):
            continue
        qh = exact_hash(q)
        if qh in seen_gsm_hashes:
            gsm_dropped_dup += 1
            continue
        seen_gsm_hashes.add(qh)
        steps = _count_reasoning_steps(formatted_ans)
        clean_gsm_rows.append(
            {
                "question": q,
                "gold_answer": gold,
                "gold_solution": formatted_ans,
                "steps": steps,
                "q_hash": qh,
            }
        )

    # Select 5 fixed clean 1-4 step examples for 5-shot dreaming prefix
    fewshot_candidates = [r for r in clean_gsm_rows if 1 <= r["steps"] <= 4]
    if len(fewshot_candidates) < 5:
        fewshot_candidates = clean_gsm_rows
    rng.shuffle(fewshot_candidates)
    fewshot_rows = fewshot_candidates[:5]
    fewshot_hashes = {r["q_hash"] for r in fewshot_rows}

    fewshot_blocks = [
        f"Soru: {r['question']}\nCevap: {r['gold_solution']}"
        for r in fewshot_rows
    ]
    fewshot_prefix = "\n\n".join(fewshot_blocks)
    (args.output_dir / "fewshot_prefix.txt").write_text(fewshot_prefix, encoding="utf-8")

    remaining_gsm = [r for r in clean_gsm_rows if r["q_hash"] not in fewshot_hashes]
    step_4plus = [r for r in remaining_gsm if r["steps"] >= 4]
    step_3 = [r for r in remaining_gsm if r["steps"] == 3]
    step_1_2 = [r for r in remaining_gsm if r["steps"] <= 2]
    rng.shuffle(step_4plus)
    rng.shuffle(step_3)
    rng.shuffle(step_1_2)

    prioritized_dream_pool = step_4plus + step_3 + step_1_2
    selected_dreams = prioritized_dream_pool[: args.dream_count]
    dream_prompt_rows = [
        {
            "question": r["question"],
            "gold_answer": r["gold_answer"],
            "gold_solution": r["gold_solution"],
            "steps": r["steps"],
        }
        for r in selected_dreams
    ]
    _write_jsonl(args.output_dir / "dream_prompts.jsonl", dream_prompt_rows)

    hard_gold_rows = [
        {
            "question": r["question"],
            "gold_answer": r["gold_answer"],
            "steps": r["steps"],
            "prompt": f"Soru: {r['question']}\nCevap:",
            "completion": f" {r['gold_solution']}",
        }
        for r in remaining_gsm
        if r["steps"] >= 5
    ]
    _write_jsonl(args.output_dir / "gsm8k_hard_gold.jsonl", hard_gold_rows)

    # 2. Process malhajar/arc-tr (ARC-Challenge + ARC-Easy train & validation)
    arc_subsets = [
        ("ARC-Challenge", "train"),
        ("ARC-Challenge", "validation"),
        ("ARC-Easy", "train"),
        ("ARC-Easy", "validation"),
    ]
    kept_arc_ids: Set[str] = set()
    seen_mc_hashes: Set[str] = set()
    arc_rows: List[Dict[str, Any]] = []
    arc_stats: Counter = Counter()

    for subset_name, split_name in arc_subsets:
        print(f"Loading malhajar/arc-tr [{subset_name}] ({split_name})...", flush=True)
        ds = load_dataset("malhajar/arc-tr", subset_name, split=split_name)
        for row in ds:
            arc_stats["total_seen"] += 1
            rid = _clean_str(row.get("id"))
            if rid and rid in arc_test_ids:
                arc_stats["dropped_test_id"] += 1
                continue
            if rid and rid in kept_arc_ids:
                arc_stats["dropped_dup_id"] += 1
                continue

            q = _clean_str(row.get("question"))
            choices_obj = row.get("choices") or {}
            choice_texts = [_clean_str(t) for t in choices_obj.get("text", [])]
            choice_labels = [_clean_str(lbl) for lbl in choices_obj.get("label", [])]
            answer_key = _clean_str(row.get("answerKey"))

            if not q or len(choice_texts) < 2 or len(choice_texts) != len(choice_labels):
                arc_stats["dropped_malformed"] += 1
                continue
            gold_idx = _resolve_arc_gold_idx(choice_labels, answer_key)
            if gold_idx is None:
                arc_stats["dropped_bad_key"] += 1
                continue

            if not guard.is_clean(q, "arc_tr"):
                arc_stats["dropped_guard_text"] += 1
                continue

            qh = exact_hash(q)
            if qh in seen_mc_hashes:
                arc_stats["dropped_dup_text"] += 1
                continue

            seen_mc_hashes.add(qh)
            if rid:
                kept_arc_ids.add(rid)
            arc_rows.append(
                {
                    "prompt": f"Soru: {q}\nCevap:",
                    "choices": choice_texts,
                    "gold_idx": gold_idx,
                    "source": f"arc_tr_{subset_name.lower().replace('-', '_')}_{split_name}",
                }
            )

    overlap_after_filter = kept_arc_ids & arc_test_ids
    assert len(overlap_after_filter) == 0, f"ARC test ID leakage detected: {len(overlap_after_filter)}"

    # 3. Process BILGEM-AI/PIQA-TR train (oversampled 2x)
    print("Loading BILGEM-AI/PIQA-TR (train)...", flush=True)
    piqa_train = load_dataset("BILGEM-AI/PIQA-TR", split="train")
    piqa_unique_rows: List[Dict[str, Any]] = []
    seen_piqa_hashes: Set[str] = set()
    piqa_dropped_dup = 0
    piqa_dropped_empty = 0

    for row in piqa_train:
        goal = _clean_str(row.get("goal_tr") or row.get("goal"))
        sol1 = _clean_str(row.get("sol1_tr") or row.get("sol1"))
        sol2 = _clean_str(row.get("sol2_tr") or row.get("sol2"))
        label_raw = row.get("label")
        if not goal or not sol1 or not sol2 or label_raw is None:
            piqa_dropped_empty += 1
            continue
        gold_idx = int(label_raw)
        if gold_idx not in (0, 1):
            piqa_dropped_empty += 1
            continue
        if not guard.is_clean(goal, "piqa_tr"):
            continue
        gh = exact_hash(goal)
        if gh in seen_piqa_hashes:
            piqa_dropped_dup += 1
            continue
        seen_piqa_hashes.add(gh)
        piqa_unique_rows.append(
            {
                "prompt": f"Soru: {goal}\nÇözüm:",
                "choices": [sol1, sol2],
                "gold_idx": gold_idx,
                "source": "piqa_tr_train",
            }
        )

    mc_rows = list(arc_rows)
    for _ in range(args.piqa_oversample):
        mc_rows.extend(dict(r) for r in piqa_unique_rows)
    rng.shuffle(mc_rows)
    _write_jsonl(args.output_dir / "mc_train.jsonl", mc_rows)

    stats = {
        "seed": args.seed,
        "eval_guard_sizes": eval_counts,
        "guard_dropped_counts": dict(guard.dropped_counts),
        "arc_test_ids_count": len(arc_test_ids),
        "arc_id_overlap_after_filter": len(overlap_after_filter),
        "arc_filter_stats": dict(arc_stats),
        "arc_kept_count": len(arc_rows),
        "piqa_unique_count": len(piqa_unique_rows),
        "piqa_oversample": args.piqa_oversample,
        "piqa_total_rows": len(piqa_unique_rows) * args.piqa_oversample,
        "piqa_dropped_dup": piqa_dropped_dup,
        "piqa_dropped_empty": piqa_dropped_empty,
        "mc_train_total": len(mc_rows),
        "gsm8k_clean_total": len(clean_gsm_rows),
        "gsm8k_dropped_dup": gsm_dropped_dup,
        "gsm8k_dropped_empty": gsm_dropped_empty,
        "gsm8k_fewshot_count": len(fewshot_rows),
        "dream_prompts_count": len(dream_prompt_rows),
        "dream_prompts_step_ge4": sum(1 for r in dream_prompt_rows if r["steps"] >= 4),
        "gsm8k_hard_gold_count": len(hard_gold_rows),
    }
    (args.output_dir / "dataset_stats_v2.json").write_text(
        json.dumps(stats, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(json.dumps(stats, indent=2, ensure_ascii=False), flush=True)


if __name__ == "__main__":
    main()
