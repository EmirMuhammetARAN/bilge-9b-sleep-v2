"""Document formatting and parsing helpers for BILGEM-AI Turkish benchmarks."""

from typing import Any, Dict, List


def _clean_text(value: Any) -> str:
    """Convert a field to a stripped string."""
    if value is None:
        return ""
    return str(value).strip()


def arc_doc_to_text(doc: Dict[str, Any]) -> str:
    """Format an ARC-Challenge-TR prompt in Turkish."""
    question = _clean_text(doc["question translated"])
    return f"Soru: {question}\nCevap:"


def arc_doc_to_choice(doc: Dict[str, Any]) -> List[str]:
    """Return the translated answer choice texts for ARC-Challenge-TR."""
    choices = doc["choices translated"]
    return [_clean_text(text) for text in choices["text"]]


def arc_doc_to_target(doc: Dict[str, Any]) -> int:
    """Map ARC-Challenge-TR answerKey (letter or digit) to its 0-based choice index."""
    labels = [_clean_text(lbl) for lbl in doc["choices translated"]["label"]]
    answer_key = _clean_text(doc["answerKey"])
    if answer_key in labels:
        return labels.index(answer_key)
    raise ValueError(f"answerKey {answer_key!r} not found in labels {labels!r}")


def hellaswag_doc_to_text(doc: Dict[str, Any]) -> str:
    """Return the Turkish context prompt for Hellaswag-TR."""
    return _clean_text(doc["question"])


def hellaswag_doc_to_choice(doc: Dict[str, Any]) -> List[str]:
    """Return the candidate continuations for Hellaswag-TR."""
    return [_clean_text(choice["text"]) for choice in doc["choices"]]


def hellaswag_doc_to_target(doc: Dict[str, Any]) -> int:
    """Map Hellaswag-TR answer label to its 0-based choice index."""
    labels = [_clean_text(choice["label"]) for choice in doc["choices"]]
    answer = _clean_text(doc["answer"])
    if answer in labels:
        return labels.index(answer)
    raise ValueError(f"answer {answer!r} not found in labels {labels!r}")


def piqa_doc_to_text(doc: Dict[str, Any]) -> str:
    """Format a PIQA-TR prompt in Turkish."""
    goal = _clean_text(doc["goal_tr"])
    return f"Soru: {goal}\nÇözüm:"


def piqa_doc_to_choice(doc: Dict[str, Any]) -> List[str]:
    """Return the two Turkish candidate solutions for PIQA-TR."""
    return [_clean_text(doc["sol1_tr"]), _clean_text(doc["sol2_tr"])]


def piqa_doc_to_target(doc: Dict[str, Any]) -> int:
    """Return the 0-based gold label for PIQA-TR."""
    return int(doc["label"])


def _format_gsm8k_row(doc: Dict[str, Any]) -> Dict[str, Any]:
    """Ensure answer_formatted contains the final '#### <gold_answer>' marker."""
    ans_translated = _clean_text(doc.get("answer translated", ""))
    gold = _clean_text(doc.get("gold_answer", ""))
    if "####" in ans_translated:
        formatted = ans_translated
    elif gold:
        formatted = f"{ans_translated}\n#### {gold}".strip()
    else:
        formatted = ans_translated
    updated = dict(doc)
    updated["answer_formatted"] = formatted
    return updated


def gsm8k_process_docs(dataset: Any) -> Any:
    """Normalize GSM8K-TR answers across Hugging Face Datasets or plain lists."""
    if hasattr(dataset, "map"):
        return dataset.map(_format_gsm8k_row)
    return [_format_gsm8k_row(doc) for doc in dataset]


def gsm8k_doc_to_text(doc: Dict[str, Any]) -> str:
    """Format a GSM8K-TR math word problem in Turkish."""
    question = _clean_text(doc["question translated"])
    return f"Soru: {question}\nCevap:"


def gsm8k_doc_to_target(doc: Dict[str, Any]) -> str:
    """Return the normalized reference solution with '#### <answer>'."""
    return _clean_text(doc.get("answer_formatted") or doc["answer translated"])
