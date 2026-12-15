"""Report workflow figure: data -> preprocessing -> training -> classification -> post-classification -> change,
with the accuracy assessment branch. Writes figures/fig_workflow.png.

Usage: uv run --with matplotlib python scripts/workflow_figure.py
"""
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parents[1]
INK, SOFT = "#18231C", "#3F4C44"
FILL = {"data": "#DCE9F5", "proc": "#E7ECE2", "acc": "#F6E6C2", "out": "#F3D3CC"}
EDGE = {"data": "#2C6FA8", "proc": "#2D7A4B", "acc": "#B8860B", "out": "#B8341F"}

fig, ax = plt.subplots(figsize=(14, 8.2))
ax.set_xlim(0, 14); ax.set_ylim(0, 8.2); ax.axis("off")
W, H = 3.9, 2.05


def box(x, y, kind, title, lines):
    ax.add_patch(FancyBboxPatch((x, y), W, H, boxstyle="round,pad=0.02,rounding_size=0.12",
                                facecolor=FILL[kind], edgecolor=EDGE[kind], linewidth=2))
    ax.text(x + 0.18, y + H - 0.22, title, fontsize=13.5, fontweight="bold", color=INK, va="top")
    ax.text(x + 0.18, y + H - 0.62, "\n".join(lines), fontsize=10.8, color=SOFT, va="top", linespacing=1.35)
    return x, y


def arrow(x0, y0, x1, y1):
    ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=22, linewidth=2, color=INK))


# row 1 (top): data -> preprocessing -> training
r1, r2, r3 = 5.75, 3.15, 0.35
xs = [0.3, 5.05, 9.8]
box(xs[0], r1, "data", "1. Landsat imagery", ["Collection 2 Level-2 surface reflectance",
    "2005: Landsat 5 TM (+7 ETM+)", "2015: Landsat 8 OLI (+7 ETM+)", "2025: Landsat 8/9 OLI (Table 1)"])
box(xs[1], r1, "proc", "2. Preprocessing", ["QA_PIXEL cloud, shadow and snow mask",
    "Median composites: spring, summer, autumn", "6 bands + NDVI + NDBI per season",
    "+ season max and 10th-pct NDVI: 26 bands"])
box(xs[2], r1, "data", "3. Training data", ["5 classes: urban, agriculture,", "forest, water, bare",
    "1,219 points (387 / 271 / 561)", "170 doubtful points checked on air photos"])
# row 2: classification -> post-classification -> change
box(xs[2], r2, "proc", "4. Classification", ["Random Forest, 500 trees (scikit-learn)",
    "Maximum likelihood and SVM", "(ArcGIS Pro), same inputs and points"])
box(xs[1], r2, "proc", "5. Post-classification", ["Urban rule (Liu & Zhou 2004, Rule IV):", "urban, other, urban keeps urban", "in the middle map"])
box(xs[0], r2, "out", "6. Change analysis", ["Farmland-to-urban area and rate,", "2005–15 and 2015–25",
    "Inside vs outside the Greenbelt", "(Ontario GeoHub boundary)"])
# row 3: accuracy branch
box(xs[2], r3, "acc", "7. Validation data", ["250 points per year, stratified random", "(50 per mapped class)",
    "Labelled blind on air photos", "and Google Earth"])
box(xs[1], r3, "acc", "8. Accuracy assessment", ["Error matrices, OA, kappa, UA/PA",
    "McNemar’s test (RF vs ML vs SVM)", "Error-adjusted areas ± 95% CI", "(Olofsson et al. 2014)"])

arrow(xs[0] + W, r1 + H / 2, xs[1], r1 + H / 2)
arrow(xs[1] + W, r1 + H / 2, xs[2], r1 + H / 2)
arrow(xs[2] + W / 2, r1, xs[2] + W / 2, r2 + H)
arrow(xs[2], r2 + H / 2, xs[1] + W, r2 + H / 2)
arrow(xs[1], r2 + H / 2, xs[0] + W, r2 + H / 2)
arrow(xs[2] + W / 2, r2, xs[2] + W / 2, r3 + H)                 # maps sampled at the validation points
ax.text(xs[2] + W / 2 + 0.12, (r3 + H + r2) / 2, "maps sampled at points", fontsize=10.5, color=SOFT, va="center")
arrow(xs[2], r3 + H / 2, xs[1] + W, r3 + H / 2)
arrow(xs[1] + W / 2, r2, xs[1] + W / 2, r3 + H)                 # cleaned maps are scored on the same points
ax.text(xs[1] + W / 2 + 0.12, (r3 + H + r2) / 2, "cleaned maps re-scored", fontsize=10.5, color=SOFT, va="center")
fig.subplots_adjust(left=0.005, right=0.995, top=0.995, bottom=0.005)
fig.savefig(ROOT / "figures/fig_workflow.png", dpi=200, facecolor="white")
print("wrote figures/fig_workflow.png")
