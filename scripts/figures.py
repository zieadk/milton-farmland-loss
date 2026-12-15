"""Change maps from the land cover maps. Writes PNGs to figures/.

Usage:  uv run --with geopandas --with rasterio --with matplotlib python scripts/figures.py [clean|final|gee]
  clean (default): data/rf_clean maps -> figures/;  final: data/rf_final -> figures/final_raw/;  gee: original GEE maps -> figures/gee/
Transitions are pixel changes between map pairs; with clean, the maps already carry the temporal urban rule (scripts/clean_maps.py).
"""
from pathlib import Path
import numpy as np, rasterio, geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parents[1]
import sys
SRC = sys.argv[1] if len(sys.argv) > 1 else "clean"
PATH = {"clean": "data/rf_clean/milton_rf_clean_{y}.tif", "final": "data/rf_final/milton_rf_final_{y}.tif", "gee": "data/rf/milton_rf_{y}.tif"}[SRC]
OUT = ROOT / {"clean": "figures", "final": "figures/final_raw", "gee": "figures/gee"}[SRC]
OUT.mkdir(parents=True, exist_ok=True)
YEARS = [2005, 2015, 2025]
PX_KM2 = 0.0009
NAMES = ["Urban", "Agriculture", "Forest", "Water", "Bare"]
COLS = ["#d7301f", "#f2d16b", "#2b8c3e", "#2c7fb8", "#a6761d"]
plt.rcParams.update({"font.size": 14, "axes.titlesize": 22, "figure.facecolor": "white", "savefig.facecolor": "white"})

maps, prof = {}, None
for y in YEARS:
    with rasterio.open(ROOT / PATH.format(y=y)) as src:
        maps[y] = src.read(1)
        assert prof is None or (src.transform, src.shape) == (prof.transform, prof.shape), "rasters not aligned"
        prof = src
    assert set(np.unique(maps[y])) <= {0, 1, 2, 3, 4, 5}, f"unexpected classes in {y}"
inside = maps[2005] > 0
# GEE edge nodata differs by a few pixels between years (26 px max on Nov 16); flag anything bigger
assert all(((maps[y] > 0) != inside).sum() < 100 for y in YEARS), "Milton mask differs between years"
b = prof.bounds
extent = (b.left, b.right, b.bottom, b.top)
boundary = gpd.read_file(ROOT / "data/boundary/milton_boundary_2021_utm17n.shp").to_crs(prof.crs)


def base_ax(ax):
    boundary.boundary.plot(ax=ax, color="black", linewidth=1.2)
    ax.set_xlim(b.left, b.right); ax.set_ylim(b.bottom, b.top)
    ax.set_xticks([]); ax.set_yticks([]); ax.set_xlabel(""); ax.set_ylabel(""); ax.set_aspect("equal")
    for s in ax.spines.values():
        s.set_visible(False)


def north_and_scale(ax, km=5):
    ax.annotate("N", xy=(0.93, 0.95), xytext=(0.93, 0.80), xycoords="axes fraction", ha="center", va="center",
                fontsize=18, fontweight="bold", arrowprops=dict(facecolor="black", width=5, headwidth=15))
    x0, y0 = b.left + 0.05 * (b.right - b.left), b.bottom + 0.05 * (b.top - b.bottom)
    ax.plot([x0, x0 + km * 1000], [y0, y0], color="black", linewidth=5, solid_capstyle="butt")
    ax.text(x0 + km * 500, y0 + 0.02 * (b.top - b.bottom), f"{km} km", ha="center", va="bottom", fontsize=14)


def show(ax, arr, colours):
    """Plot integer codes 1..n with the given colours; 0 is transparent."""
    ax.imshow(np.ma.masked_equal(arr, 0), cmap=ListedColormap(colours), vmin=0.5, vmax=len(colours) + 0.5,
              extent=extent, interpolation="nearest")


# 1. Three RF maps
fig, axes = plt.subplots(1, 3, figsize=(16, 6.2))
for ax, y in zip(axes, YEARS):
    show(ax, maps[y], COLS); base_ax(ax)
    ax.set_title(str(y), fontsize=26, fontweight="bold")
north_and_scale(axes[0])
fig.legend([Patch(color=c) for c in COLS], NAMES, loc="lower center", ncol=5, fontsize=16, frameon=False,
           bbox_to_anchor=(0.5, 0.07))
fig.suptitle("Urban land spread across Milton between 2005 and 2025", fontsize=24, fontweight="bold")
fig.text(0.5, 0.03, "Random Forest land cover, Landsat 5 TM (2005), Landsat 8 OLI (2015), Landsat 8/9 OLI (2025),\n"
         + ("spring, summer and autumn composites + season max/10th-percentile NDVI (26 inputs)" if SRC in ("final", "clean")
            else "summer median composites, 6 bands + NDVI + NDBI"), ha="center", fontsize=13)
fig.subplots_adjust(left=0.01, right=0.99, top=0.84, bottom=0.17, wspace=0.03)
fig.savefig(OUT / "fig_rf_maps_3yr.png", dpi=200); plt.close(fig)

# Transitions (raw pixel changes)
a2u_1 = (maps[2005] == 2) & (maps[2015] == 1)
a2u_2 = (maps[2015] == 2) & (maps[2025] == 1)
assert not (a2u_1 & a2u_2).any()  # second needs agriculture in 2015, first needs urban in 2015
urban_km2 = {y: (maps[y] == 1).sum() * PX_KM2 for y in YEARS}
rate = [a2u_1.sum() * PX_KM2 / 10, a2u_2.sum() * PX_KM2 / 10]

# 2. Farmland-to-urban map
DEC1, DEC2 = "#fc8d59", "#d7301f"
codes = np.where(inside, 1, 0)                     # 1 other land
codes[maps[2005] == 1] = 2                         # 2 urban in 2005
codes[a2u_1] = 3; codes[a2u_2] = 4
fig, ax = plt.subplots(figsize=(13, 7.6))
show(ax, codes, ["#ececec", "#636363", DEC1, DEC2])
# Greenbelt outer boundary (Ontario LIO open data, MapServer LIO_Open06/17), clipped to Milton
GB = "#1b7837"
greenbelt = gpd.read_file(ROOT / "data/greenbelt/greenbelt_outer_milton_32617.geojson").to_crs(prof.crs).clip(boundary)
greenbelt.plot(ax=ax, facecolor="none", edgecolor=GB, hatch="//", linewidth=2.5)
base_ax(ax); north_and_scale(ax)
ax.legend([Patch(color=c) for c in [DEC1, DEC2, "#636363", "#ececec"]]
          + [Patch(facecolor="none", edgecolor=GB, hatch="//", linewidth=2.5)],
          [f"Farmland to urban\n2005–15 ({a2u_1.sum() * PX_KM2:.1f} km²)",
           f"Farmland to urban\n2015–25 ({a2u_2.sum() * PX_KM2:.1f} km²)", "Urban in 2005", "Other land",
           "Greenbelt (2005 Plan)"],
          loc="upper left", bbox_to_anchor=(1.0, 0.80), fontsize=16, frameon=False, labelspacing=1.0)
fig.suptitle("Farmland became urban mostly outside the Greenbelt", fontweight="bold", fontsize=24, y=0.97)
RULE = ("cleaned maps: Liu & Zhou (2004) Rule IV (urban, other, urban keeps urban in 2015)"
        if SRC == "clean" else "no temporal rule applied (raw pixel changes)")
fig.text(0.5, 0.03, "Transitions between Random Forest maps (agriculture in the earlier year, urban in the later year);\n"
         f"{RULE}. Greenbelt: Ontario GeoHub outer boundary (LIO).", ha="center", fontsize=12)
fig.subplots_adjust(left=0.01, right=0.70, top=0.90, bottom=0.08)
fig.savefig(OUT / "fig_farmland_to_urban_map.png", dpi=200); plt.close(fig)




print("pixels agri->urban 2005-15:", a2u_1.sum(), " 2015-25:", a2u_2.sum())
print("rate km2/yr:", [round(r, 4) for r in rate], " ratio:", round(rate[1] / rate[0], 3))
print("urban km2:", {y: round(v, 4) for y, v in urban_km2.items()})
print("Milton area km2:", round(inside.sum() * PX_KM2, 2))
