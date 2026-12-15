"""Mapped vs error-adjusted urban area with 95% confidence intervals, from results/table4_areas.md.

Usage: uv run --with matplotlib python scripts/area_ci_figure.py
"""
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
rows = re.findall(r"^\| (\d{4}) \| urban \| [\d.]+ \| ([\d.]+) \| ([\d.]+) ± ([\d.]+) \|",
                  (ROOT / "results/table4_areas.md").read_text(encoding="utf-8"), re.M)
assert len(rows) == 3, "table4_areas.md layout changed"
years = [r[0] for r in rows]
mapped, est, ci = ([float(r[i]) for r in rows] for i in (1, 2, 3))

plt.rcParams.update({"font.size": 13})
fig, ax = plt.subplots(figsize=(9, 5))
x = range(3)
ax.errorbar([i + 0.08 for i in x], est, yerr=ci, fmt="o", ms=9, capsize=6, lw=2, color="#1b4965",
            label="Error-adjusted estimate, 95% CI")
ax.plot([i - 0.08 for i in x], mapped, "s", ms=9, color="#d7301f", label="Pixel count from the map")
for i in x:
    ax.annotate(f"{est[i]:.1f} ± {ci[i]:.1f}", (i + 0.08, est[i]), xytext=(12, -4), textcoords="offset points", color="#1b4965")
    ax.annotate(f"{mapped[i]:.1f}", (i - 0.08, mapped[i]), xytext=(-12, -4), textcoords="offset points", ha="right", color="#d7301f")
ax.set_xticks(list(x), years)
ax.set_xlim(-0.5, 2.6)
ax.set_ylim(0, 130)
ax.set_ylabel("Urban area in Milton (km²)")
ax.set_title("Pixel counts understate urban area and hide the uncertainty", loc="left", fontweight="bold", fontsize=14)
ax.legend(frameon=False, loc="upper left")
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(ROOT / "figures/fig_urban_area_ci.png", dpi=200, facecolor="white")
