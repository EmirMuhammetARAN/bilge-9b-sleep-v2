"""Generate benchmark comparison and ablation figures from verified results JSONs."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
RESULTS_DIR = REPO_ROOT / "results"
ASSETS_DIR = REPO_ROOT / "assets"

OFFICIAL_SCORES = {
    "ARC-Challenge-TR": 54.35,
    "Hellaswag-TR": 58.40,
    "PIQA-TR": 72.91,
    "GSM8K-TR": 51.48,
    "4-Task Avg": 59.29,
}


def _load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _extract_scores(merged_path: Path, fallback_mc_path: Path | None = None) -> dict[str, float]:
    data = _load_json(merged_path)["results"]
    mc_data = _load_json(fallback_mc_path)["results"] if fallback_mc_path else data

    arc = data["bilgem_arc_challenge_tr"]["acc_norm,none"] * 100.0
    hs = mc_data["bilgem_hellaswag_tr"]["acc_norm,none"] * 100.0
    piqa = mc_data["bilgem_piqa_tr"]["acc_norm,none"] * 100.0
    gsm = data["bilgem_gsm8k_tr"]["exact_match,strict-match"] * 100.0
    avg = (arc + hs + piqa + gsm) / 4.0

    return {
        "ARC-Challenge-TR": arc,
        "Hellaswag-TR": hs,
        "PIQA-TR": piqa,
        "GSM8K-TR": gsm,
        "4-Task Avg": avg,
    }


def _apply_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "DejaVu Sans",
            "axes.edgecolor": "#CBD5E1",
            "axes.linewidth": 0.9,
            "axes.grid": True,
            "grid.color": "#E2E8F0",
            "grid.linestyle": "--",
            "grid.linewidth": 0.7,
            "axes.axisbelow": True,
            "figure.facecolor": "#FFFFFF",
            "axes.facecolor": "#F8FAFC",
        }
    )


def plot_benchmark_comparison(clean_base: dict[str, float], sleep_v2: dict[str, float]) -> Path:
    labels = ["ARC-Challenge-TR", "Hellaswag-TR", "PIQA-TR", "GSM8K-TR", "4-Task Avg"]
    official_vals = [OFFICIAL_SCORES[k] for k in labels]
    base_vals = [clean_base[k] for k in labels]
    v2_vals = [sleep_v2[k] for k in labels]

    x = np.arange(len(labels))
    width = 0.25

    fig, ax = plt.subplots(figsize=(11.2, 6.2), dpi=300)
    b1 = ax.bar(x - width, official_vals, width, label="Official Bilge-9B-base", color="#94A3B8", edgecolor="white", linewidth=0.6)
    b2 = ax.bar(x, base_vals, width, label="Clean Baseline (Phase 1)", color="#3B82F6", edgecolor="white", linewidth=0.6)
    b3 = ax.bar(x + width, v2_vals, width, label="Bilge-9B-Sleep-v2 (Ours)", color="#0F766E", edgecolor="white", linewidth=0.6)

    for bars, color in ((b1, "#475569"), (b2, "#1D4ED8")):
        for bar in bars:
            h = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2.0,
                h + 0.7,
                f"{h:.2f}",
                ha="center",
                va="bottom",
                fontsize=7.7,
                color=color,
                fontweight="bold",
            )

    for bar, off_v in zip(b3, official_vals):
        h = bar.get_height()
        delta = h - off_v
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            h + 0.7,
            f"{h:.2f}",
            ha="center",
            va="bottom",
            fontsize=8.2,
            color="#0F766E",
            fontweight="bold",
        )
        ax.text(
            bar.get_x() + bar.get_width() / 2.0,
            h + 3.4,
            f"+{delta:.2f}",
            ha="center",
            va="bottom",
            fontsize=7.3,
            color="#FFFFFF",
            fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.22", facecolor="#0D9488", edgecolor="none"),
        )

    ax.axvline(x=3.5, color="#94A3B8", linestyle=":", linewidth=1.1, alpha=0.8)
    ax.set_ylabel("Score (%)", fontsize=11, fontweight="bold", color="#1E293B")
    ax.set_xticks(x)
    ax.set_xticklabels(labels, fontsize=10, fontweight="bold", color="#1E293B")
    ax.set_ylim(38, 86)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.suptitle(
        "Bilge-9B-Sleep-v2 vs Official Bilge-9B-base on Turkish Benchmarks",
        fontsize=14,
        fontweight="bold",
        color="#0F172A",
        y=0.955,
    )
    fig.text(
        0.5,
        0.895,
        "Zero-leakage 4-bit QLoRA on single NVIDIA L4 (24 GB)  |  Badges show delta vs Official Bilge-9B-base  |  GSM8K-TR uses strict exact match",
        ha="center",
        fontsize=9,
        color="#475569",
    )

    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, -0.10),
        ncol=3,
        frameon=False,
        fontsize=9.5,
    )
    plt.subplots_adjust(left=0.07, right=0.98, top=0.83, bottom=0.17)

    out_path = ASSETS_DIR / "benchmark_comparison.png"
    fig.savefig(out_path, dpi=300, facecolor="white")
    plt.close(fig)
    return out_path


def plot_ablation_and_errors(
    clean_base: dict[str, float],
    s65: dict[str, float],
    sleep_v2: dict[str, float],
) -> Path:
    cm_base = _load_json(RESULTS_DIR / "baseline_bilge9b_v2" / "diagnostics_summary.json")["mc_diagnostics"]["bilgem_arc_challenge_tr"]["margin_buckets"]["clear_miss (>=0.25)"]
    cm_s65 = _load_json(RESULTS_DIR / "sleep_v2_s65" / "diagnostics_summary.json")["mc_diagnostics"]["bilgem_arc_challenge_tr"]["margin_buckets"]["clear_miss (>=0.25)"]
    cm_v2 = _load_json(RESULTS_DIR / "sleep_v2" / "diagnostics_summary.json")["mc_diagnostics"]["bilgem_arc_challenge_tr"]["margin_buckets"]["clear_miss (>=0.25)"]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.4, 4.9), dpi=300)

    # Left panel: ARC-Challenge-TR clear_miss error reduction
    err_labels = ["Clean Baseline\n(scale = 0.00)", "Sleep-v2\n(scale = 0.65)", "Sleep-v2\n(scale = 1.00)"]
    err_vals = [cm_base, cm_s65, cm_v2]
    colors = ["#94A3B8", "#3B82F6", "#0F766E"]
    bars = ax1.bar(err_labels, err_vals, width=0.52, color=colors, edgecolor="white", linewidth=0.8)
    for bar in bars:
        h = bar.get_height()
        ax1.text(
            bar.get_x() + bar.get_width() / 2.0,
            h + 5,
            f"{int(h)}",
            ha="center",
            va="bottom",
            fontsize=10.5,
            fontweight="bold",
            color="#0F172A",
        )

    pct_drop = (cm_base - cm_v2) / cm_base * 100.0
    ax1.annotate(
        f"-{cm_base - cm_v2} errors\n(-{pct_drop:.1f}%)",
        xy=(1.74, cm_v2 - 12),
        xytext=(1.22, cm_base - 14),
        ha="center",
        fontsize=9,
        fontweight="bold",
        color="#0F766E",
        bbox=dict(boxstyle="round,pad=0.3", facecolor="#CCFBF1", edgecolor="#0D9488", linewidth=0.9),
        arrowprops=dict(arrowstyle="->", color="#0D9488", lw=1.4, connectionstyle="arc3,rad=0.18"),
    )
    ax1.set_title("ARC-Challenge-TR High-Confidence Errors\n(margin >= 0.25, lower is better)", fontsize=11, fontweight="bold", color="#0F172A", pad=12)
    ax1.set_ylabel("Error Count (n = 1,172 total)", fontsize=9.8, color="#334155")
    ax1.set_ylim(0, cm_base * 1.24)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)

    # Right panel: LoRA scaling trade-off
    scales = [0.0, 0.65, 1.0]
    arc_series = [clean_base["ARC-Challenge-TR"], s65["ARC-Challenge-TR"], sleep_v2["ARC-Challenge-TR"]]
    gsm_series = [clean_base["GSM8K-TR"], s65["GSM8K-TR"], sleep_v2["GSM8K-TR"]]
    avg_series = [clean_base["4-Task Avg"], s65["4-Task Avg"], sleep_v2["4-Task Avg"]]

    ax2.plot(scales, arc_series, marker="o", linewidth=2.4, markersize=7, color="#0F766E", label="ARC-Challenge-TR")
    ax2.plot(scales, gsm_series, marker="s", linewidth=2.4, markersize=6.5, color="#D97706", label="GSM8K-TR (strict)")
    ax2.plot(scales, avg_series, marker="^", linewidth=2.4, markersize=7, color="#2563EB", linestyle="--", label="4-Task Avg")

    ax2.axhline(OFFICIAL_SCORES["ARC-Challenge-TR"], color="#0F766E", linestyle=":", linewidth=1.0, alpha=0.55)
    ax2.text(0.02, OFFICIAL_SCORES["ARC-Challenge-TR"] - 1.3, "Official ARC (54.35)", fontsize=7.2, color="#0F766E", alpha=0.85)

    for s, a, g, v in zip(scales, arc_series, gsm_series, avg_series):
        a_off = 0.75 if s != 1.0 else -1.45
        g_off = 0.75 if s != 1.0 else 0.95
        ax2.text(s, a + a_off, f"{a:.2f}", ha="center", fontsize=7.9, color="#0F766E", fontweight="bold")
        ax2.text(s, g + g_off, f"{g:.2f}", ha="center", fontsize=7.9, color="#B45309", fontweight="bold")
        ax2.text(s, v + 0.85, f"{v:.2f}", ha="center", fontsize=7.9, color="#1D4ED8", fontweight="bold")

    ax2.set_title("LoRA Merge Scaling Trade-off\n(lora_alpha = 32 x scale)", fontsize=11, fontweight="bold", color="#0F172A", pad=12)
    ax2.set_xlabel("Adapter Scale", fontsize=9.8, color="#334155")
    ax2.set_ylabel("Score (%)", fontsize=9.8, color="#334155")
    ax2.set_xticks(scales)
    ax2.set_xticklabels(["0.00\n(Base)", "0.65\n(α=20.8)", "1.00\n(α=32.0)"])
    ax2.set_xlim(-0.12, 1.13)
    ax2.set_ylim(43.5, 67.5)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="lower right", frameon=True, facecolor="white", edgecolor="#E2E8F0", fontsize=8.4)

    fig.suptitle(
        "Why Sleep-v2 (scale = 1.00) Was Selected: Contrastive Error Reduction & Scaling Ablation",
        fontsize=12.8,
        fontweight="bold",
        color="#0F172A",
        y=0.98,
    )
    plt.subplots_adjust(left=0.07, right=0.97, top=0.80, bottom=0.16, wspace=0.25)

    out_path = ASSETS_DIR / "ablation_and_error_reduction.png"
    fig.savefig(out_path, dpi=300, facecolor="white")
    plt.close(fig)
    return out_path


def main() -> None:
    _apply_style()
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    clean_base = _extract_scores(
        RESULTS_DIR / "baseline_bilge9b_v2" / "results_merged.json",
        fallback_mc_path=RESULTS_DIR / "baseline_bilge9b" / "results_merged.json",
    )
    sleep_v2 = _extract_scores(RESULTS_DIR / "sleep_v2" / "results_merged.json")
    s65 = _extract_scores(RESULTS_DIR / "sleep_v2_s65" / "results_merged.json")

    p1 = plot_benchmark_comparison(clean_base, sleep_v2)
    p2 = plot_ablation_and_errors(clean_base, s65, sleep_v2)
    print(f"Generated: {p1}")
    print(f"Generated: {p2}")


if __name__ == "__main__":
    main()
