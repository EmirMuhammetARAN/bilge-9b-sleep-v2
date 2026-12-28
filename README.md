# Bilge-9B-Sleep-v2 — Zero-Leakage Turkish Reasoning Post-Training

Reproducible `lm-evaluation-harness` benchmark suite, error diagnostics, and zero-leakage QLoRA post-training pipeline for **`BILGEM-AI/Bilge-9B-base`** across the four official TÜBİTAK BİLGEM Turkish benchmarks (`ARC-Challenge-TR`, `Hellaswag-TR`, `PIQA-TR`, `GSM8K-TR`).

- **LoRA Adapter (Hugging Face):** <https://huggingface.co/emiraran/bilge-9b-sleep-v2-lora>
- **Source Code (GitHub):** <https://github.com/EmirMuhammetARAN/bilge-9b-sleep-v2>

> **License note:** This repository contains only evaluation configs, training code, and summary metrics. Base model weights remain subject to the gated license of [`BILGEM-AI/Bilge-9B-base`](https://huggingface.co/BILGEM-AI/Bilge-9B-base).

![Benchmark comparison between Official Bilge-9B-base, Clean Baseline, and Bilge-9B-Sleep-v2](assets/benchmark_comparison.png)

## Results

All evaluations use `lm-evaluation-harness` with `dtype=bfloat16`, `add_bos_token=True`, `repetition_penalty=1.0`, and `top_p=1.0`. Overriding the base model's `generation_config.json` defaults (`repetition_penalty: 1.1`, `top_p: 0.9`) strictly inside the deterministic math eval config established a clean baseline of `60.55` average. **`Bilge-9B-Sleep-v2`** improves over all four published `Bilge-9B-base` scores simultaneously:

| Benchmark | Metric | Official `Bilge-9B-base` | Clean Baseline | **Bilge-9B-Sleep-v2 (`scale=1.0`)** | Delta vs Official | Delta vs Clean Baseline |
| :--- | :--- | ---: | ---: | ---: | ---: | ---: |
| `ARC-Challenge-TR` | `acc_norm` | 54.35 | 46.25 | **56.23** | **+1.88** | **+9.98** |
| `Hellaswag-TR` | `acc_norm` | 58.40 | 65.77 | **67.44** | **+9.04** | **+1.67** |
| `PIQA-TR` | `acc_norm` | 72.91 | 72.20 | **74.27** | **+1.36** | **+2.07** |
| `GSM8K-TR` | `exact_match (strict)` | 51.48 | **58.00** | **56.86** *(flex: 57.01)* | **+5.38** | -1.14 |
| **4-Task Average** | - | **59.29** | **60.55** | **63.70** | **+4.41** | **+3.15** |

> An earlier mixed-SFT + Dreaming experiment (`Sleep-v1`) reached `60.07` average (`PIQA-TR: 73.29`) while regressing `GSM8K-TR` to `55.50` due to Wikipedia/stories dilution inside a small LoRA adapter, so it was dropped in favor of `Sleep-v2`.

### Decoding Parameter Trade-off Check

To verify why `BILGEM-AI/Bilge-9B-base` ships with `repetition_penalty=1.1` and `top_p=0.9`, I ran a 6-prompt open-ended Turkish generation check on a Tesla T4 (4-bit NF4, `max_new_tokens=180`):

| Config | Avg `distinct_3` | Avg Repeated 4-Gram Rate | Infinite Loops |
| :--- | ---: | ---: | ---: |
| Base default (`rp=1.1, top_p=0.9, temp=0.7`) | **1.0000** | **0.0%** | **0 / 6** |
| Math greedy (`rp=1.0, top_p=1.0, do_sample=False`) | 0.8220 | 16.5% | 1 / 6 *(story prompt, 89.5% rep-4)* |

The model's original `generation_config.json` is left untouched; disabling repetition penalty helps deterministic math accuracy at the direct cost of repetition loops in open-ended Turkish generation.

### Error Reduction & Adapter Scaling Ablation

![ARC-Challenge-TR high-confidence error reduction and LoRA scaling ablation](assets/ablation_and_error_reduction.png)

| Variant | `lora_alpha` | ARC-Challenge-TR | Hellaswag-TR | PIQA-TR | GSM8K-TR (`strict` / `flex`) | 4-Task Avg |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: |
| `Sleep-v2` (`scale=0.65`) | 20.8 | 52.82 | 66.60 | 73.39 | **57.92** / **58.00** | 62.68 |
| **`Sleep-v2` (`scale=1.00`, Released)** | **32.0** | **56.23** | **67.44** | **74.27** | 56.86 / 57.01 | **63.70** |

`scale=0.65` restores `GSM8K-TR` to the clean baseline (`58.00` flexible) but drops `ARC-Challenge-TR` below the published baseline (`52.82 < 54.35`). I released `scale=1.00` because it beats all four official scores simultaneously and reduces high-confidence `ARC-Challenge-TR` errors (`margin >= 0.25`) from **`237` to `149` (`-37.1%`)**.

## Methodology & Zero-Leakage Audit

1. **Leakage Guard (`train/build_dataset.py`, `train/common.py`):**
   - Filters out all `1,172` test IDs from `BILGEM-AI/ARC-Challenge-TR` (`split="test"`), asserting **`0` overlapping IDs** against `malhajar/arc-tr` (`ARC-Challenge` + `ARC-Easy` `train`/`validation`).
   - Runs normalized exact-hash and 8-gram overlap checks against all four held-out splits (`gsm8k_tr_test`: 1,319; `arc_challenge_tr_test`: 1,172; `hellaswag_tr_validation`: 1,554; `piqa_tr_validation`: 1,838), dropping `14` GSM8K, `8` ARC, and `2` PIQA training rows (`results/sleep_v2/dataset_stats_v2.json`).
2. **Part A — Pure 5-Shot *Dreaming* (`train/train_sleep_v2.py`):**
   - Generates `K=4` candidates per prompt from raw `BILGEM-AI/Bilge-9B-base` across `1,500` multi-step (`>=4` steps) `BILGEM-AI/GSM8K-TR` training prompts (`70.0%` solved = `1,050/1,500`), keeping `1,815` verified solutions plus `1,228` unsolved `>=5`-step reference solutions (`3,043` math items).
3. **Part B — Joint Completion-Only Math + Contrastive MC Ranking:**
   - Single-epoch 4-bit NF4 QLoRA (`r=16, lora_alpha=32, lr=2.5e-5`, cosine schedule, `235` optimizer steps, `7,540` total examples = `3,043` math + `4,201` clean `malhajar/arc-tr` + `296` 2x-oversampled `BILGEM-AI/PIQA-TR`) on a single 24 GB NVIDIA L4 GPU (`23.66 GB` VRAM).
   - Math uses completion-only cross-entropy (`Soru: ...\nCevap:` masked to `-100`); MC uses a single forward pass over all `M` choices with temperature-scaled (`T=0.2`) length-normalized log-likelihood ranking loss + `0.25` gold-token NLL. `Hellaswag-TR` has no training split and is never touched during training.

## Repository Layout

```text
bilgem/
├── assets/
│   ├── benchmark_comparison.png            # Official vs Clean Baseline vs Sleep-v2
│   └── ablation_and_error_reduction.png    # ARC clear_miss drop & LoRA scaling ablation
├── eval/
│   ├── diagnose_errors.py                  # Error taxonomy, margin/rank & step-length analyzer
│   └── tasks/bilgem_tr/                    # Custom lm-eval YAML tasks & Turkish prompt utils
├── results/
│   ├── baseline_bilge9b/                   # Clean baseline outputs for Hellaswag-TR & PIQA-TR
│   ├── baseline_bilge9b_v2/                # Clean baseline outputs for ARC-TR & GSM8K-TR (post-config fix)
│   ├── sleep_v2/                           # Released Sleep-v2 metrics, stats & diagnostics
│   └── sleep_v2_s65/                       # Scale=0.65 ablation metrics & diagnostics
├── scripts/
│   ├── verify_tasks.py                     # CPU YAML, live HF schema & smoke verification
│   └── generate_figures.py                 # Reproduces both PNG figures from results/
├── train/
│   ├── common.py                           # Shared LeakageGuard, dream verifier & load helpers
│   ├── build_dataset.py                    # Zero-leakage dataset & 5-shot prefix builder
│   └── train_sleep_v2.py                   # 5-shot Dreaming + joint contrastive trainer & merge
├── requirements.txt
└── .gitignore
```

## Reproduction

```bash
# 1. Verify task configs and Hugging Face schemas on CPU
python scripts/verify_tasks.py

# 2. Build zero-leakage dataset and train Sleep-v2
python train/build_dataset.py --output_dir data/sleep_v2
python train/train_sleep_v2.py \
  --data_dir data/sleep_v2 \
  --lora_output_dir outputs/bilge_9b_sleep_v2 \
  --merged_output_dir /content/bilge_9b_sleep_v2_merged \
  --results_dir results/sleep_v2

# 3. Evaluate MC and GSM8K-TR sequentially (avoids --batch_size auto OOM)
python -m lm_eval \
  --model hf \
  --model_args pretrained=/content/bilge_9b_sleep_v2_merged,dtype=bfloat16,add_bos_token=True \
  --include_path eval/tasks/bilgem_tr \
  --tasks bilgem_arc_challenge_tr,bilgem_hellaswag_tr,bilgem_piqa_tr \
  --batch_size 8 \
  --log_samples \
  --output_path results/sleep_v2

python -m lm_eval \
  --model hf \
  --model_args pretrained=/content/bilge_9b_sleep_v2_merged,dtype=bfloat16,add_bos_token=True \
  --include_path eval/tasks/bilgem_tr \
  --tasks bilgem_gsm8k_tr \
  --batch_size 4 \
  --log_samples \
  --output_path results/sleep_v2

python eval/diagnose_errors.py --results_dir results/sleep_v2 --output_dir results/sleep_v2
python scripts/generate_figures.py
```
