"""CPU-only verification suite for BILGEM-AI custom lm-eval tasks and diagnostics."""

from __future__ import annotations

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from typing import Any, Dict, List
import urllib.request

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
TASK_DIR = REPO_ROOT / "eval" / "tasks" / "bilgem_tr"
DIAG_SCRIPT = REPO_ROOT / "eval" / "diagnose_errors.py"

if str(TASK_DIR) not in sys.path:
    sys.path.insert(0, str(TASK_DIR))

import utils as task_utils  # noqa: E402


class _FunctionTag:
    def __init__(self, target: str) -> None:
        self.target = target


class _EvalYamlLoader(yaml.SafeLoader):
    pass


def _construct_function(loader: yaml.Loader, node: yaml.Node) -> _FunctionTag:
    return _FunctionTag(str(loader.construct_scalar(node)))


_EvalYamlLoader.add_constructor("!function", _construct_function)


def verify_yaml_tasks() -> None:
    """Parse all task YAML files and verify !function references resolve to callables."""
    yaml_files = sorted(TASK_DIR.glob("*.yaml"))
    assert len(yaml_files) == 5, f"Expected 5 YAML files in {TASK_DIR}, found {len(yaml_files)}"

    for path in yaml_files:
        data = yaml.load(path.read_text(encoding="utf-8"), Loader=_EvalYamlLoader)
        assert isinstance(data, dict), f"{path.name} did not parse to a dictionary"
        for key, value in data.items():
            if isinstance(value, _FunctionTag):
                assert value.target.startswith("utils."), (
                    f"{path.name}:{key} must reference utils.<fn>, got {value.target!r}"
                )
                fn_name = value.target.split(".", 1)[1]
                fn = getattr(task_utils, fn_name, None)
                assert callable(fn), f"{path.name}:{key} -> utils.{fn_name} is not callable"
    print(f"[PASS] Verified {len(yaml_files)} YAML files and all !function references.")

    try:
        from lm_eval.tasks import TaskManager  # type: ignore

        tm = TaskManager(include_path=str(TASK_DIR))
        loaded = tm.load_task_or_group(["bilgem_tr_suite"])
        assert loaded, "lm_eval TaskManager returned empty suite"
        print("[PASS] Verified lm_eval TaskManager loading for bilgem_tr_suite.")
    except ImportError:
        print("[SKIP] lm_eval not installed locally; skipped TaskManager runtime check.")


def _fetch_hf_rows(dataset: str, split: str, length: int) -> List[Dict[str, Any]]:
    url = (
        f"https://datasets-server.huggingface.co/rows"
        f"?dataset={dataset}&config=default&split={split}&offset=0&length={length}"
    )
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    return [item["row"] for item in payload["rows"]]


def verify_live_hf_schemas() -> None:
    """Fetch sample rows from Hugging Face datasets-server and test all utils helpers."""
    arc_rows = _fetch_hf_rows("BILGEM-AI/ARC-Challenge-TR", "test", 100)
    assert len(arc_rows) == 100
    seen_digit_labels = False
    for row in arc_rows:
        prompt = task_utils.arc_doc_to_text(row)
        choices = task_utils.arc_doc_to_choice(row)
        target = task_utils.arc_doc_to_target(row)
        assert prompt.startswith("Soru:") and prompt.endswith("Cevap:")
        assert len(choices) >= 2 and all(isinstance(c, str) and c for c in choices)
        assert isinstance(target, int) and 0 <= target < len(choices)
        if str(row["answerKey"]).strip().isdigit():
            seen_digit_labels = True
    assert seen_digit_labels, "Expected numeric answerKey rows in first 100 ARC-Challenge-TR rows"
    print(f"[PASS] ARC-Challenge-TR verified across {len(arc_rows)} rows (including numeric keys).")

    hs_rows = _fetch_hf_rows("BILGEM-AI/Hellaswag-TR", "validation", 20)
    assert len(hs_rows) == 20
    for row in hs_rows:
        prompt = task_utils.hellaswag_doc_to_text(row)
        choices = task_utils.hellaswag_doc_to_choice(row)
        target = task_utils.hellaswag_doc_to_target(row)
        assert isinstance(prompt, str) and len(prompt) > 0
        assert len(choices) == 4 and all(isinstance(c, str) and c for c in choices)
        assert isinstance(target, int) and 0 <= target < len(choices)
    print(f"[PASS] Hellaswag-TR verified across {len(hs_rows)} rows.")

    piqa_rows = _fetch_hf_rows("BILGEM-AI/PIQA-TR", "validation", 20)
    assert len(piqa_rows) == 20
    for row in piqa_rows:
        prompt = task_utils.piqa_doc_to_text(row)
        choices = task_utils.piqa_doc_to_choice(row)
        target = task_utils.piqa_doc_to_target(row)
        assert prompt.startswith("Soru:") and prompt.endswith("Çözüm:")
        assert len(choices) == 2 and all(isinstance(c, str) and c for c in choices)
        assert target in (0, 1)
    print(f"[PASS] PIQA-TR verified across {len(piqa_rows)} rows.")

    gsm_rows = _fetch_hf_rows("BILGEM-AI/GSM8K-TR", "test", 20)
    assert len(gsm_rows) == 20
    processed = task_utils.gsm8k_process_docs(gsm_rows)
    for row in processed:
        prompt = task_utils.gsm8k_doc_to_text(row)
        target = task_utils.gsm8k_doc_to_target(row)
        assert prompt.startswith("Soru:") and prompt.endswith("Cevap:")
        assert "####" in target
    print(f"[PASS] GSM8K-TR verified across {len(gsm_rows)} rows.")


def verify_diagnostics_smoke() -> None:
    """Create synthetic lm-eval outputs and verify diagnose_errors.py end-to-end."""
    tmp_dir = Path(tempfile.mkdtemp(prefix="bilgem_diag_smoke_"))
    try:
        results_payload = {
            "results": {
                "bilgem_arc_challenge_tr": {"acc,none": 0.5, "acc_norm,none": 0.5},
                "bilgem_gsm8k_tr": {"exact_match,strict-match": 0.25, "exact_match,flexible-extract": 0.5},
                "bilgem_hellaswag_tr": {"acc,none": 0.58, "acc_norm,none": 0.584},
                "bilgem_piqa_tr": {"acc,none": 0.72, "acc_norm,none": 0.7291},
            }
        }
        (tmp_dir / "results_smoke.json").write_text(
            json.dumps(results_payload), encoding="utf-8"
        )

        gsm_samples = [
            {
                "doc_id": 0,
                "filter": "strict-match",
                "doc": {"question translated": "2 + 2 kac?", "answer translated": "2+2=4\n#### 4", "gold_answer": "4"},
                "target": "2+2=4\n#### 4",
                "resps": [["Toplam 4 eder.\n#### 4"]],
                "exact_match": 1.0,
            },
            {
                "doc_id": 0,
                "filter": "flexible-extract",
                "doc": {"question translated": "2 + 2 kac?", "answer translated": "2+2=4\n#### 4", "gold_answer": "4"},
                "target": "2+2=4\n#### 4",
                "resps": [["Toplam 4 eder.\n#### 4"]],
                "exact_match": 1.0,
            },
            {
                "doc_id": 1,
                "filter": "strict-match",
                "doc": {"question translated": "10 elma vardi, 3'unu yedi. Kac kaldi?", "answer translated": "10-3=7\n#### 7", "gold_answer": "7"},
                "target": "10-3=7\n#### 7",
                "resps": [["Cevap 7 tanedir."]],
                "exact_match": 0.0,
            },
            {
                "doc_id": 1,
                "filter": "flexible-extract",
                "doc": {"question translated": "10 elma vardi, 3'unu yedi. Kac kaldi?", "answer translated": "10-3=7\n#### 7", "gold_answer": "7"},
                "target": "10-3=7\n#### 7",
                "resps": [["Cevap 7 tanedir."]],
                "exact_match": 1.0,
            },
            {
                "doc_id": 2,
                "filter": "strict-match",
                "doc": {"question translated": "5 * 6 kac?", "answer translated": "5*6=30\n#### 30", "gold_answer": "30"},
                "target": "5*6=30\n#### 30",
                "resps": [["5 ile 6 carpilinca"]],
                "exact_match": 0.0,
            },
            {
                "doc_id": 3,
                "filter": "strict-match",
                "doc": {"question translated": "12 / 3 kac?", "answer translated": "12/3=4\n#### 4", "gold_answer": "4"},
                "target": "12/3=4\n#### 4",
                "resps": [["12 bolu 3 islemi 5 eder.\n#### 5"]],
                "exact_match": 0.0,
            },
        ]
        (tmp_dir / "samples_bilgem_gsm8k_tr_smoke.jsonl").write_text(
            "\n".join(json.dumps(r, ensure_ascii=False) for r in gsm_samples),
            encoding="utf-8",
        )

        arc_samples = [
            {
                "doc_id": 0,
                "doc": {
                    "question translated": "Su kac derecede donar?",
                    "choices translated": {"text": ["0 C", "100 C", "50 C", "10 C"], "label": ["A", "B", "C", "D"]},
                    "answerKey": "A",
                },
                "target": 0,
                "resps": [[[-1.0, True]], [[-4.0, False]], [[-5.0, False]], [[-6.0, False]]],
            },
            {
                "doc_id": 1,
                "doc": {
                    "question translated": "Hangisi gezegendir?",
                    "choices translated": {"text": ["Ay", "Mars", "Gunes", "Yildiz"], "label": ["A", "B", "C", "D"]},
                    "answerKey": "B",
                },
                "target": 1,
                "resps": [[[-1.2, True]], [[-2.4, False]], [[-4.0, False]], [[-5.0, False]]],
            },
        ]
        (tmp_dir / "samples_bilgem_arc_challenge_tr_smoke.jsonl").write_text(
            "\n".join(json.dumps(r, ensure_ascii=False) for r in arc_samples),
            encoding="utf-8",
        )

        proc = subprocess.run(
            [sys.executable, str(DIAG_SCRIPT), "--results_dir", str(tmp_dir), "--output_dir", str(tmp_dir)],
            capture_output=True,
            text=True,
            check=True,
        )
        summary_path = tmp_dir / "diagnostics_summary.json"
        report_path = tmp_dir / "diagnostics_report.md"
        assert summary_path.exists() and report_path.exists(), proc.stdout + proc.stderr

        summary = json.loads(summary_path.read_text(encoding="utf-8"))
        gsm_tax = summary["gsm8k_diagnostics"]["taxonomy"]
        assert gsm_tax["correct_strict"] == 1
        assert gsm_tax["format_or_extraction_failure"] == 1
        assert gsm_tax["truncation_or_empty_failure"] == 1
        assert gsm_tax["reasoning_or_arithmetic_failure"] == 1
        assert summary["mc_diagnostics"]["bilgem_arc_challenge_tr"]["num_errors"] == 1
        print("[PASS] diagnose_errors.py smoke test passed all taxonomy assertions.")
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


def main() -> None:
    verify_yaml_tasks()
    verify_live_hf_schemas()
    verify_diagnostics_smoke()
    print("\nAll Phase 1 verification checks passed.")


if __name__ == "__main__":
    main()
