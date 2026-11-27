"""Render the four manuscript figures at the actual sn-jnl column width.

Read existing, validated derived tables; never rewrite evidence or run models.
Run from the project root with uv run python sqj/figures/generate_column_figures.py.
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
WIDTH = 76 / 25.4  # Exact iicol column width, in inches.
SOURCES = {
    "consensus": ROOT / "analysis/rq1_writing/plots/out/rq1-consensus-k.csv",
    "alerts": ROOT / "analysis/rq1_writing/plots/out/rq1-alert-cells.csv",
    "specialization": ROOT / "analysis/rq2_evidence_investigation/tables/RQ2-conditions-validated.csv",
    "feedback": ROOT / "analysis/rq3_writing/displays/data/figB-transitions.csv",
    "feedback_check": ROOT / "analysis/rq3_evidence_investigation/final_verification/tables/V01-denominators.csv",
}


def read_rows(name: str) -> list[dict[str, str]]:
    with SOURCES[name].open(newline="") as stream:
        return list(csv.DictReader(line for line in stream if not line.startswith("#")))


def style() -> None:
    plt.rcParams.update({
        "font.family": "DejaVu Sans",
        "font.size": 8.5,
        "axes.labelsize": 8.5,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "legend.fontsize": 8,
        "axes.linewidth": 0.65,
        "hatch.linewidth": 0.5,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "savefig.bbox": None,
    })


def clean_axes(ax, *, grid: bool = True) -> None:
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(length=2.5, width=0.6)
    if grid:
        ax.grid(color="0.88", linewidth=0.45)
        ax.set_axisbelow(True)


def save(fig, filename: str) -> None:
    fig.savefig(OUT / filename)
    plt.close(fig)


def consensus() -> None:
    rows = read_rows("consensus")
    assert [r["reference_class"] for r in rows] == ["runtime", "functional", "syntax"]
    assert [int(r["support"]) for r in rows] == [79, 272, 17]
    fig = plt.figure(figsize=(WIDTH, 2.0))
    ax = fig.add_axes((0.32, 0.27, 0.65, 0.52))
    shades = ("0.15", "0.68", "white")
    for y, row in enumerate(rows):
        counts = [int(row[key]) for key in ("k0_none", "k_partial", "k_all")]
        support = int(row["support"])
        assert sum(counts) == support
        left = 0.0
        for part, count in enumerate(counts):
            share = count / support * 100
            if count:
                ax.barh(y, share, left=left, height=0.58, color=shades[part],
                        edgecolor="black", linewidth=0.6, hatch="///" if part == 2 else None)
                if share >= 6:
                    ax.text(left + share / 2, y, str(count), ha="center", va="center",
                            fontsize=8, color="white" if part == 0 else "black",
                            bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.6}
                            if part == 2 else None)
            left += share
    ax.set_yticks(range(3), [f"{r['reference_class'].capitalize()}\n(n = {r['support']})" for r in rows])
    ax.invert_yaxis()
    ax.set_xlim(0, 100)
    ax.set_xticks((0, 50, 100))
    ax.set_xlabel("Share of class (%)")
    ax.tick_params(axis="y", length=0)
    clean_axes(ax, grid=False)
    handles = [Patch(facecolor=shade, edgecolor="black", hatch="///" if i == 2 else None,
                     label=label) for i, (shade, label) in enumerate(zip(shades, ("None", "Some", "All"), strict=True))]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.52, 0.99),
               frameon=False, ncol=3, handlelength=1.15, columnspacing=0.8, handletextpad=0.35)
    save(fig, "rq1-consensus.pdf")


def alert_tradeoff() -> None:
    rows = read_rows("alerts")
    assert len(rows) == 16
    assert sum(r["block"] == "slm" for r in rows) == 14
    fig = plt.figure(figsize=(WIDTH, 3.05))
    ax = fig.add_axes((0.20, 0.23, 0.75, 0.59))
    points = {}
    for block, marker, face, label in (
        ("slm", "o", "0.25", "SLMs (n = 14)"),
        ("hosted", "s", "white", "Hosted (n = 2)"),
    ):
        group = [r for r in rows if r["block"] == block]
        coords = []
        for r in group:
            tp, fp, fn, tn = (int(r[k]) for k in ("tp", "fp", "fn", "tn"))
            assert tp + fn == 343 and fp + tn == 900
            point = (100 * fp / (fp + tn), 100 * tp / (tp + fn))
            coords.append(point)
            points[r["model"]] = point
        ax.scatter(*zip(*coords), marker=marker, s=24, facecolor=face,
                   edgecolor="black", linewidth=0.7, label=label, zorder=3)
    for model, label, position in (
        ("google/gemma-4-E4B-it", "Gemma 4\nE4B IT", (38, 91)),
        ("gemma3:4b", "Gemma 3\n4B", (66, 66)),
        ("muse-glimmer:30b", "Muse\nGlimmer", (17, 39)),
    ):
        ax.annotate(label, points[model], xytext=position, fontsize=8,
                    ha="center", va="center", arrowprops={"arrowstyle": "-", "linewidth": 0.6})
    ax.set(xlim=(-2, 85), ylim=(33, 101), xticks=(0, 20, 40, 60, 80), yticks=(40, 60, 80, 100))
    ax.set_xlabel("False alarms (%)\n900 correct candidates")
    ax.set_ylabel("Failure-alert recall (%)")
    clean_axes(ax)
    fig.legend(*ax.get_legend_handles_labels(), loc="upper center", bbox_to_anchor=(0.57, 1),
               frameon=False, handletextpad=0.4, labelspacing=0.35)
    save(fig, "rq1-alert-tradeoff.pdf")


def specialization() -> None:
    rows = {r["condition"]: r for r in read_rows("specialization")}
    designs = (
        ("base-e4b", "Base E4B", "s", "black"),
        ("ft-best", "Best exact", "o", "0.25"),
        ("ft-weighted-mf1", "Weighted Macro-F1", "^", "0.38"),
        ("ft-balanced-mf1", "Balanced Macro-F1", "D", "0.48"),
        ("ft-balanced-acc", "Balanced accuracy", "x", "0.15"),
    )
    fig = plt.figure(figsize=(WIDTH, 3.65))
    ax = fig.add_axes((0.20, 0.40, 0.75, 0.55))
    for key, label, marker, color in designs:
        row = rows[key]
        assert int(row["n_candidates"]) == 1243
        ax.scatter(float(row["alert_recall"]) * 100, float(row["alert_precision"]) * 100,
                   marker=marker, s=37, color=color, label=label, linewidths=1.15,
                   facecolors="none" if marker in ("o", "s", "D") else color, zorder=3)
    ax.set(xlim=(60, 100), ylim=(25, 78), xticks=(60, 70, 80, 90, 100), yticks=(30, 40, 50, 60, 70))
    ax.set_xlabel("Failure-alert recall (%)")
    ax.set_ylabel("Failure-alert precision (%)")
    clean_axes(ax)
    fig.legend(*ax.get_legend_handles_labels(), loc="lower center", bbox_to_anchor=(0.55, 0.005),
               frameon=False, labelspacing=0.45, handletextpad=0.5)
    save(fig, "rq2-precision-recall.pdf")


def feedback() -> None:
    counts = {r["event"]: int(r["count"]) for r in read_rows("feedback")}
    valid = next(r for r in read_rows("feedback_check") if r["cohort"] == "valid only")
    for key in ("both_right", "both_wrong", "corrected", "regressed"):
        assert counts[key] == int(valid[key])
    assert sum(counts[k] for k in ("both_right", "both_wrong", "corrected", "regressed")) == 24835
    fig = plt.figure(figsize=(WIDTH, 4.65))
    ax_a = fig.add_axes((0.35, 0.75, 0.60, 0.14))
    ax_b = fig.add_axes((0.35, 0.19, 0.60, 0.36))

    def bars(ax, events) -> None:
        for key, label, y, toward in events:
            value = counts[key]
            ax.barh(y, value, height=0.55, facecolor="0.15" if toward else "white",
                    edgecolor="black", linewidth=0.6, hatch=None if toward else "////", zorder=3)
            inside = value >= 500
            ax.text(value - 65 if inside else value + 65, y, f"{value:,}",
                    ha="right" if inside else "left", va="center", fontsize=8,
                    color="white" if inside and toward else "black",
                    bbox={"facecolor": "white", "edgecolor": "none", "pad": 0.6}
                    if inside and not toward else None, zorder=4)
        ax.set_yticks([r[2] for r in events], [r[1] for r in events])
        ax.set_xlim(0, 2200)
        ax.set_xticks((0, 1000, 2000), ("0", "1,000", "2,000"))
        clean_axes(ax)
        ax.tick_params(axis="y", length=0)

    bars(ax_a, (("corrected", "Corrected", 1, True), ("regressed", "Regressed", 0, False)))
    ax_a.set_ylim(-0.65, 1.65)
    fig.text(0.02, 0.965, "(a) Exact-set agreement", fontsize=8.5, weight="bold")
    fig.text(0.03, 0.64,
             f"Unchanged: {counts['both_right']:,} right; {counts['both_wrong']:,} wrong\n"
             f"Net exact decisions: {counts['corrected'] - counts['regressed']:+,}",
             fontsize=8, linespacing=1.5)

    bars(ax_b, (("newly_flagged", "Newly\nflagged", 3.5, True),
                ("alert_lost", "Alert\nlost", 2.5, False),
                ("false_alarm_added", "False alarm\nadded", 1, False),
                ("false_alarm_removed", "False alarm\nremoved", 0, True)))
    ax_b.set_ylim(-0.65, 4.6)
    ax_b.text(0, 4.2, "Failing candidates", fontsize=8, va="center")
    ax_b.text(0, 1.7, "Correct candidates", fontsize=8, va="center")
    ax_b.set_xlabel("Detector-candidate pairs")
    fig.text(0.02, 0.59, "(b) Failure alerts", fontsize=8.5, weight="bold")
    fig.legend(handles=[Patch(facecolor="0.15", edgecolor="black", label="Toward reference"),
                        Patch(facecolor="white", edgecolor="black", hatch="////", label="Away from reference")],
               loc="lower center", bbox_to_anchor=(0.53, 0.005), frameon=False, labelspacing=0.4)
    save(fig, "rq3-feedback-transitions.pdf")


def main() -> None:
    before = {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in SOURCES.values()}
    style()
    consensus()
    alert_tradeoff()
    specialization()
    feedback()
    assert all(hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest for name, digest in before.items())
    (OUT / "column-figure-sources.json").write_text(json.dumps({"column_width_mm": 76, "inputs_sha256": before}, indent=2) + "\n")
    print("Rendered four 76 mm vector figures; source tables unchanged.")


if __name__ == "__main__":
    main()
