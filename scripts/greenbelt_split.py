"""Split farmland->urban conversion inside vs outside the Ontario Greenbelt (LIO outer boundary).

Usage: uv run --with rasterio --with numpy python scripts/greenbelt_split.py [clean|final|gee]
  clean (default) = data/rf_clean (final maps + temporal urban rule, scripts/clean_maps.py)
  final           = data/rf_final/milton_rf_final_<yr>.tif (26 seasonal inputs, reviewed training points)
  gee             = data/rf/milton_rf_<yr>.tif (original GEE summer-only maps, Nov 17 progress check)
Pixel changes between map pairs; clean maps already carry the temporal urban rule.
"""
import json, sys, numpy as np, rasterio
from rasterio.features import rasterize

gb = json.load(open("data/greenbelt/greenbelt_outer_milton_32617.geojson"))
SRC = sys.argv[1] if len(sys.argv) > 1 else "clean"
PATH = {"clean": "data/rf_clean/milton_rf_clean_{y}.tif", "final": "data/rf_final/milton_rf_final_{y}.tif", "gee": "data/rf/milton_rf_{y}.tif"}[SRC]
print(f"maps: {SRC} ({PATH})")
maps = {y: rasterio.open(PATH.format(y=y)) for y in (2005, 2015, 2025)}
ref = maps[2005]
inside = rasterize([f["geometry"] for f in gb["features"]], out_shape=ref.shape,
                   transform=ref.transform, fill=0, default_value=1).astype(bool)
a = {y: m.read(1) for y, m in maps.items()}
valid = a[2005] > 0
px = 0.0009
assert ref.crs.to_epsg() == 32617
print(f"Milton {valid.sum()*px:.1f} km2; in Greenbelt {(valid&inside).sum()*px:.1f} km2 ({(valid&inside).sum()/valid.sum():.0%})")
for y in a:
    ag = a[y] == 2
    print(f"{y} farmland: total {ag.sum()*px:.1f}, in GB {(ag&inside).sum()*px:.1f}, outside {(ag&~inside).sum()*px:.1f}")
for y0, y1 in ((2005, 2015), (2015, 2025), (2005, 2025)):
    conv = (a[y0] == 2) & (a[y1] == 1)
    i, o = (conv & inside).sum()*px, (conv & ~inside).sum()*px
    ago = ((a[y0] == 2) & ~inside).sum()*px
    agi = ((a[y0] == 2) & inside).sum()*px
    print(f"{y0}-{y1}: ag->urban {i+o:.2f} km2; inside GB {i:.2f} ({i/(i+o):.0%}); outside {o:.2f} ({o/(i+o):.0%}); "
          f"share of farmland lost: outside {o/ago:.1%}, inside {i/agi:.1%}")
