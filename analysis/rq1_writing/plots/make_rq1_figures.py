#!/usr/bin/env python3
"""RQ1 figures for the Software Quality Journal manuscript.

Reads the frozen canonical RQ1 records and rebuilds, from scratch, the
candidate-level majority label sets used by every RQ1 claim.  Writes two
manuscript PDFs into sqj/figures/ and the derivation tables into
analysis/rq1_writing/plots/out/ so that each plotted number can be audited.

Rules implemented here (RQ1-SOURCE-CONTRACT.md):
  * primary unit is the candidate;
  * three identical requests per candidate and detector are collapsed per
    label: a label is kept when at least 2 of 3 replicas predict it;
  * roster for the headline figures is the 14 general-purpose SLMs
    (11 local + 3 Hugging Face Gemma base checkpoints);
  * the two hosted models are kept only as a separately marked comparator
    block and are never mixed into the 14-SLM counts;
  * k is the number of the 14 SLMs whose majority label set contains the
    reference class of the candidate.

No value is smoothed, imputed or hand-edited.

Usage:
    uv run python analysis/rq1_writing/plots/make_rq1_figures.py
"""

from __future__ import annotations

import collections
import csv
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

REPO = Path(__file__).resolve().parents[3]
EVIDENCE = REPO / "analysis" / "rq1_evidence_investigation"
ROWS_CSV = EVIDENCE / "provenance" / "canonical_rq1_rows.csv"
OVERALL_CSV = EVIDENCE / "reliability" / "A04-detector-overall.csv"
OUT_DIR = Path(__file__).resolve().parent / "out"
FIG_DIR = REPO / "sqj" / "figures"

LABELS = ("correct", "functional", "runtime", "syntax")
ERROR_LABELS = frozenset({"functional", "runtime", "syntax"})
SLM_ROLES = {"general_local", "general_hf_gemma"}

# Display names used in the manuscript (Setup table conventions).
DISPLAY = {
    "devstral-small-2:24b": "Devstral Small 2 24B",
    "gemma3:4b": "Gemma 3 4B",
    "gemma4:31b": "Gemma 4 31B",
    "glm-4.7-flash:latest": "GLM 4.7 Flash",
    "google/gemma-3-4b-it": "Gemma 3 4B IT",
    "google/gemma-4-E2B-it": "Gemma 4 E2B IT",
    "google/gemma-4-E4B-it": "Gemma 4 E4B IT",
    "gpt-oss:20b": "GPT-OSS 20B",
    "mimo-v2.6-flash": "MiMo V2.6 Flash",
    "muse-glimmer:30b": "Muse Glimmer 30B",
    "ornith-1.5:35b": "Ornith 1.5 35B",
    "qwen2.5-coder:32b": "Qwen 2.5 Coder 32B",
    "qwen2.5-coder:7b": "Qwen 2.5 Coder 7B",
    "qwen3-coder:30b": "Qwen 3 Coder 30B",
    "qwen3.8:27b": "Qwen 3.8 27B",
    "deepseek-v4.1-flash": "DeepSeek V4.1 Flash",
}

MODEL_ORDER = [
    "devstral-small-2:24b",
    "gemma3:4b",
    "gemma4:31b",
    "glm-4.7-flash:latest",
    "google/gemma-3-4b-it",
    "google/gemma-4-E2B-it",
    "google/gemma-4-E4B-it",
    "gpt-oss:20b",
    "muse-glimmer:30b",
    "ornith-1.5:35b",
    "qwen2.5-coder:32b",
    "qwen2.5-coder:7b",
    "qwen3-coder:30b",
    "qwen3.8:27b",
]
HOSTED_ORDER = ["deepseek-v4.1-flash", "mimo-v2.6-flash"]


def parse_label_set(value: str) -> frozenset[str]:
    value = (value or "").strip()
    if not value:
        return frozenset()
    return frozenset(part for part in value.split("|") if part)


def load_rows() -> list[dict]:
    with ROWS_CSV.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    if not rows:
        raise SystemExit(f"no rows in {ROWS_CSV}")
    return rows


def majority_sets(rows: list[dict], models: list[str]) -> dict[tuple[str, str], frozenset[str]]:
    """Per-label majority over the three replicas, for the given detectors."""
    tally: dict[tuple[str, str], collections.Counter] = collections.defaultdict(collections.Counter)
    for row in rows:
        model = row["detector_model"]
        if model not in models:
            continue
        key = (row["candidate_key"], model)
        for label in parse_label_set(row["predicted_labels"]):
            tally[key][label] += 1
    j = 3  # replicas per candidate and detector
    out: dict[tuple[str, str], frozenset[str]] = {}
    for key, counts in tally.items():
        out[key] = frozenset(label for label, n in counts.items() if n >= 2)
    # A candidate where the model never predicted anything has an empty set.
    for row in rows:
        model = row["detector_model"]
        if model not in models:
            continue
        out.setdefault((row["candidate_key"], model), frozenset())
    return out


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    FIG_DIR.mkdir(parents=True, exist_ok=True)

    rows = load_rows()
    slm_models = [m for m in MODEL_ORDER]
    majority = majority_sets(rows, set(slm_models) | set(HOSTED_ORDER))

    # Reference label set per candidate (identical across replicas).
    reference: dict[str, frozenset[str]] = {}
    for row in rows:
        reference.setdefault(row["candidate_key"], parse_label_set(row["expected_labels"]))
    candidates = sorted(reference)
    if len(candidates) != 1243:
        raise SystemExit(f"expected 1,243 candidates, found {len(candidates)}")

    cover = {c: sum(1 for m in slm_models if c in majority[(k, m)])
             for k in candidates for c in ()} if False else None  # noqa: F841

    # ---------- 1. k/N consensus per reference class ----------
    class_support = {label: [k for k in candidates if label in reference[k]] for label in LABELS}
    hist = {}
    for label, keys in class_support.items():
        counts = collections.Counter()
        for key in keys:
            k = sum(1 for m in slm_models if label in majority[(key, m)])
            counts[k] += 1
        hist[label] = counts

    # ---------- 2. Exact-set blindness ----------
    blind = [k for k in candidates
             if not any(majority[(k, m)] == reference[k] for m in slm_models)]
    # ---------- 3. Runtime-only cut (54 candidates x 14 SLMs = 756 cells) ----------
    runtime_only = [k for k in candidates if reference[k] == frozenset({"runtime"})]
    cut = collections.Counter()
    for key in runtime_only:
        for model in slm_models:
            pred = majority[(key, model)]
            if "runtime" in pred:
                cut["runtime"] += 1
            elif "functional" in pred:
                cut["functional"] += 1
            elif pred == frozenset({"correct"}):
                cut["correct"] += 1
            else:
                cut["other"] += 1

    # ---------- 4. Any-failure alert cells per model ----------
    alert = {}
    for model in slm_models + HOSTED_ORDER:
        tp = fp = fn = tn = 0
        for key in candidates:
            pred_fail = bool(majority[(key, model)] & ERROR_LABELS)
            ref_fail = bool(reference[key] & ERROR_LABELS)
            if ref_fail and pred_fail:
                tp += 1
            elif ref_fail:
                fn += 1
            elif pred_fail:
                fp += 1
            else:
                tn += 1
        alert[model] = dict(tp=tp, fp=fp, fn=fn, tn=tn)

    # ---------- derivation tables ----------
    with (OUT_DIR / "rq1-consensus-k.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["reference_class", "support", "k0_none", "k_partial", "k_all",
                         "max_k", "roster", "unit"])
        for label in ("runtime", "functional", "syntax"):
            counts = hist[label]
            support = len(class_support[label])
            k0 = counts.get(0, 0)
            kall = counts.get(14, 0)
            max_k = max(counts)
            writer.writerow([label, support, k0, support - k0 - kall, kall, max_k,
                             "14 general-purpose SLMs", "candidate"])

    with (OUT_DIR / "rq1-alert-cells.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["model", "block", "tp", "fp", "fn", "tn",
                         "precision", "recall", "fpr", "alerts_per_100"])
        for model in slm_models + HOSTED_ORDER:
            a = alert[model]
            prec = a["tp"] / (a["tp"] + a["fp"])
            rec = a["tp"] / (a["tp"] + a["fn"])
            fpr = a["fp"] / (a["fp"] + a["tn"])
            per100 = 100.0 * (a["tp"] + a["fp"]) / 1243
            block = "hosted" if model in HOSTED_ORDER else "slm"
            writer.writerow([model, block, a["tp"], a["fp"], a["fn"], a["tn"],
                             f"{prec:.4f}", f"{rec:.4f}", f"{fpr:.4f}", f"{per100:.2f}"])

    with (OUT_DIR / "rq1-runtime-only-cut.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["predicted_category", "n", "of", "definition"])
        writer.writerow(["runtime", cut["runtime"], 756, "majority set contains runtime"])
        writer.writerow(["functional", cut["functional"], 756,
                         "functional without runtime"])
        writer.writerow(["correct", cut["correct"], 756, "exactly {correct}"])
        writer.writerow(["other", cut["other"], 756, "syntax, empty, or any other set"])

    # ---------- assertion block: fail loudly instead of drifting ----------
    checks = {
        "runtime k0": (hist["runtime"].get(0, 0), 32),
        "runtime all": (hist["runtime"].get(14, 0), 0),
        "functional k0": (hist["functional"].get(0, 0), 4),
        "functional all": (hist["functional"].get(14, 0), 43),
        "syntax k0": (hist["syntax"].get(0, 0), 1),
        "syntax all": (hist["syntax"].get(14, 0), 0),
        "exact-set blind": (len(blind), 56),
        "cut runtime": (cut["runtime"], 147),
        "cut functional": (cut["functional"], 435),
        "cut correct": (cut["correct"], 152),
        "cut other": (cut["other"], 22),
        "cut total": (sum(cut.values()), 756),
        "pooled tp": (sum(alert[m]["tp"] for m in slm_models), 3455),
        "pooled fp": (sum(alert[m]["fp"] for m in slm_models), 5031),
        "pooled fn": (sum(alert[m]["fn"] for m in slm_models), 1347),
    }
    for name, (got, want) in checks.items():
        if got != want:
            raise SystemExit(f"recomputation drift for {name}: got {got}, expected {want}")

    # ---------- figure 1: consensus ----------
    plt.rcParams.update({
        "font.family": "serif",
        "font.serif": ["DejaVu Serif"],
        "font.size": 8,
        "pdf.fonttype": 42,
        "ps.fonttype": 42,
        "axes.linewidth": 0.6,
        "hatch.linewidth": 0.5,
    })
    fig, ax = plt.subplots(figsize=(3.4, 1.5))
    order = ["runtime", "functional", "syntax"]
    shades = {"none": "0.15", "partial": "0.62", "all": "white"}
    hatches = {"none": "", "partial": "", "all": "///"}
    labels_y = []
    for row_i, label in enumerate(order):
        counts = hist[label]
        support = len(class_support[label])
        k0 = counts.get(0, 0)
        kall = counts.get(14, 0)
        partial = support - k0 - kall
        left = 0.0
        for part, value in (("none", k0), ("partial", partial), ("all", kall)):
            if value == 0:
                continue
            share = 100.0 * value / support
            ax.barh(row_i, share, left=left, height=0.6, color=shades[part],
                    edgecolor="black", linewidth=0.6, hatch=hatches[part])
            if share >= 6:
                ax.text(left + share / 2, row_i, str(value), ha="center", va="center",
                        fontsize=7, color="white" if part == "none" else "black",
                        bbox=(dict(facecolor="white", edgecolor="none", pad=0.7)
                               if part == "all" else None))
            left += share
        labels_y.append(f"{label.capitalize()} ({support})")
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels(labels_y, fontsize=7.5)
    ax.set_xlim(0, 100)
    ax.set_xlabel("Share of the class (%)", fontsize=7.5)
    ax.set_xticks([0, 25, 50, 75, 100])
    ax.invert_yaxis()
    ax.tick_params(axis="x", labelsize=7, length=2)
    ax.tick_params(axis="y", length=0)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    handles = [Patch(facecolor=shades["none"], edgecolor="black", label="none (k = 0)"),
               Patch(facecolor=shades["partial"], edgecolor="black", label="some (1 to 13)"),
               Patch(facecolor="white", edgecolor="black", hatch="///", label="all (k = 14)")]
    ax.legend(handles=handles, fontsize=6.5, frameon=False, ncol=3,
              loc="lower center", bbox_to_anchor=(0.5, 1.0), handlelength=1.4,
              columnspacing=1.0, handletextpad=0.4)
    fig.tight_layout(pad=0.2)
    fig.savefig(FIG_DIR / "rq1-consensus.pdf", bbox_inches="tight",
                pad_inches=0.08)
    plt.close(fig)

    # ---------- figure 2: alert trade-off ----------
    fig, ax = plt.subplots(figsize=(3.45, 2.1))
    slm_x = [alert[m]["fp"] / (alert[m]["fp"] + alert[m]["tn"]) * 100 for m in slm_models]
    slm_y = [alert[m]["tp"] / (alert[m]["tp"] + alert[m]["fn"]) * 100 for m in slm_models]
    ax.scatter(slm_x, slm_y, s=22, facecolor="0.25", edgecolor="black", linewidth=0.6,
               zorder=3, label="14 general-purpose SLMs")
    h_x = [alert[m]["fp"] / (alert[m]["fp"] + alert[m]["tn"]) * 100 for m in HOSTED_ORDER]
    h_y = [alert[m]["tp"] / (alert[m]["tp"] + alert[m]["fn"]) * 100 for m in HOSTED_ORDER]
    ax.scatter(h_x, h_y, s=28, marker="s", facecolor="white", edgecolor="black",
               linewidth=0.9, zorder=4, label="2 hosted comparators")

    annotate = {
        "google/gemma-4-E4B-it": ("Gemma 4 E4B IT", 8, 5, "left"),
        "gemma3:4b": ("Gemma 3 4B", -6, -14, "right"),
        "muse-glimmer:30b": ("Muse Glimmer 30B", 4, -32, "left"),
    }
    coords = {}
    for model, x, y in zip(slm_models + HOSTED_ORDER, slm_x + h_x, slm_y + h_y):
        coords[model] = (x, y)
    for model, (text, dx, dy, align) in annotate.items():
        x, y = coords[model]
        ax.annotate(text, (x, y), textcoords="offset points", xytext=(dx, dy),
                    fontsize=6, ha=align, arrowprops=dict(arrowstyle="-", linewidth=0.4,
                                                          color="0.35",
                                                          shrinkA=0, shrinkB=2))
    ax.set_xlabel("False alarms among 900 correct candidates (%)", fontsize=7.5)
    ax.set_ylabel("Recall on 343 failing (%)", fontsize=7.2)
    ax.set_xlim(-2, 85)
    ax.set_ylim(36, 101)
    ax.tick_params(labelsize=7, length=2)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.grid(axis="both", color="0.88", linewidth=0.4, zorder=0)
    ax.legend(fontsize=6.4, frameon=False, loc="upper left", handletextpad=0.4,
              borderpad=0.2, labelspacing=0.35)
    fig.tight_layout(pad=0.2)
    fig.savefig(FIG_DIR / "rq1-alert-tradeoff.pdf", bbox_inches="tight",
                pad_inches=0.08)
    plt.close(fig)

    print("consensus:", {k: dict(sorted(v.items())) for k, v in hist.items()})
    print(f"exact-set blind: {len(blind)}/{len(candidates)}")
    print(f"runtime-only cut: {dict(cut)}")
    print(f"pooled SLM alert cells: tp={sum(alert[m]['tp'] for m in slm_models)} "
          f"fp={sum(alert[m]['fp'] for m in slm_models)} "
          f"fn={sum(alert[m]['fn'] for m in slm_models)} "
          f"tn={sum(alert[m]['tn'] for m in slm_models)}")
    print(f"wrote {FIG_DIR / 'rq1-consensus.pdf'}")
    print(f"wrote {FIG_DIR / 'rq1-alert-tradeoff.pdf'}")


if __name__ == "__main__":
    main()
