"""Final inputs and Random Forest maps (Nov 21).

1. 26-band stack per year -> data/stack/milton_stack26_<yr>.tif (gitignored; nodata -9999, for ArcGIS/ENVI too):
     1-8   summer composite (GEE, Jun-Aug): blue, green, red, nir, swir1, swir2, NDVI, NDBI
     9-16  spring (Apr-May) same bands      (scripts/season_composites.py)
     17-24 autumn (Sep-Oct) same bands
     25    Apr-Oct max NDVI, 26 Apr-Oct 10th-percentile NDVI (scripts/greenest_pixel.py)
   Pixels with no clear spring/autumn look (< 0.7% of Milton) are filled from the matching summer band
   (season NDVI from summer NDVI), so every pixel inside Milton gets a class.
2. Random Forest (sklearn, 500 trees, sqrt features per split, seed 0) trained on the reviewed v3 training points
   (data/training/v3/train_<yr>_v3.shp) -> data/rf_final/milton_rf_final_<yr>.tif (codes 1-5, 0 = outside Milton).
Usage: uv run --with rasterio --with numpy --with scikit-learn --with geopandas python scripts/final_rf.py
"""
from pathlib import Path
import numpy as np, rasterio, geopandas as gpd
from sklearn.ensemble import RandomForestClassifier

ROOT = Path(__file__).resolve().parents[1]
NAMES = ["blue", "green", "red", "nir", "swir1", "swir2", "NDVI", "NDBI"]
DESC = [f"summer_{n}" for n in NAMES] + [f"spring_{n}" for n in NAMES] + [f"autumn_{n}" for n in NAMES] + ["ndvi_max", "ndvi_p10"]
(ROOT / "data/stack").mkdir(exist_ok=True); (ROOT / "data/rf_final").mkdir(exist_ok=True)

for y in (2005, 2015, 2025):
    with rasterio.open(ROOT / f"data/composites/milton_composite_{y}.tif") as r:
        su = r.read(); prof = r.profile; T = r.transform; crs = r.crs
    sp = rasterio.open(ROOT / f"data/composites/milton_composite_{y}_spring.tif").read()
    au = rasterio.open(ROOT / f"data/composites/milton_composite_{y}_autumn.tif").read()
    nd = rasterio.open(ROOT / f"data/composites/milton_ndvi_season_{y}.tif").read()[:2]
    inside = ~np.isnan(su).any(0)
    filled = 0
    for S in (sp, au):
        gap = np.isnan(S) & inside; filled += gap.any(0).sum(); S[gap] = su[gap]
    for i in range(2):
        gap = np.isnan(nd[i]) & inside; nd[i][gap] = su[6][gap]
    X = np.concatenate([su, sp, au, nd]).astype(np.float32)
    X[:, ~inside] = np.nan
    p = dict(prof, count=26, dtype="float32", nodata=-9999, compress="lzw")
    with rasterio.open(ROOT / f"data/stack/milton_stack26_{y}.tif", "w", **p) as w:
        w.write(np.where(np.isnan(X), -9999, X))
        for i, d in enumerate(DESC, 1): w.set_band_description(i, d)

    g = gpd.read_file(ROOT / f"data/training/v3/train_{y}_v3.shp").to_crs(crs)
    rc = np.array([rasterio.transform.rowcol(T, a, b) for a, b in zip(g.geometry.x, g.geometry.y)])
    Xt = X[:, rc[:, 0], rc[:, 1]].T; yt = g.landcover.values.astype(int)
    ok = ~np.isnan(Xt).any(1)
    rf = RandomForestClassifier(500, max_features="sqrt", n_jobs=-1, random_state=0, oob_score=True).fit(Xt[ok], yt[ok])
    flat = X.reshape(26, -1).T; good = inside.ravel()
    out = np.zeros(flat.shape[0], np.uint8); out[good] = rf.predict(flat[good])
    with rasterio.open(ROOT / f"data/rf_final/milton_rf_final_{y}.tif", "w",
                       **dict(prof, count=1, dtype="uint8", nodata=0, compress="lzw")) as w:
        w.write(out.reshape(inside.shape), 1)
    km = [round((out == k).sum() * 0.0009, 1) for k in range(1, 6)]
    imp = rf.feature_importances_; top = np.argsort(imp)[::-1][:5]
    print(f"{y}: {ok.sum()} training points, OOB {rf.oob_score_*100:.1f}%, gap-filled px {filled}, "
          f"areas km2 {km}, top inputs {[DESC[i] for i in top]}", flush=True)
