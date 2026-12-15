"""SVM settings (Nov 21): RBF SVM, C and gamma chosen by 5-fold CV on training points only, then scored once
on the validation points (sample OA and GEE-RF-stratum area-weighted OA). Bands are standardised first.
Usage: uv run --with rasterio --with numpy --with scikit-learn --with geopandas python scripts/svm_tuning.py
Writes results/svm_tuning.md.
"""
import sys, itertools, warnings
from pathlib import Path
import numpy as np, rasterio, geopandas as gpd
from rasterio.warp import transform as warp
from sklearn.svm import SVC
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import StratifiedKFold, cross_val_score

sys.path.insert(0, str(Path(__file__).resolve().parent))
from accuracy import ROOT, join, matrix, stats  # noqa: E402
warnings.filterwarnings("ignore")
CS, GS = [1, 10, 100, 1000], [0.01, 0.03, 0.125, 0.5, 1.0]

lines = ["# SVM settings (Nov 21)", "", "RBF SVM on standardised bands. C and gamma picked by 5-fold CV on training points; validation used once.", "",
         "| Year | Best C | Best gamma | CV acc. | Val. OA sample | Val. OA area-wt | Kappa | Default (C 100, gamma 0.125) sample / area-wt |",
         "|---|---|---|---|---|---|---|---|"]
for yr in (2005, 2015, 2025):
    with rasterio.open(ROOT / f"data/composites/milton_composite_{yr}.tif") as r:
        C = r.read(); T = r.transform; crs = r.crs
    gee = rasterio.open(ROOT / f"data/rf/milton_rf_{yr}.tif").read(1)
    g = gpd.read_file(ROOT / f"data/envi/{yr}/train_{yr}_utm.shp").to_crs(crs)
    rc = np.array([rasterio.transform.rowcol(T, x, y) for x, y in zip(g.geometry.x, g.geometry.y)])
    X, y = C[:, rc[:, 0], rc[:, 1]].T, g.landcover.values.astype(int)
    pts, _, _ = join(yr); _, F, ref, _, lon, lat = map(list, zip(*pts))
    xs, ys = warp("EPSG:4326", crs, lon, lat)
    vrc = np.array([rasterio.transform.rowcol(T, a, b) for a, b in zip(xs, ys)]); V = C[:, vrc[:, 0], vrc[:, 1]].T
    ref, F = np.array(ref), np.array(F)
    A = np.array([(gee == k).sum() for k in range(1, 6)], float); nh = np.array([(F == k).sum() for k in range(1, 6)], float)
    wt = (A / A.sum() / nh)[F - 1]
    cv = StratifiedKFold(5, shuffle=True, random_state=0)
    best = max(((cross_val_score(make_pipeline(StandardScaler(), SVC(C=c, gamma=gm)), X, y, cv=cv).mean(), c, gm)
                for c, gm in itertools.product(CS, GS)))

    def val(c, gm):
        p = make_pipeline(StandardScaler(), SVC(C=c, gamma=gm)).fit(X, y).predict(V)
        oa, k, _, _ = stats(matrix(p, ref)); return oa, (wt * (p == ref)).sum() / wt.sum(), k
    oa, woa, k = val(best[1], best[2]); d = val(100, 0.125)
    lines.append(f"| {yr} | {best[1]} | {best[2]} | {best[0]*100:.1f}% | {oa*100:.1f}% | {woa*100:.1f}% | {k:.2f} | {d[0]*100:.1f}% / {d[1]*100:.1f}% |")
    print(lines[-1], flush=True)
(ROOT / "results/svm_tuning.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
