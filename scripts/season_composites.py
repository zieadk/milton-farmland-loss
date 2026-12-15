"""Spring and autumn composites (Nov 21), to sit next to the summer composite.

Same recipe as the summer composite: Landsat Collection 2 Level-2 surface reflectance, clouds/shadow/cirrus/snow
masked with QA_PIXEL, per-pixel median, 30 m on the composite grid (EPSG:32617, 1169 x 781).
  spring = Apr 1 - May 31, autumn = Sep 1 - Oct 31, of the same year; widened to the year before and after
  (same months) if a pixel has fewer than 2 clear looks.
Sensors: 2005 Landsat 5 (+7), 2015 Landsat 8 (+7), 2025 Landsat 8/9. Landsat 7 after 2003 has striping gaps
(SLC-off); the median just skips them.
Source: Microsoft Planetary Computer (free, no account). Bands: blue, green, red, nir, swir1, swir2, NDVI, NDBI.
Output: data/composites/milton_composite_<yr>_<spring|autumn>.tif (8 bands, NaN outside Milton / no clear look).
Usage: uv run --with pystac-client --with planetary-computer --with rasterio --with numpy python scripts/season_composites.py [years]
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
SEASONS = {"spring": ("04-01", "05-31"), "autumn": ("09-01", "10-31")}
ASSETS = ["blue", "green", "red", "nir08", "swir16", "swir22"]
BAD = (1 << 0) | (1 << 1) | (1 << 2) | (1 << 3) | (1 << 4) | (1 << 5)
cat = pystac_client.Client.open("https://planetarycomputer.microsoft.com/api/stac/v1", modifier=planetary_computer.sign_inplace)


def scenes(bb, years, plats, s, e):
    out = []
    for yy in years:
        out += list(cat.search(collections=["landsat-c2-l2"], bbox=bb, datetime=f"{yy}-{s}/{yy}-{e}",
                               query={"platform": {"in": plats}, "eo:cloud_cover": {"lt": 70}}).items())
    return sorted(out, key=lambda i: i.datetime)


def load(items, grid, inside, tag):
    stack = []
    for it in items:
        try:
            with rasterio.open(it.assets["qa_pixel"].href) as src, WarpedVRT(src, resampling=Resampling.nearest, **grid) as v:
                qa = v.read(1)
            ok = ((qa & BAD) == 0) & (qa > 0) & inside
            if ok.sum() < 0.05 * inside.sum():
                continue
            bands = []
            for a in ASSETS:
                with rasterio.open(it.assets[a].href) as src, WarpedVRT(src, resampling=Resampling.nearest, **grid) as v:
                    bands.append(v.read(1).astype(np.float32) * 2.75e-5 - 0.2)
            B = np.array(bands); B[:, ~ok] = np.nan
            B[:, (B <= 0).any(0)] = np.nan  # fill / bad values
            stack.append(B)
            print(f"  {tag} {it.datetime.date()} {it.properties['platform']} clear {ok.sum() / inside.sum() * 100:.0f}%", flush=True)
        except Exception as ex:
            print("  skip", it.id, ex, flush=True)
    return stack


for y in [int(a) for a in sys.argv[1:]] or [2005, 2015, 2025]:
    with rasterio.open(ROOT / f"data/composites/milton_composite_{y}.tif") as r:
        prof = r.profile; grid = dict(crs=r.crs, transform=r.transform, width=r.width, height=r.height)
        inside = ~np.isnan(r.read(7)); bb = transform_bounds(r.crs, "EPSG:4326", *r.bounds)
    for name, (s, e) in SEASONS.items():
        st = load(scenes(bb, [y], PLATS[y], s, e), grid, inside, f"{y} {name}")
        n = (~np.isnan(np.array([b[3] for b in st]))).sum(0) if st else np.zeros(inside.shape, int)
        if (n[inside] < 2).mean() > 0.01:  # widen to neighbouring years for thin pixels
            st += load(scenes(bb, [y - 1, y + 1], PLATS[y], s, e), grid, inside, f"{y}±1 {name}")
        S = np.array(st)
        med = np.nanmedian(S, 0)  # 6 x H x W
        blue, green, red, nir, sw1, sw2 = med
        ndvi = (nir - red) / (nir + red); ndbi = (sw1 - nir) / (sw1 + nir)
        out = np.concatenate([med, ndvi[None], ndbi[None]]).astype(np.float32)
        out[:, ~inside] = np.nan
        p = dict(prof, count=8, dtype="float32", nodata=np.nan, compress="lzw")
        with rasterio.open(ROOT / f"data/composites/milton_composite_{y}_{name}.tif", "w", **p) as w:
            w.write(out)
            for i, d in enumerate(["blue", "green", "red", "nir", "swir1", "swir2", "NDVI", "NDBI"], 1): w.set_band_description(i, d)
        nn = (~np.isnan(S[:, 3])).sum(0)
        print(f"{y} {name}: {len(S)} scenes, clear looks median {np.median(nn[inside]):.0f}, "
              f"no clear look {np.isnan(out[6][inside]).mean() * 100:.2f}% of Milton", flush=True)
