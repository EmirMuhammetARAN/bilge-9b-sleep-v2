"""Bilge-9B-Sleep-v2: Pure 5-shot Dreaming + Joint Completion-Only Math & Contrastive MC LoRA."""

from __future__ import annotations

import argparse
import gc
import json
import math
from pathlib import Path
import random
import sys
import time
from typing import Any, Dict, List, Set

from peft import LoraConfig, PeftModel, get_peft_model, prepare_model_for_kbit_training
import torch
import torch.nn.functional as F
from transformers import AutoModelForCausalLM, AutoTokenizer, get_cosine_schedule_with_warmup

_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

from common import (  # noqa: E402
    build_model_kwargs,
    exact_hash,
    is_verified_dream,
    load_jsonl,
)


def _clean_dream_completion(raw_text: str) -> str:
    """Strip any trailing stop-string artifacts from generated solution text."""
    text = raw_text.split("Soru:", 1)[0].strip()
    return text


def generate_5shot_dreams(
    model_id: str,
    data_dir: Path,
    results_dir: Path,
    use_4bit: bool,
    vram_gb: float,
    k_candidates: int = 4,
    max_per_prompt: int = 2,
    gen_batch_size: int = 8,
    max_new_tokens: int = 384,
) -> List[Dict[str, Any]]:
    """Part A: Run pure 5-shot Dreaming on GSM8K-TR train prompts using raw Bilge-9B-base."""
    t0 = time.time()
    fewshot_prefix = (data_dir / "fewshot_prefix.txt").read_text(encoding="utf-8").strip()
    dream_prompts = load_jsonl(data_dir / "dream_prompts.jsonl")
    hard_gold_rows = load_jsonl(data_dir / "gsm8k_hard_gold.jsonl")

    tokenizer = AutoTokenizer.from_pretrained(model_id)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "left"

    print(
        f"[Part A] Loading {model_id} for 5-shot Dreaming "
        f"(VRAM={vram_gb:.1f} GB, use_4bit={use_4bit}, prompts={len(dream_prompts)}, K={k_candidates})",
        flush=True,
    )
    model = AutoModelForCausalLM.from_pretrained(model_id, **build_model_kwargs(use_4bit))
    model.eval()
    if hasattr(model, "generation_config") and model.generation_config is not None:
        model.generation_config.repetition_penalty = 1.0
        model.generation_config.top_p = 1.0

    bos = tokenizer.bos_token or ""
    full_prompts = [
        f"{bos}{fewshot_prefix}\n\nSoru: {row['question']}\nCevap:"
        for row in dream_prompts
    ]

    verified_math_items: List[Dict[str, Any]] = []
    solved_hashes: Set[str] = set()
    prompts_solved = 0

    total_batches = math.ceil(len(dream_prompts) / gen_batch_size)
    with torch.inference_mode():
        for b_idx in range(total_batches):
            start = b_idx * gen_batch_size
            end = min(start + gen_batch_size, len(dream_prompts))
            batch_rows = dream_prompts[start:end]
            batch_texts = full_prompts[start:end]

            enc = tokenizer(
                batch_texts,
                return_tensors="pt",
                padding=True,
                add_special_tokens=False,
            )
            input_ids = enc["input_ids"].to(model.device)
            attention_mask = enc["attention_mask"].to(model.device)
            prompt_padded_len = input_ids.shape[1]

            outputs = model.generate(
                input_ids=input_ids,
                attention_mask=attention_mask,
                do_sample=True,
                temperature=0.7,
                top_p=0.9,
                repetition_penalty=1.0,
                max_new_tokens=max_new_tokens,
                num_return_sequences=k_candidates,
                pad_token_id=tokenizer.pad_token_id,
                eos_token_id=tokenizer.eos_token_id,
                stop_strings=["Soru:", "<|im_end|>"],
                tokenizer=tokenizer,
            )

            for i, row in enumerate(batch_rows):
                cand_slice = outputs[i * k_candidates : (i + 1) * k_candidates, prompt_padded_len:]
                decoded = tokenizer.batch_decode(cand_slice, skip_special_tokens=True)
                kept_for_prompt: List[str] = []
                seen_sol_sigs: Set[str] = set()

                for raw_sol in decoded:
                    sol = _clean_dream_completion(raw_sol)
                    if not is_verified_dream(sol, str(row["gold_answer"])):
                        continue
                    sig = exact_hash(sol)
                    if sig in seen_sol_sigs:
                        continue
                    seen_sol_sigs.add(sig)
                    kept_for_prompt.append(sol)
                    if len(kept_for_prompt) >= max_per_prompt:
                        break

                if kept_for_prompt:
                    prompts_solved += 1
                    solved_hashes.add(exact_hash(row["question"]))
                    for sol in kept_for_prompt:
                        verified_math_items.append(
                            {
                                "kind": "math",
                                "source": "dream_5shot",
                                "prompt": f"Soru: {row['question']}\nCevap:",
                                "completion": f" {sol}",
                            }
                        )

            if (b_idx + 1) % 10 == 0 or (b_idx + 1) == total_batches:
                seen_so_far = end
                rate = 100.0 * prompts_solved / max(seen_so_far, 1)
                print(
                    f"[dream] batch {b_idx + 1}/{total_batches} | "
                    f"solved={prompts_solved}/{seen_so_far} ({rate:.1f}%) | "
                    f"kept={len(verified_math_items)}",
                    flush=True,
                )

    unsolved_hard_added = 0
    for row in hard_gold_rows:
        qh = exact_hash(row["question"])
        if qh in solved_hashes:
            continue
        verified_math_items.append(
            {
                "kind": "math",
                "source": "hard_gold_fallback",
                "prompt": row["prompt"],
                "completion": row["completion"],
            }
        )
        unsolved_hard_added += 1

    gen_elapsed = time.time() - t0
    dream_stats = {
        "model_id": model_id,
        "use_4bit": use_4bit,
        "vram_gb": round(vram_gb, 2),
        "prompts_total": len(dream_prompts),
        "prompts_solved": prompts_solved,
        "solve_rate_pct": round(100.0 * prompts_solved / max(len(dream_prompts), 1), 2),
        "verified_dreams_kept": len(verified_math_items) - unsolved_hard_added,
        "unsolved_hard_gold_added": unsolved_hard_added,
        "total_math_train_items": len(verified_math_items),
        "gen_elapsed_sec": round(gen_elapsed, 1),
    }
    results_dir.mkdir(parents=True, exist_ok=True)
    (results_dir / "dream_stats_v2.json").write_text(
        json.dumps(dream_stats, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"[Part A] Dream stats: {json.dumps(dream_stats, ensure_ascii=False)}", flush=True)

    del model
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()

    return verified_math_items


def _tokenize_math_item(
    item: Dict[str, Any],
    tokenizer: Any,
    bos: str,
    eos: str,
    max_seq_len: int,
) -> Dict[str, List[int]] | None:
    prompt_ids = tokenizer(f"{bos}{item['prompt']}", add_special_tokens=False)["input_ids"]
    comp_ids = tokenizer(f"{item['completion']}{eos}", add_special_tokens=False)["input_ids"]
    if not comp_ids or len(prompt_ids) >= max_seq_len - 4:
        return None
    input_ids = (prompt_ids + comp_ids)[:max_seq_len]
    labels = ([-100] * len(prompt_ids) + comp_ids)[:max_seq_len]
    if all(lbl == -100 for lbl in labels):
        return None
    return {"input_ids": input_ids, "labels": labels}


def _compute_math_batch_loss(
    model: Any,
    batch_tokens: List[Dict[str, List[int]]],
    pad_token_id: int,
    device: torch.device,
) -> torch.Tensor:
    max_len = max(len(x["input_ids"]) for x in batch_tokens)
    input_ids: List[List[int]] = []
    attention_mask: List[List[int]] = []
    labels: List[List[int]] = []
    for x in batch_tokens:
        pad_len = max_len - len(x["input_ids"])
        input_ids.append(x["input_ids"] + [pad_token_id] * pad_len)
        attention_mask.append([1] * len(x["input_ids"]) + [0] * pad_len)
        labels.append(x["labels"] + [-100] * pad_len)

    t_ids = torch.tensor(input_ids, dtype=torch.long, device=device)
    t_mask = torch.tensor(attention_mask, dtype=torch.long, device=device)
    t_labels = torch.tensor(labels, dtype=torch.long, device=device)
    outputs = model(input_ids=t_ids, attention_mask=t_mask, labels=t_labels)
    return outputs.loss


def _compute_mc_contrastive_loss(
    model: Any,
    item: Dict[str, Any],
    tokenizer: Any,
    bos: str,
    pad_token_id: int,
    max_seq_len: int,
    temperature: float = 0.2,
    sft_weight: float = 0.25,
) -> torch.Tensor | None:
    """Single forward pass over all M choices, optimizing length-normalized log-likelihood margins."""
    prompt_text = f"{bos}{item['prompt']}"
    prefix_ids = tokenizer(prompt_text, add_special_tokens=False)["input_ids"]
    choices: List[str] = item["choices"]
    gold_idx = int(item["gold_idx"])

    seq_list: List[List[int]] = []
    prefix_lens: List[int] = []
    char_lens: List[int] = []

    for choice_str in choices:
        full_ids = tokenizer(f"{prompt_text} {choice_str}", add_special_tokens=False)["input_ids"]
        if len(full_ids) > max_seq_len:
            full_ids = full_ids[:max_seq_len]
        # Locate shared prefix cleanly even if BPE merges boundary space with prior token
        common = 0
        limit = min(len(prefix_ids), len(full_ids) - 1)
        while common < limit and prefix_ids[common] == full_ids[common]:
            common += 1
        p_len = max(1, common)
        if p_len >= len(full_ids):
            return None
        seq_list.append(full_ids)
        prefix_lens.append(p_len)
        char_lens.append(max(len(choice_str), 1))

    m_choices = len(seq_list)
    max_len = max(len(s) for s in seq_list)
    if max_len < 2:
        return None

    device = model.device
    batch_ids = torch.full((m_choices, max_len), pad_token_id, dtype=torch.long, device=device)
    batch_mask = torch.zeros((m_choices, max_len), dtype=torch.long, device=device)
    for i, s in enumerate(seq_list):
        batch_ids[i, : len(s)] = torch.tensor(s, dtype=torch.long, device=device)
        batch_mask[i, : len(s)] = 1

    logits = model(input_ids=batch_ids, attention_mask=batch_mask).logits
    shift_logits = logits[:, :-1, :].float()
    shift_labels = batch_ids[:, 1:]

    vocab_size = shift_logits.shape[-1]
    token_nll = F.cross_entropy(
        shift_logits.reshape(-1, vocab_size),
        shift_labels.reshape(-1),
        reduction="none",
    ).view(m_choices, max_len - 1)

    scores: List[torch.Tensor] = []
    gold_token_nll: torch.Tensor | None = None
    for i in range(m_choices):
        p_len = prefix_lens[i]
        seq_len = len(seq_list[i])
        start_pos = max(0, p_len - 1)
        end_pos = seq_len - 1
        if end_pos <= start_pos:
            return None
        choice_nll = token_nll[i, start_pos:end_pos]
        s_i = (-choice_nll.sum()) / float(char_lens[i])
        scores.append(s_i)
        if i == gold_idx:
            gold_token_nll = choice_nll.mean()

    if gold_token_nll is None:
        return None
    s_vec = torch.stack(scores)
    target = torch.tensor([gold_idx], dtype=torch.long, device=device)
    contrastive = F.cross_entropy(s_vec.unsqueeze(0) / temperature, target)
    return contrastive + sft_weight * gold_token_nll


def train_joint_sleep_v2(
    model_id: str,
    math_items: List[Dict[str, Any]],
    mc_items: List[Dict[str, Any]],
    lora_output_dir: Path,
    merged_output_dir: Path,
    results_dir: Path,
    use_4bit: bool,
    vram_gb: float,
    lr: float = 2.5e-5,
    grad_accum_examples: int = 32,
    math_batch_size: int = 4,
    max_seq_len: int = 1024,
    seed: int = 42,
) -> None:
    """Part B: Jointly train completion-only math + contrastive MC ranking with gentle LoRA."""
    t0 = time.time()
    rng = random.Random(seed)
    tokenizer = AutoTokenizer.from_pretrained(model_id)
    if tokenizer.pad_token_id is None:
        tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"
    bos = tokenizer.bos_token or ""
    eos = tokenizer.eos_token or ""

    # Pre-tokenize math items and drop un-truncatable rows
    tokenized_math: List[Dict[str, List[int]]] = []
    for item in math_items:
        tok = _tokenize_math_item(item, tokenizer, bos, eos, max_seq_len)
        if tok is not None:
            tokenized_math.append(tok)

    rng.shuffle(tokenized_math)
    mc_pool = list(mc_items)
    rng.shuffle(mc_pool)

    # Group math into mini-batches and interleave evenly with MC units
    math_batches: List[tuple[str, Any]] = [
        ("math", tokenized_math[i : i + math_batch_size])
        for i in range(0, len(tokenized_math), math_batch_size)
    ]
    mc_units: List[tuple[str, Any]] = [("mc", item) for item in mc_pool]

    schedule: List[tuple[str, Any]] = []
    m_idx = 0
    c_idx = 0
    total_units = len(math_batches) + len(mc_units)
    for k in range(total_units):
        # Proportional interleaving
        want_math = (
            m_idx < len(math_batches)
            and (
                c_idx >= len(mc_units)
                or (m_idx / max(len(math_batches), 1)) <= (c_idx / max(len(mc_units), 1))
            )
        )
        if want_math:
            schedule.append(math_batches[m_idx])
            m_idx += 1
        else:
            schedule.append(mc_units[c_idx])
            c_idx += 1

    total_examples = len(tokenized_math) + len(mc_pool)
    total_opt_steps = max(1, math.ceil(total_examples / grad_accum_examples))
    warmup_steps = max(1, int(0.08 * total_opt_steps))

    print(
        f"[Part B] Loading fresh {model_id} (use_4bit={use_4bit}) | "
        f"math={len(tokenized_math)}, mc={len(mc_pool)}, total_examples={total_examples}, "
        f"opt_steps={total_opt_steps}, warmup={warmup_steps}, lr={lr}",
        flush=True,
    )
    model = AutoModelForCausalLM.from_pretrained(model_id, **build_model_kwargs(use_4bit))
    model.config.use_cache = False
    if use_4bit:
        model = prepare_model_for_kbit_training(model, use_gradient_checkpointing=True)
    else:
        model.gradient_checkpointing_enable()
        if hasattr(model, "enable_input_require_grads"):
            model.enable_input_require_grads()

    lora_cfg = LoraConfig(
        r=16,
        lora_alpha=32,
        lora_dropout=0.05,
        bias="none",
        task_type="CAUSAL_LM",
        target_modules=[
            "q_proj",
            "k_proj",
            "v_proj",
            "o_proj",
            "gate_proj",
            "up_proj",
            "down_proj",
        ],
    )
    model = get_peft_model(model, lora_cfg)
    model.print_trainable_parameters()

    trainable_params = [p for p in model.parameters() if p.requires_grad]
    if use_4bit:
        import bitsandbytes as bnb  # noqa: WPS433

        optimizer = bnb.optim.PagedAdamW8bit(trainable_params, lr=lr, weight_decay=0.01)
    else:
        optimizer = torch.optim.AdamW(trainable_params, lr=lr, weight_decay=0.01)

    scheduler = get_cosine_schedule_with_warmup(
        optimizer,
        num_warmup_steps=warmup_steps,
        num_training_steps=total_opt_steps,
    )

    model.train()
    optimizer.zero_grad(set_to_none=True)

    accum_count = 0
    opt_step = 0
    math_losses: List[float] = []
    mc_losses: List[float] = []
    recent_math: List[float] = []
    recent_mc: List[float] = []
    skipped_items = 0

    for unit_idx, (kind, payload) in enumerate(schedule):
        if kind == "math":
            loss = _compute_math_batch_loss(model, payload, tokenizer.pad_token_id, model.device)
            weight = len(payload)
            if torch.isfinite(loss):
                scaled = loss * (float(weight) / float(grad_accum_examples))
                scaled.backward()
                val = float(loss.detach().cpu())
                math_losses.append(val)
                recent_math.append(val)
                accum_count += weight
            else:
                skipped_items += weight
        else:
            loss = _compute_mc_contrastive_loss(
                model,
                payload,
                tokenizer,
                bos=bos,
                pad_token_id=tokenizer.pad_token_id,
                max_seq_len=max_seq_len,
            )
            if loss is not None and torch.isfinite(loss):
                scaled = loss / float(grad_accum_examples)
                scaled.backward()
                val = float(loss.detach().cpu())
                mc_losses.append(val)
                recent_mc.append(val)
                accum_count += 1
            else:
                skipped_items += 1

        is_last_unit = unit_idx == (len(schedule) - 1)
        if accum_count >= grad_accum_examples or (is_last_unit and accum_count > 0):
            torch.nn.utils.clip_grad_norm_(trainable_params, 1.0)
            optimizer.step()
            scheduler.step()
            optimizer.zero_grad(set_to_none=True)
            accum_count = 0
            opt_step += 1

            if opt_step % 10 == 0 or opt_step == total_opt_steps or is_last_unit:
                m_avg = sum(recent_math) / max(len(recent_math), 1)
                c_avg = sum(recent_mc) / max(len(recent_mc), 1)
                cur_lr = scheduler.get_last_lr()[0]
                print(
                    f"[train] step {opt_step}/{total_opt_steps} | "
                    f"math_loss={m_avg:.4f} | mc_loss={c_avg:.4f} | lr={cur_lr:.2e}",
                    flush=True,
                )
                recent_math.clear()
                recent_mc.clear()

    lora_output_dir.mkdir(parents=True, exist_ok=True)
    model.save_pretrained(lora_output_dir)
    tokenizer.save_pretrained(lora_output_dir)

    train_elapsed = time.time() - t0
    metrics = {
        "model_id": model_id,
        "use_4bit": use_4bit,
        "vram_gb": round(vram_gb, 2),
        "math_examples": len(tokenized_math),
        "mc_examples": len(mc_pool),
        "total_examples": total_examples,
        "optimizer_steps": opt_step,
        "warmup_steps": warmup_steps,
        "lr": lr,
        "skipped_items": skipped_items,
        "mean_math_loss": round(sum(math_losses) / max(len(math_losses), 1), 4),
        "mean_mc_loss": round(sum(mc_losses) / max(len(mc_losses), 1), 4),
        "train_elapsed_sec": round(train_elapsed, 1),
    }
    results_dir.mkdir(parents=True, exist_ok=True)
    (results_dir / "training_metrics_v2.json").write_text(
        json.dumps(metrics, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"[Part B] Training metrics: {json.dumps(metrics, ensure_ascii=False)}", flush=True)

    # Merge LoRA adapter into full bfloat16 weights for clean lm-eval
    print(f"[Part B] Merging LoRA adapter into {merged_output_dir}...", flush=True)
    del optimizer
    gc.collect()
    if torch.cuda.is_available():
        torch.cuda.empty_cache()

    merged_output_dir.mkdir(parents=True, exist_ok=True)
    if use_4bit:
        del model
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()
        base_cpu = AutoModelForCausalLM.from_pretrained(
            model_id,
            dtype=torch.bfloat16,
            device_map="cpu",
        )
        peft_cpu = PeftModel.from_pretrained(base_cpu, str(lora_output_dir))
        merged_model = peft_cpu.merge_and_unload()
        merged_model.save_pretrained(merged_output_dir, safe_serialization=True)
        tokenizer.save_pretrained(merged_output_dir)
    else:
        merged_model = model.merge_and_unload()
        merged_model.save_pretrained(merged_output_dir, safe_serialization=True)
        tokenizer.save_pretrained(merged_output_dir)

    print("PHASE3_TRAIN_AND_MERGE_COMPLETE", flush=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Bilge-9B-Sleep-v2 training and merge pipeline.")
    parser.add_argument("--model_id", type=str, default="BILGEM-AI/Bilge-9B-base")
    parser.add_argument("--data_dir", type=Path, default=Path("data/sleep_v2"))
    parser.add_argument("--lora_output_dir", type=Path, default=Path("outputs/bilge_9b_sleep_v2"))
    parser.add_argument("--merged_output_dir", type=Path, default=Path("/content/bilge_9b_sleep_v2_merged"))
    parser.add_argument("--results_dir", type=Path, default=Path("results/sleep_v2"))
    parser.add_argument("--k_candidates", type=int, default=4)
    parser.add_argument("--max_per_prompt", type=int, default=2)
    parser.add_argument("--gen_batch_size", type=int, default=0, help="0 = auto by VRAM")
    parser.add_argument("--math_batch_size", type=int, default=0, help="0 = auto by VRAM")
    parser.add_argument("--lr", type=float, default=2.5e-5)
    parser.add_argument("--grad_accum", type=int, default=32)
    parser.add_argument("--max_seq_len", type=int, default=1024)
    parser.add_argument("--load_in_4bit", type=str, default="auto", choices=["auto", "true", "false"])
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    random.seed(args.seed)
    torch.manual_seed(args.seed)

    vram_gb = torch.cuda.get_device_properties(0).total_memory / 1e9 if torch.cuda.is_available() else 0.0
    use_4bit = (vram_gb < 35.0) if args.load_in_4bit == "auto" else (args.load_in_4bit == "true")
    gen_batch_size = args.gen_batch_size or (8 if vram_gb >= 35.0 else 4)
    math_batch_size = args.math_batch_size or (4 if vram_gb >= 35.0 else 2)

    args.results_dir.mkdir(parents=True, exist_ok=True)
    stats_src = args.data_dir / "dataset_stats_v2.json"
    if stats_src.exists():
        (args.results_dir / "dataset_stats_v2.json").write_text(
            stats_src.read_text(encoding="utf-8"),
            encoding="utf-8",
        )

    math_items = generate_5shot_dreams(
        model_id=args.model_id,
        data_dir=args.data_dir,
        results_dir=args.results_dir,
        use_4bit=use_4bit,
        vram_gb=vram_gb,
        k_candidates=args.k_candidates,
        max_per_prompt=args.max_per_prompt,
        gen_batch_size=gen_batch_size,
    )
    mc_items = load_jsonl(args.data_dir / "mc_train.jsonl")

    train_joint_sleep_v2(
        model_id=args.model_id,
        math_items=math_items,
        mc_items=mc_items,
        lora_output_dir=args.lora_output_dir,
        merged_output_dir=args.merged_output_dir,
        results_dir=args.results_dir,
        use_4bit=use_4bit,
        vram_gb=vram_gb,
        lr=args.lr,
        grad_accum_examples=args.grad_accum,
        math_batch_size=math_batch_size,
        max_seq_len=args.max_seq_len,
        seed=args.seed,
    )


if __name__ == "__main__":
    main()
