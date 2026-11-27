"""Build the RQ3 display figures from validated counts.

Inputs (read-only):
  analysis/rq3_evidence_investigation/final_verification/tables/V01-denominators.csv
  analysis/rq3_evidence_investigation/final_verification/tables/V01-per-detector.csv
  analysis/rq3_writing/displays/data/figB-transitions.csv   (transcription of validated counts)

Outputs:
  analysis/rq3_writing/displays/figures/fig-rq3-feedback-transitions.pdf   (main figure B)
  analysis/rq3_writing/displays/figures/fig-rq3-per-detector-exact.pdf      (supplementary figure S1)

Formatting only. No statistic is computed beyond proportions and percentage points that the
validated CSVs already contain (exact_before/after, exact_delta). The docstring of each builder
states which numbers are asserted against the upstream tables.

Usage: uv run python analysis/rq3_writing/displays/scripts/make_figures.py
"""

from __future__ import annotations

from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter, MultipleLocator

ROOT = Path(__file__).resolve().parents[4]
EVIDENCE = ROOT / "analysis/rq3_evidence_investigation/final_verification/tables"
DISPLAYS = ROOT / "analysis/rq3_writing/displays"
FIGURES = DISPLAYS / "figures"

COLUMN_WIDTH_IN = 84.0 / 25.4  # 84 mm, safe for a two-column journal column
INK = "#1a1a1a"
LIGHT = "#d9d9d9"
MID = "#7a7a7a"


def setup_style() -> None:
    mpl.rcParams.update(
        {
            "font.family": "serif",
            "font.serif": ["Nimbus Roman", "Times New Roman", "DejaVu Serif"],
            "mathtext.fontset": "stix",
            "font.size": 7,
            "axes.labelsize": 7,
            "xtick.labelsize": 6.5,
            "ytick.labelsize": 7,
            "axes.linewidth": 0.5,
            "xtick.major.width": 0.5,
            "ytick.major.width": 0.5,
            "xtick.major.size": 2.5,
            "ytick.major.size": 2.5,
            "xtick.minor.size": 1.5,
            "xtick.minor.width": 0.5,
            "pdf.fonttype": 42,
            "ps.fonttype": 42,
            "savefig.bbox": "tight",
            "savefig.pad_inches": 0.015,
            "figure.dpi": 300,
        }
    )


def load_transitions() -> pd.DataFrame:
    raw = pd.read_csv(DISPLAYS / "data/figB-transitions.csv", comment="#")
    denominators = pd.read_csv(EVIDENCE / "V01-denominators.csv")
    total = denominators.loc[denominators["cohort"] == "all pairs"].iloc[0]
    valid = denominators.loc[denominators["cohort"] == "valid only"].iloc[0]
    for column, key in (
        ("both_right", "both_right"),
        ("corrected", "corrected"),
        ("regressed", "regressed"),
        ("both_wrong", "both_wrong"),
    ):
        plotted = int(raw.loc[raw["event"] == key, "count"].iloc[0])
        if plotted != int(valid[column]):
            raise SystemExit(f"figure count {key}={plotted} != V01 {int(valid[column])}")
    panel_a = raw.loc[raw["panel"] == "a", "count"].sum()
    if int(panel_a) != int(total["valid"]):
        raise SystemExit("panel a counts do not partition the 24,835 valid pairs")
    return raw


def build_feedback_figure(transitions: pd.DataFrame) -> Path:
    """Panel a: exact-set corrections vs regressions. Panel b: alert gains vs losses."""
    count = dict(zip(transitions["event"], transitions["count"], strict=True))
    fig = plt.figure(figsize=(COLUMN_WIDTH_IN, 2.40))
    grid = fig.add_gridspec(2, 1, height_ratios=(2.0, 4.0), hspace=0.62)

    def bar(ax, y, value, positive_side):
        ax.barh(
            y,
            value,
            height=0.52,
            color=INK if positive_side else LIGHT,
            edgecolor=INK,
            linewidth=0.5,
            hatch=None if positive_side else "////",
            zorder=2,
        )
        ax.text(
            value + (70 if value > 0 else -70),
            y,
            f"{abs(value):,}",
            va="center",
            ha="left" if value > 0 else "right",
            fontsize=6.5,
            zorder=3,
        )

    ax_a = fig.add_subplot(grid[0])
    rows_a = [
        ("corrected", "Corrected", 1, 1),
        ("regressed", "Regressed", -1, 0),
    ]
    for key, label, sign, y in rows_a:
        bar(ax_a, y, sign * count[key], sign > 0)
    ax_a.set_yticks([row[3] for row in rows_a])
    ax_a.set_yticklabels([row[1] for row in rows_a])
    ax_a.set_ylim(-0.98, 1.42)
    ax_a.set_xlim(-2380, 1830)
    ax_a.set_xticks([-2000, -1000, 0, 1000])
    ax_a.xaxis.set_minor_locator(MultipleLocator(500))
    ax_a.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{int(value):,}"))
    ax_a.set_xlabel("Detector-candidate pairs")
    ax_a.text(
        -2360,
        -0.68,
        f"unchanged: both right {count['both_right']:,}, both wrong {count['both_wrong']:,}",
        fontsize=6,
        style="italic",
        color="#333333",
        va="center",
        ha="left",
    )
    ax_a.text(1800, -0.68, "net $-265$", fontsize=6.5, ha="right", va="center")
    ax_a.text(
        -0.02,
        1.02,
        "(a)",
        transform=ax_a.transAxes,
        fontsize=7.5,
        fontweight="bold",
        ha="right",
        va="bottom",
    )

    ax_b = fig.add_subplot(grid[1])
    rows_b = [
        ("newly_flagged", "Newly flagged", 1, 2.95),
        ("alert_lost", "Alert lost", -1, 1.95),
        ("false_alarm_added", "False alarm added", 1, 0.75),
        ("false_alarm_removed", "False alarm removed", -1, -0.25),
    ]
    for key, label, sign, y in rows_b:
        bar(ax_b, y, sign * count[key], sign > 0)
    ax_b.set_yticks([row[3] for row in rows_b])
    ax_b.set_yticklabels([row[1] for row in rows_b])
    ax_b.set_ylim(-0.85, 3.72)
    ax_b.set_xlim(-1080, 1880)
    ax_b.set_xticks([-1000, -500, 0, 500, 1000, 1500])
    ax_b.xaxis.set_minor_locator(MultipleLocator(250))
    ax_b.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{int(value):,}"))
    ax_b.set_xlabel("Detector-candidate pairs")
    ax_b.text(-1060, 3.42, "failing candidates", fontsize=6, style="italic", va="center", ha="left")
    ax_b.text(-1060, 1.28, "correct candidates", fontsize=6, style="italic", va="center", ha="left")
    ax_b.text(
        -0.02,
        1.02,
        "(b)",
        transform=ax_b.transAxes,
        fontsize=7.5,
        fontweight="bold",
        ha="right",
        va="bottom",
    )

    for ax in (ax_a, ax_b):
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        ax.tick_params(axis="y", length=0)
        ax.axvline(0, color=INK, linewidth=0.6, zorder=1)
        ax.grid(axis="x", color="#ececec", linewidth=0.4, zorder=0)
        ax.set_axisbelow(True)

    FIGURES.mkdir(parents=True, exist_ok=True)
    out = FIGURES / "fig-rq3-feedback-transitions.pdf"
    fig.savefig(out)
    fig.savefig(FIGURES / "preview-figB.png", dpi=300)
    plt.close(fig)
    return out


SHORT_NAMES = {
    "deepseek-v4.1-flash": "DeepSeek V4.1",
    "devstral-small-2:24b": "Devstral 24B",
    "gemma3:4b": "Gemma 3 4B",
    "gemma4:31b": "Gemma 4 31B",
    "glm-4.7-flash:latest": "GLM 4.7 Flash",
    "google/gemma-3-4b-it": "Gemma 3 4B IT",
    "google/gemma-4-E2B-it": "Gemma 4 E2B",
    "google/gemma-4-E4B-it": "Gemma 4 E4B",
    "gpt-oss:20b": "GPT-OSS 20B",
    "mimo-v2.6-flash": "MiMo V2.6",
    "muse-glimmer:30b": "Muse Glimmer 30B",
    "ornith-1.5:35b": "Ornith 1.5 35B",
    "qwen2.5-coder:32b": "Qwen2.5 Coder 32B",
    "qwen2.5-coder:7b": "Qwen2.5 Coder 7B",
    "qwen3-coder:30b": "Qwen3 Coder 30B",
    "qwen3.8:27b": "Qwen3.8 27B",
    "trained/gemma-4-e4b-balanced-accuracy-retrained": "FT balanced acc",
    "trained/gemma-4-e4b-balanced-macro-f1-best": "FT balanced MF1",
    "trained/gemma-4-e4b-best": "FT best",
    "trained/gemma-4-e4b-weighted-macro-f1-best": "FT weighted",
}


def build_per_detector_figure() -> Path:
    """Dumbbell of exact-set agreement before and after static feedback, 20 conditions."""
    df = pd.read_csv(EVIDENCE / "V01-per-detector.csv")
    if len(df) != 20:
        raise SystemExit(f"expected 20 detector conditions, found {len(df)}")
    df["delta_pp"] = (df["exact_after"] - df["exact_before"]) * 100.0
    df["label"] = df["detector"].map(SHORT_NAMES)
    if df["label"].isna().any():
        raise SystemExit(f"unmapped detector ids: {df.loc[df['label'].isna(), 'detector'].tolist()}")
    df = df.sort_values("delta_pp", ascending=True).reset_index(drop=True)
    improved = int((df["delta_pp"] > 0).sum())
    if improved != 12:
        raise SystemExit(f"expected 12 improving conditions, found {improved}")

    fig, ax = plt.subplots(figsize=(COLUMN_WIDTH_IN, 3.5))
    for y, row in df.iterrows():
        rising = row["delta_pp"] > 0
        ax.plot(
            [row["exact_before"], row["exact_after"]],
            [y, y],
            color=INK if rising else MID,
            linewidth=0.9,
            linestyle="-" if rising else (0, (2.2, 1.4)),
            solid_capstyle="butt",
            zorder=1,
        )
        ax.plot(
            row["exact_before"],
            y,
            marker="s",
            markersize=3.0,
            markerfacecolor="white",
            markeredgecolor=INK,
            markeredgewidth=0.5,
            linestyle="none",
            zorder=2,
        )
        ax.plot(
            row["exact_after"],
            y,
            marker="o",
            markersize=3.2,
            markerfacecolor=INK,
            markeredgecolor=INK,
            markeredgewidth=0.5,
            linestyle="none",
            zorder=3,
        )
        ax.text(
            1.015,
            y,
            f"{row['delta_pp']:+.1f}",
            transform=ax.get_yaxis_transform(),
            fontsize=6.2,
            va="center",
            ha="left",
            color=INK if rising else "#333333",
        )
    ax.set_yticks(range(len(df)))
    ax.set_yticklabels(df["label"], fontsize=6.4)
    ax.set_ylim(-0.7, len(df) - 0.3)
    ax.set_xlim(0.24, 0.91)
    ax.set_xlabel("Exact-set agreement (proportion of held-out candidates)")
    ax.text(0.02, 0.985, "change, pp", transform=ax.transAxes, fontsize=6.2, style="italic", ha="left", va="top")
    ax.text(0.005, 0.005, f"{improved} higher, {len(df) - improved} lower", transform=ax.transAxes, fontsize=6.2, style="italic", ha="left", va="bottom")
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.xaxis.set_major_locator(MultipleLocator(0.1))
    ax.xaxis.set_major_formatter(FuncFormatter(lambda value, _: f"{value:.1f}"))
    ax.grid(axis="x", color="#e6e6e6", linewidth=0.4, zorder=0)

    FIGURES.mkdir(parents=True, exist_ok=True)
    out = FIGURES / "fig-rq3-per-detector-exact.pdf"
    fig.savefig(out)
    fig.savefig(FIGURES / "preview-figS1.png", dpi=300)
    plt.close(fig)
    return out


def main() -> None:
    setup_style()
    transitions = load_transitions()
    for path in (build_feedback_figure(transitions), build_per_detector_figure()):
        print(path.relative_to(ROOT))


if __name__ == "__main__":
    main()
