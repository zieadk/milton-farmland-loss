"""Season NDVI bands (Nov 21): the "greenest pixel" idea.

For each year, every Landsat Collection 2 Level-2 scene over Milton from Apr 1 to Oct 31 with < 70% cloud
(2005: Landsat 5 + 7; 2015: Landsat 8 + 7; 2025: Landsat 8 + 9; WRS paths 17 and 18, row 30), from Microsoft
Planetary Computer (free, no account). Clouds, cloud shadow, cirrus, snow and fill are masked with QA_PIXEL.
Every scene is resampled (nearest) onto the composite grid (EPSG:32617, 30 m, 1169 x 781).

Output data/composites/milton_ndvi_season_<yr>.tif, 3 bands, NaN outside Milton / no clear look:
  1 ndvi_max  greenest clear look of the season (a field is green at some point; a construction site never is)
  2 ndvi_p10  10th percentile: close to the barest look (ploughed / harvested fields drop low, forest doesn't)
  3 n_clear   number of clear looks used
Usage: uv run --with pystac-client --with planetary-computer --with rasterio --with numpy python scripts/greenest_pixel.py [years]
"""
import sys, warnings
from pathlib import Path
import numpy as np, rasterio, pystac_client, planetary_computer
from rasterio.vrt import WarpedVRT
from rasterio.enums import Resampling
from rasterio.warp import transform_bounds

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
PLATS = {2005: ["landsat-5", "landsat-7"], 2015: ["landsat-8", "landsat-7"], 2025: ["landsat-8", "landsat-9"]}
BAD = (1 << 0) | (1 << 1) | (1 << 2) | (1 << 3) | (1 << 4) | (1 << 5)  # fill, dilated cloud, cirrus, cloud, shadow, snow

cat = pystac_client.Client.open("https://planetarycomputer.microsoft.com/api/stac/v1", modifier=planetary_computer.sign_inplace)
for y in [int(a) for a in sys.argv[1:]] or [2005, 2015, 2025]:
    with rasterio.open(ROOT / f"data/composites/milton_composite_{y}.tif") as r:
        prof = r.profile; grid = dict(crs=r.crs, transform=r.transform, width=r.width, height=r.height)
        inside = ~np.isnan(r.read(7))
        bb = transform_bounds(r.crs, "EPSG:4326", *r.bounds)
    items = list(cat.search(collections=["landsat-c2-l2"], bbox=bb, datetime=f"{y}-04-01/{y}-10-31",
                            query={"platform": {"in": PLATS[y]}, "eo:cloud_cover": {"lt": 70}}).items())
    stack = []
    for it in sorted(items, key=lambda i: i.datetime):
        def read(asset, dtype):
            with rasterio.open(it.assets[asset].href) as src, WarpedVRT(src, resampling=Resampling.nearest, **grid) as v:
                return v.read(1).astype(dtype)
        try:
            qa = read("qa_pixel", np.uint16)
            red = read("red", np.float32) * 2.75e-5 - 0.2
            nir = read("nir08", np.float32) * 2.75e-5 - 0.2
        except Exception as e:  # skip a scene that fails to load
            print(" skip", it.id, e, flush=True); continue
        ok = ((qa & BAD) == 0) & (qa > 0) & (red > 0) & (nir > 0) & inside
        nd = np.where(ok, (nir - red) / (nir + red), np.nan).astype(np.float32)
        stack.append(nd)
        print(y, it.id[:4], it.datetime.date(), f"clear {ok.sum() / inside.sum() * 100:.0f}%", flush=True)
    S = np.array(stack)
    n = (~np.isnan(S)).sum(0).astype(np.float32)
    mx = np.nanmax(S, 0); p10 = np.nanpercentile(S, 10, axis=0)
    mx[~inside | (n == 0)] = np.nan; p10[~inside | (n == 0)] = np.nan; n[~inside] = np.nan
    p = dict(prof, count=3, dtype="float32", nodata=np.nan, compress="lzw")
    with rasterio.open(ROOT / f"data/composites/milton_ndvi_season_{y}.tif", "w", **p) as w:
        w.write(np.array([mx, p10, n]))
        for i, d in enumerate(["ndvi_max", "ndvi_p10", "n_clear"], 1): w.set_band_description(i, d)
    print(f"{y}: {len(stack)} scenes, clear looks per pixel median {np.nanmedian(n):.0f} (min {np.nanmin(n):.0f})", flush=True)
