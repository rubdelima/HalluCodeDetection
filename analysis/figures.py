"""One-column figures for the derived analysis outputs.

Reads the CSV files written by the analysis modules (``--input`` is the parent
directory, e.g. ``runs/analysis``) and writes PDF and PNG copies to
``--output``.  Missing inputs are skipped with a warning: figures never invent
data.  Widths stay at or below the 3.4 in single-column width.
"""

from __future__ import annotations

import argparse
import csv
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402  (backend must be selected first)

WIDTH = 3.4


def parse_args(argv: list[str] | None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="One-column figures for the frozen-corpus analyses")
    parser.add_argument("--input", required=True, help="analysis root holding rq1/, rq2/, static/, feedback/, revision/")
    parser.add_argument("--output", required=True)
    return parser.parse_args(argv)


def read_rows(path: Path) -> list[dict]:
    if not path.is_file():
        return []
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def number(value: str | None) -> float | None:
    return None if value in (None, "") else float(value)


def short(name: str) -> str:
    for prefix in ("trained/gemma-4-e4b-", "google/", "trained/"):
        name = name.replace(prefix, "")
    return name


def save(figure, output: Path, name: str) -> Path:
    figure.tight_layout(pad=0.3)
    path = output / f"{name}.pdf"
    figure.savefig(path)
    figure.savefig(output / f"{name}.png", dpi=300)
    plt.close(figure)
    return path


def _style() -> None:
    plt.rcParams.update({"font.size": 7, "axes.titlesize": 7, "axes.labelsize": 7, "xtick.labelsize": 6,
                         "ytick.labelsize": 6, "axes.spines.top": False, "axes.spines.right": False})


def rq1_figure(rows: list[dict], output: Path) -> Path | None:
    rows = [row for row in rows if number(row.get("exact_accuracy")) is not None]
    if not rows:
        return None
    rows.sort(key=lambda row: float(row["exact_accuracy"]))
    names = [short(row["detector"]) for row in rows]
    values = [float(row["exact_accuracy"]) for row in rows]
    low = [value - float(row.get("exact_accuracy_ci_low") or value) for value, row in zip(values, rows)]
    high = [float(row.get("exact_accuracy_ci_high") or value) - value for value, row in zip(values, rows)]
    figure, axis = plt.subplots(figsize=(WIDTH, 0.12 * len(rows) + 0.7))
    axis.barh(names, values, color="#4c72b0", height=0.7)
    axis.errorbar(values, names, xerr=[low, high], fmt="none", ecolor="#333333", elinewidth=0.6, capsize=1.2)
    axis.axvline(900 / 1243, color="#c44e52", linestyle="--", linewidth=0.7, label="always-Correct")
    axis.set_xlabel("Exact-set accuracy (95% CI)")
    axis.set_xlim(0, 1)
    axis.legend(loc="upper left", frameon=False, fontsize=6)
    return save(figure, output, "fig_rq1_detectors")


def rq2_figure(rows: list[dict], output: Path) -> Path | None:
    rows = [row for row in rows if number(row.get("exact_delta")) is not None]
    if not rows:
        return None
    names = [row["condition"] for row in rows]
    deltas = [float(row["exact_delta"]) for row in rows]
    low = [delta - float(row.get("exact_delta_ci_low") or delta) for delta, row in zip(deltas, rows)]
    high = [float(row.get("exact_delta_ci_high") or delta) - delta for delta, row in zip(deltas, rows)]
    figure, axis = plt.subplots(figsize=(WIDTH, 0.25 * len(rows) + 0.6))
    axis.barh(names, deltas, color="#55a868", height=0.6)
    axis.errorbar(deltas, names, xerr=[low, high], fmt="none", ecolor="#333333", elinewidth=0.6, capsize=1.5)
    axis.axvline(0.0, color="#333333", linewidth=0.6)
    axis.set_xlabel("Exact-set accuracy delta vs Gemma 4 E4B")
    return save(figure, output, "fig_rq2_paired")


def static_figure(rows: list[dict], output: Path) -> Path | None:
    rows = [row for row in rows if row.get("scope") in ("T", "G") and number(row.get("recall")) is not None]
    if not rows:
        return None
    tools = sorted({row["tool"] for row in rows})
    figure, axis = plt.subplots(figsize=(WIDTH, 2.1))
    width = 0.38
    for offset, scope, color in ((-width / 2, "T", "#4c72b0"), (width / 2, "G", "#dd8452")):
        values = [next((float(row["recall"]) for row in rows if row["tool"] == tool and row["scope"] == scope), 0.0) for tool in tools]
        axis.bar([index + offset for index in range(len(tools))], values, width=width, label=f"scope {scope}", color=color)
    axis.set_xticks(range(len(tools)))
    axis.set_xticklabels(tools, rotation=35, ha="right")
    axis.set_ylabel("Target recall")
    axis.set_ylim(0, 1.05)
    axis.legend(frameon=False, fontsize=6)
    return save(figure, output, "fig_static_recall")


def feedback_figure(rows: list[dict], output: Path) -> Path | None:
    rows = [row for row in rows if number(row.get("delta")) is not None]
    if not rows:
        return None
    rows.sort(key=lambda row: float(row["delta"]))
    names = [short(row["detector"]) for row in rows]
    deltas = [float(row["delta"]) for row in rows]
    low = [delta - float(row.get("delta_ci_low") or delta) for delta, row in zip(deltas, rows)]
    high = [float(row.get("delta_ci_high") or delta) - delta for delta, row in zip(deltas, rows)]
    figure, axis = plt.subplots(figsize=(WIDTH, 0.12 * len(rows) + 0.7))
    axis.barh(names, deltas, color="#8172b2", height=0.7)
    axis.errorbar(deltas, names, xerr=[low, high], fmt="none", ecolor="#333333", elinewidth=0.6, capsize=1.2)
    axis.axvline(0.0, color="#333333", linewidth=0.6)
    axis.set_xlabel("Exact-set accuracy delta (after - before)")
    return save(figure, output, "fig_feedback_delta")


def revision_figure(rows: list[dict], output: Path) -> Path | None:
    rows = [row for row in rows if number(row.get("net_delta")) is not None]
    if not rows:
        return None
    names = [row["protocol"] for row in rows]
    deltas = [float(row["net_delta"]) for row in rows]
    low = [delta - float(row.get("net_delta_ci_low") or delta) for delta, row in zip(deltas, rows)]
    high = [float(row.get("net_delta_ci_high") or delta) - delta for delta, row in zip(deltas, rows)]
    figure, axis = plt.subplots(figsize=(WIDTH, 1.9))
    axis.bar(names, deltas, color="#c44e52", width=0.6)
    axis.errorbar(names, deltas, yerr=[low, high], fmt="none", ecolor="#333333", elinewidth=0.6, capsize=2)
    axis.axhline(0.0, color="#333333", linewidth=0.6)
    axis.set_ylabel("Net accuracy delta (final - initial)")
    return save(figure, output, "fig_revision_net")


def run(args: argparse.Namespace) -> None:
    root = Path(args.input)
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    _style()
    jobs = (
        ("rq1", "rq1_metrics.csv", rq1_figure),
        ("rq2", "rq2_paired.csv", rq2_figure),
        ("static", "static_recall.csv", static_figure),
        ("feedback", "feedback_detectors.csv", feedback_figure),
        ("revision", "revision_protocols.csv", revision_figure),
    )
    written = 0
    for folder, name, plot in jobs:
        rows = read_rows(root / folder / name)
        if not rows:
            print(f"skipping missing input: {root / folder / name}", file=sys.stderr)
            continue
        if plot(rows, output):
            written += 1
    if written == 0:
        raise ValueError(f"no analysis CSV found under {root}; run the analysis modules first")
    print(f"wrote {written} figure(s) to {output}")


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    try:
        run(args)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
