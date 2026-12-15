"""Study-area map: Milton on a Landsat 8/9 OLI true-colour summer 2025 composite (bands 4-3-2), with the Greenbelt,
a latitude/longitude grid, north arrow, scale bar and legend. Writes figures/fig_study_area.png.

Usage: uv run --with geopandas --with rasterio --with matplotlib python scripts/study_area_map.py
"""
from pathlib import Path
import numpy as np, rasterio, geopandas as gpd
from rasterio.warp import calculate_default_transform, reproject, Resampling
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D

ROOT = Path(__file__).resolve().parents[1]
DST = "EPSG:4326"
with rasterio.open(ROOT / "data/composites/milton_composite_2025.tif") as src:
    rgb = src.read([3, 2, 1])  # red, green, blue
    T, w, h = calculate_default_transform(src.crs, DST, src.width, src.height, *src.bounds)
    out = np.full((3, h, w), np.nan, np.float32)
    for i in range(3):
        reproject(rgb[i], out[i], src_transform=src.transform, src_crs=src.crs, dst_transform=T, dst_crs=DST,
                  resampling=Resampling.bilinear, src_nodata=np.nan, dst_nodata=np.nan)
lo, hi = np.nanpercentile(out, 2), np.nanpercentile(out, 98)
img = np.clip((out - lo) / (hi - lo), 0, 1) ** 0.8
alpha = (~np.isnan(out).any(0)).astype(float)
img = np.dstack([np.nan_to_num(np.moveaxis(img, 0, -1)), alpha])
ext = (T.c, T.c + T.a * w, T.f + T.e * h, T.f)

boundary = gpd.read_file(ROOT / "data/boundary/milton_boundary_2021_utm17n.shp").to_crs(DST)
gb = gpd.read_file(ROOT / "data/greenbelt/greenbelt_outer_milton_32617.geojson").to_crs(DST).clip(boundary)

plt.rcParams.update({"font.size": 14, "figure.facecolor": "white", "savefig.facecolor": "white"})
fig, ax = plt.subplots(figsize=(12, 8.4))
ax.imshow(img, extent=ext, interpolation="bilinear")
GB = "#5ee08a"
gb.plot(ax=ax, facecolor="none", edgecolor=GB, hatch="//", linewidth=2)
boundary.boundary.plot(ax=ax, color="#ffde59", linewidth=2.5)
x0, x1, y0, y1 = ext
pad = 0.01
ax.set_xlim(x0 - pad, x1 + pad); ax.set_ylim(y0 - pad, y1 + pad)
ax.set_aspect(1 / np.cos(np.radians(43.5)))
ax.grid(color="white", alpha=0.35, linewidth=0.8, linestyle="--")
ax.xaxis.set_major_formatter(lambda v, _: f"{abs(v):.2f}°W")
ax.yaxis.set_major_formatter(lambda v, _: f"{v:.2f}°N")
ax.tick_params(labelsize=13); ax.set_xlabel("Longitude"); ax.set_ylabel("Latitude")
# north arrow and 5 km scale bar (1 km of longitude at 43.5°N = 1 / (111.32 cos 43.5°) degrees)
ax.annotate("N", xy=(0.94, 0.95), xytext=(0.94, 0.80), xycoords="axes fraction", ha="center", va="center", color="black",
            fontsize=20, fontweight="bold", arrowprops=dict(facecolor="black", edgecolor="black", width=6, headwidth=18))
km = 1 / (111.32 * np.cos(np.radians(43.5)))
sx, sy = x0 + 0.01, y0 + 0.008
ax.plot([sx, sx + 5 * km], [sy, sy], color="black", linewidth=6, solid_capstyle="butt")
ax.text(sx + 2.5 * km, sy + 0.006, "5 km", color="black", ha="center", va="bottom", fontsize=15, fontweight="bold")
ax.legend([Line2D([], [], color="#ffde59", linewidth=3), Patch(facecolor="none", edgecolor=GB, hatch="//", linewidth=2)],
          ["Town of Milton (2021 census subdivision)", "Ontario Greenbelt (2005 Plan)"], loc="upper left",
          fontsize=14, framealpha=0.9)
fig.subplots_adjust(left=0.09, right=0.98, top=0.98, bottom=0.07)
fig.savefig(ROOT / "figures/fig_study_area.png", dpi=200)
print("wrote figures/fig_study_area.png; extent", [round(v, 3) for v in ext])
