import csv
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
matplotlib.rcParams["pdf.fonttype"] = 42
matplotlib.rcParams["ps.fonttype"] = 42

root = Path("/home/rublima/Voxar/HalluCodeDetection")
src = root / "analysis/rq2_evidence_investigation/tables/RQ2-conditions-validated.csv"
out = root / "sqj/figures/rq2-precision-recall.pdf"
rows = [r for r in csv.DictReader(src.open()) if r["condition"] != "always-correct rule (analytical reference)"]
style = {
    "base-e4b": ("Base E4B", "s", "black"),
    "ft-best": ("Best exact", "o", "0.25"),
    "ft-weighted-mf1": ("Weighted Macro-F1", "^", "0.45"),
    "ft-balanced-mf1": ("Balanced Macro-F1", "D", "0.60"),
    "ft-balanced-acc": ("Balanced accuracy", "x", "0.15"),
}
fig, ax = plt.subplots(figsize=(3.45, 2.75))
for r in rows:
    label, marker, color = style[r["condition"]]
    p = float(r["alert_precision"]); rec = float(r["alert_recall"])
    ax.scatter(rec * 100, p * 100, marker=marker, s=34, color=color,
               facecolors="none" if marker in ("o", "s", "D") else color, linewidths=1.2)
    dx, dy = 1.2, 1.2
    if r["condition"] == "ft-balanced-acc": dx, dy = -8.5, 3.0
    if r["condition"] == "ft-balanced-mf1": dx, dy = 1.2, -4.2
    if r["condition"] == "base-e4b": dx, dy = 1.2, -3.2
    ax.annotate(label, (rec * 100, p * 100), xytext=(rec * 100 + dx, p * 100 + dy),
                fontsize=6.4, color="black")
ax.set_xlabel("Failure-alert recall (%)", fontsize=7.5)
ax.set_ylabel("Failure-alert precision (%)", fontsize=7.5)
ax.set_xlim(60, 100); ax.set_ylim(25, 78)
ax.tick_params(labelsize=7)
ax.grid(True, color="0.88", linewidth=0.5)
for spine in ax.spines.values(): spine.set_linewidth(0.6)
fig.tight_layout(pad=0.3)
fig.savefig(out, format="pdf")
print("wrote", out)
