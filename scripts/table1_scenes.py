"""Table 1: the Landsat scenes behind every input layer.

Summer (Jun-Aug) scenes come from data/scene_details.csv (the GEE summer composites). Spring, autumn and the
season-NDVI scenes were never written down when the composites were made (Nov 21), so this re-runs the selection
rules of scripts/season_composites.py and scripts/greenest_pixel.py on Planetary Computer, reading only QA_PIXEL:
  season NDVI: every scene Apr 1 - Oct 31, < 70% cloud (greenest_pixel.py: all of them are used)
  spring / autumn: Apr-May / Sep-Oct, < 70% cloud, kept if >= 5% of Milton is clear; if > 1% of Milton then has
  < 2 clear looks, the same months of the year before and after are added (season_composites.py)
Scene counts are checked against the counts those scripts printed on Nov 21.
Writes results/table1_scenes.csv (one row per scene and layer) and results/table1.md.
Usage: uv run --with pystac-client --with planetary-computer --with rasterio --with numpy python scripts/table1_scenes.py
"""
import csv, warnings
from pathlib import Path
import numpy as np, rasterio, pystac_client, planetary_computer
from rasterio.vrt import WarpedVRT
from rasterio.enums import Resampling
from rasterio.warp import transform_bounds

warnings.filterwarnings("ignore")
ROOT = Path(__file__).resolve().parents[1]
PLATS = {2005: ["landsat-5", "landsat-7"], 2015: ["landsat-8", "landsat-7"], 2025: ["landsat-8", "landsat-9"]}
SENSOR = {"landsat-5": "Landsat 5 TM", "landsat-7": "Landsat 7 ETM+", "landsat-8": "Landsat 8 OLI", "landsat-9": "Landsat 9 OLI-2"}
BAD = (1 << 0) | (1 << 1) | (1 << 2) | (1 << 3) | (1 << 4) | (1 << 5)
LOGGED = {(2005, "spring"): 13, (2005, "autumn"): 5, (2015, "spring"): 13, (2015, "autumn"): 6,
          (2025, "spring"): 2, (2025, "autumn"): 14, (2005, "ndvi"): 28, (2015, "ndvi"): 23, (2025, "ndvi"): 18}
cat = pystac_client.Client.open("https://planetarycomputer.microsoft.com/api/stac/v1", modifier=planetary_computer.sign_inplace)
cache = {}


def search(bb, y, s, e, plats):
    return sorted(cat.search(collections=["landsat-c2-l2"], bbox=bb, datetime=f"{y}-{s}/{y}-{e}",
                             query={"platform": {"in": plats}, "eo:cloud_cover": {"lt": 70}}).items(), key=lambda i: i.datetime)


def clear(it, grid, inside):
    if it.id not in cache:
        try:
            with rasterio.open(it.assets["qa_pixel"].href) as src, WarpedVRT(src, resampling=Resampling.nearest, **grid) as v:
                qa = v.read(1)
            cache[it.id] = ((qa & BAD) == 0) & (qa > 0) & inside
        except Exception as ex:
            print(" skip", it.id, ex, flush=True); cache[it.id] = None
    return cache[it.id]


rows, check = [], []
for y in (2005, 2015, 2025):
    with rasterio.open(ROOT / f"data/composites/milton_composite_{y}.tif") as r:
        grid = dict(crs=r.crs, transform=r.transform, width=r.width, height=r.height)
        inside = ~np.isnan(r.read(7)); bb = transform_bounds(r.crs, "EPSG:4326", *r.bounds)
    N = inside.sum()

    def row(it, layer, ok):
        p = it.properties
        rows.append(dict(year=y, layer=layer, date=str(it.datetime.date()), sensor=SENSOR[p["platform"]],
                         path_row=f"{int(p['landsat:wrs_path']):03d}/{int(p['landsat:wrs_row']):03d}",
                         scene_id=it.id, cloud_cover_scene=round(p["eo:cloud_cover"], 1),
                         clear_pct_milton=round(ok.sum() / N * 100, 1)))

    used = [(it, clear(it, grid, inside)) for it in search(bb, y, "04-01", "10-31", PLATS[y])]
    used = [(it, ok) for it, ok in used if ok is not None]
    for it, ok in used: row(it, "season NDVI (Apr-Oct)", ok)
    check.append((y, "ndvi", len(used)))
    for name, (s, e) in {"spring": ("04-01", "05-31"), "autumn": ("09-01", "10-31")}.items():
        pick = [(it, ok) for it in search(bb, y, s, e, PLATS[y]) for ok in [clear(it, grid, inside)]
                if ok is not None and ok.sum() >= 0.05 * N]
        n = sum(ok.astype(int) for _, ok in pick) if pick else np.zeros(inside.shape, int)
        if (n[inside] < 2).mean() > 0.01:
            for yy in (y - 1, y + 1):
                pick += [(it, ok) for it in search(bb, yy, s, e, PLATS[y]) for ok in [clear(it, grid, inside)]
                         if ok is not None and ok.sum() >= 0.05 * N]
        for it, ok in pick: row(it, f"{name} ({'Apr-May' if name == 'spring' else 'Sep-Oct'})", ok)
        check.append((y, name, len(pick)))
    print(y, "done", flush=True)

with open(ROOT / "data/scene_details.csv", encoding="utf-8") as f:
    for r in csv.DictReader(f):
        rows.append(dict(year=int(r["year"]), layer="summer (Jun-Aug)", date=r["date"],
                         sensor={"LANDSAT_5": "Landsat 5 TM", "LANDSAT_8": "Landsat 8 OLI", "LANDSAT_9": "Landsat 9 OLI-2"}[r["satellite"]],
                         path_row=f"{r['scene'].split('_')[2][:3]}/{r['scene'].split('_')[2][3:]}", scene_id=r["scene"],
                         cloud_cover_scene=r["cloud_cover"], clear_pct_milton=""))
order = {"summer": 0, "spring": 1, "autumn": 2, "season": 3}
rows.sort(key=lambda r: (r["year"], order[r["layer"].split()[0]], r["date"]))
with open(ROOT / "results/table1_scenes.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

md = ["# Table 1. Landsat scenes used for each year", "",
      "Landsat Collection 2 Level-2 surface reflectance (USGS; atmospherically corrected with LEDAPS for TM/ETM+ and LaSRC for OLI). "
      "Clouds, cloud shadow, cirrus and snow masked with the QA_PIXEL band. Full scene list: `results/table1_scenes.csv`.", "",
      "| Year | Layer | Satellite / sensor | Scenes | Acquisition dates |", "|---|---|---|---|---|"]
for y in (2005, 2015, 2025):
    for layer in ("summer (Jun-Aug)", "spring (Apr-May)", "autumn (Sep-Oct)", "season NDVI (Apr-Oct)"):
        rr = [r for r in rows if r["year"] == y and r["layer"] == layer]
        if not rr: continue
        sens = ", ".join(sorted({r["sensor"] for r in rr}))
        yrs = sorted({r["date"][:4] for r in rr})
        dates = f"{rr[0]['date']} to {rr[-1]['date']}" + (f" (years {', '.join(yrs)})" if len(yrs) > 1 else "")
        md.append(f"| {y} | {layer} | {sens} | {len(rr)} | {dates} |")
md += ["", "Summer scenes: Google Earth Engine (WRS paths 017 and 018, row 030), from `data/scene_details.csv`, which also lists each scene's geometric RMSE (4.0–8.1 m). "
       "Spring, autumn and season-NDVI scenes: Microsoft Planetary Computer (WRS paths 017 and 018, row 030), < 70% scene cloud cover; "
       "spring and autumn keep scenes with at least 5% of Milton clear, and add the same months of the neighbouring years where a "
       "pixel had fewer than two clear looks. Landsat 7 ETM+ scenes after 2003 have SLC-off stripes; the median skips the gaps.", "",
       "Check against the scene counts printed when the composites were built (Nov 21):", ""]
md += [f"- {y} {k}: {n} scenes (logged {LOGGED[(y, k)]}){'' if n == LOGGED[(y, k)] else ' MISMATCH'}" for y, k, n in check]
(ROOT / "results/table1.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print("\n".join(md))
