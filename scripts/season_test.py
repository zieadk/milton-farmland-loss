"""Do the season NDVI bands help? (Nov 21)

Same training points, same settings as the GEE RF (100 trees, sqrt features per split) and the default SVM
(RBF, C 100, gamma 0.125, standardised), with and without the season bands from scripts/greenest_pixel.py.
Scored once on the blind validation points (sample OA, GEE-RF-stratum area-weighted OA, kappa, UA/PA).
RF is averaged over 5 seeds so a lucky seed can't decide it. Also writes a full RF map with the season bands
(data/rf_season/milton_rf_season_<yr>.tif) for area checks.
Usage: uv run --with rasterio --with numpy --with scikit-learn --with geopandas python scripts/season_test.py [v3]
Writes results/season_test.md (or results/season_test_v3.md with the reviewed v3 training points).
"""
import sys, warnings
from pathlib import Path
import numpy as np, rasterio, geopandas as gpd
from rasterio.warp import transform as warp
from sklearn.ensemble import RandomForestClassifier
from sklearn.svm import SVC
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parent))
from accuracy import ROOT, NAMES, join, matrix, stats, mcnemar  # noqa: E402
warnings.filterwarnings("ignore")
SEEDS = range(5)
V3 = "v3" in sys.argv[1:]

lines = ["# Season NDVI bands: do they help? (Nov 21)", "",
         "RF = 100 trees, sqrt features (GEE defaults), mean of 5 seeds; SVM = RBF, C 100, gamma 0.125. Same training points. "
         "Validation points used once. OA shown as sample / area-weighted.", "",
         "| Year | Inputs | RF OA | RF κ | SVM OA | SVM κ | RF urban UA/PA | RF ag UA/PA | RF bare UA/PA |", "|---|---|---|---|---|---|---|---|---|"]
mc = []
for yr in (2005, 2015, 2025):
    with rasterio.open(ROOT / f"data/composites/milton_composite_{yr}.tif") as r:
        C = r.read(); T = r.transform; crs = r.crs; prof = r.profile
    Sx = rasterio.open(ROOT / f"data/composites/milton_ndvi_season_{yr}.tif").read()[:2]
    SP = rasterio.open(ROOT / f"data/composites/milton_composite_{yr}_spring.tif").read()
    AU = rasterio.open(ROOT / f"data/composites/milton_composite_{yr}_autumn.tif").read()
    gee = rasterio.open(ROOT / f"data/rf/milton_rf_{yr}.tif").read(1)
    g = gpd.read_file(ROOT / (f"data/training/v3/train_{yr}_v3.shp" if V3 else f"data/envi/{yr}/train_{yr}_utm.shp")).to_crs(crs)
    rc = np.array([rasterio.transform.rowcol(T, x, y) for x, y in zip(g.geometry.x, g.geometry.y)])
    lab = g.landcover.values.astype(int)
    pts, _, _ = join(yr); _, F, ref, _, lon, lat = map(list, zip(*pts))
    xs, ys = warp("EPSG:4326", crs, lon, lat)
    vrc = np.array([rasterio.transform.rowcol(T, a, b) for a, b in zip(xs, ys)])
    ref, F = np.array(ref), np.array(F)
    A = np.array([(gee == k).sum() for k in range(1, 6)], float); nh = np.array([(F == k).sum() for k in range(1, 6)], float)
    wt = (A / A.sum() / nh)[F - 1]
    preds = {}
    VARIANTS = (("8 bands", C), ("8 bands + season max/p10 NDVI", np.concatenate([C, Sx])),
                ("summer + spring + autumn (24)", np.concatenate([C, SP, AU])),
                ("all: 3 seasons + season NDVI (26)", np.concatenate([C, SP, AU, Sx])))
    for name, S in VARIANTS:
        X = S[:, rc[:, 0], rc[:, 1]].T; V = S[:, vrc[:, 0], vrc[:, 1]].T
        ok = ~np.isnan(X).any(1); Vf = np.nan_to_num(V, nan=0.0)
        rfp = [RandomForestClassifier(100, max_features="sqrt", n_jobs=-1, random_state=s).fit(X[ok], lab[ok]).predict(Vf) for s in SEEDS]
        rs = [stats(matrix(p, ref)) for p in rfp]
        oa = np.mean([s[0] for s in rs]); k = np.mean([s[1] for s in rs])
        ua = np.mean([s[2] for s in rs], 0); pa = np.mean([s[3] for s in rs], 0)
        woa = np.mean([(wt * (p == ref)).sum() / wt.sum() for p in rfp])
        sv = make_pipeline(StandardScaler(), SVC(C=100, gamma=0.125)).fit(X[ok], lab[ok]).predict(Vf)
        so, sk, _, _ = stats(matrix(sv, ref)); swo = (wt * (sv == ref)).sum() / wt.sum()
        preds[name] = (rfp[0], sv)
        lines.append(f"| {yr} | {name} | {oa*100:.1f} / {woa*100:.1f} | {k:.2f} | {so*100:.1f} / {swo*100:.1f} | {sk:.2f} | "
                     f"{ua[0]*100:.0f}/{pa[0]*100:.0f} | {ua[1]*100:.0f}/{pa[1]*100:.0f} | {ua[4]*100:.0f}/{pa[4]*100:.0f} |")
        print(lines[-1], flush=True)
        if name.startswith("all"):  # full map, seed 0, for area checks
            flat = S.reshape(S.shape[0], -1).T; good = ~np.isnan(flat).any(1)
            m = RandomForestClassifier(100, max_features="sqrt", n_jobs=-1, random_state=0).fit(X[ok], lab[ok])
            out = np.zeros(flat.shape[0], np.uint8); out[good] = m.predict(flat[good])
            d = ROOT / ("data/rf_season_v3" if V3 else "data/rf_season"); d.mkdir(exist_ok=True)
            with rasterio.open(d / f"milton_rf_season_{yr}.tif", "w", **dict(prof, count=1, dtype="uint8", nodata=0, compress="lzw")) as w:
                w.write(out.reshape(C.shape[1:]), 1)
            km = [round((out == c).sum() * 0.0009, 1) for c in range(1, 6)]
            lines_km = f"{yr} RF all-inputs map areas km² (urban/ag/forest/water/bare): {km}; GEE RF: {[round((gee == c).sum() * 0.0009, 1) for c in range(1, 6)]}"
            print(lines_km, flush=True); mc.append(lines_km)
    a = preds["8 bands"]
    for vname in list(preds)[1:]:
        for i, lbl in ((0, "RF"), (1, "SVM")):
            b_, c_, chi = mcnemar(ref, a[i], preds[vname][i])
            mc.append(f"{yr} {lbl} McNemar 8 bands vs {vname}: b = {b_}, c = {c_}, χ² = {chi:.2f}{' (significant)' if chi > 3.84 else ''}")
lines += ["", "## Map areas and McNemar (seed 0)", ""] + [f"- {m}" for m in mc]
(ROOT / f"results/season_test{'_v3' if V3 else ''}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
print("\n".join(mc))
