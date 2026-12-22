"""Shared deduplication, verification, I/O, and model-loading helpers for Bilge-9B-Sleep-v2."""

from __future__ import annotations

from collections import Counter
import hashlib
import json
from pathlib import Path
import re
from typing import Any, Dict, List, Optional, Set, Tuple

from datasets import load_dataset
import torch
from transformers import BitsAndBytesConfig


def normalize_text(text: str) -> str:
    """Lowercase and collapse punctuation/whitespace for deduplication."""
    cleaned = re.sub(r"[^\w\s]", " ", text.lower())
    return re.sub(r"\s+", " ", cleaned).strip()


def extract_ngrams(text: str, n: int = 8) -> Set[str]:
    """Return word n-grams for leakage checking."""
    words = normalize_text(text).split()
    if len(words) < n:
        return set()
    return {" ".join(words[i : i + n]) for i in range(len(words) - n + 1)}


def exact_hash(text: str) -> str:
    """Compute SHA-256 over normalized text."""
    return hashlib.sha256(normalize_text(text).encode("utf-8")).hexdigest()


def clean_numeric_answer(ans: Any) -> str:
    """Normalize integer-like float strings such as '49.0' -> '49'."""
    s = str(ans or "").strip()
    if re.fullmatch(r"-?\d+\.0+", s):
        return s.split(".", 1)[0]
    return s


class LeakageGuard:
    """Exact-hash and 8-gram overlap guard against all held-out evaluation sets."""

    def __init__(self) -> None:
        self.blocked_hashes: Set[str] = set()
        self.blocked_ngrams: Set[str] = set()
        self.dropped_counts: Counter = Counter()

    def register_eval_text(self, text: str) -> None:
        norm = normalize_text(text)
        if not norm:
            return
        self.blocked_hashes.add(hashlib.sha256(norm.encode("utf-8")).hexdigest())
        self.blocked_ngrams.update(extract_ngrams(text, n=8))

    def is_clean(self, text: str, source: str) -> bool:
        if not text or not text.strip():
            self.dropped_counts[f"{source}:empty"] += 1
            return False
        if exact_hash(text) in self.blocked_hashes:
            self.dropped_counts[f"{source}:exact_match"] += 1
            return False
        grams = extract_ngrams(text, n=8)
        if grams and not grams.isdisjoint(self.blocked_ngrams):
            self.dropped_counts[f"{source}:ngram_overlap"] += 1
            return False
        return True


def build_leakage_guard() -> Tuple[LeakageGuard, Dict[str, int]]:
    """Register all four held-out BILGEM evaluation splits into a LeakageGuard."""
    guard = LeakageGuard()
    eval_counts: Dict[str, int] = {}

    gsm_test = load_dataset("BILGEM-AI/GSM8K-TR", split="test")
    for row in gsm_test:
        guard.register_eval_text(str(row.get("question translated") or row.get("question") or ""))
    eval_counts["gsm8k_tr_test"] = len(gsm_test)

    arc_test = load_dataset("BILGEM-AI/ARC-Challenge-TR", split="test")
    for row in arc_test:
        guard.register_eval_text(str(row.get("question translated") or row.get("question") or ""))
    eval_counts["arc_challenge_tr_test"] = len(arc_test)

    hs_val = load_dataset("BILGEM-AI/Hellaswag-TR", split="validation")
    for row in hs_val:
        guard.register_eval_text(str(row.get("question") or ""))
    eval_counts["hellaswag_tr_validation"] = len(hs_val)

    piqa_val = load_dataset("BILGEM-AI/PIQA-TR", split="validation")
    for row in piqa_val:
        guard.register_eval_text(str(row.get("goal_tr") or row.get("goal") or ""))
    eval_counts["piqa_tr_validation"] = len(piqa_val)

    return guard, eval_counts


def normalize_num(val: str) -> Optional[float]:
    """Parse a numeric answer string cleanly for exact comparison."""
    cleaned = val.strip().replace(",", "").replace("$", "").rstrip(".")
    try:
        return float(cleaned)
    except ValueError:
        return None


def extract_hash_answer(text: str) -> Optional[str]:
    """Extract numeric answer following '#### '."""
    match = re.search(r"####\s*(-?[\d,\.]+)", text)
    return match.group(1).strip() if match else None


def has_repetition_loop(text: str) -> bool:
    """Detect degenerate repetition loops in generated solutions."""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    return len(lines) >= 6 and len(set(lines)) <= max(2, len(lines) // 3)


def is_verified_dream(solution: str, gold_answer: str) -> bool:
    """Verify length bounds, absence of loops, and exact numeric match against gold_answer."""
    sol = solution.strip()
    if not (40 <= len(sol) <= 1600) or has_repetition_loop(sol):
        return False
    pred_str = extract_hash_answer(sol)
    if pred_str is None:
        return False
    pred_num = normalize_num(pred_str)
    gold_num = normalize_num(gold_answer)
    if pred_num is None or gold_num is None:
        return False
    return abs(pred_num - gold_num) < 1e-4


def load_jsonl(path: Path) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as fh:
        for line in fh:
            line = line.strip()
            if line:
                rows.append(json.loads(line))
    return rows


def build_model_kwargs(use_4bit: bool) -> Dict[str, Any]:
    """Build AutoModelForCausalLM.from_pretrained kwargs for bfloat16 or 4-bit NF4."""
    kwargs: Dict[str, Any] = {
        "dtype": torch.bfloat16,
        "device_map": "auto",
    }
    if use_4bit:
        kwargs["quantization_config"] = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_compute_dtype=torch.bfloat16,
            bnb_4bit_use_double_quant=True,
        )
    return kwargs
