"""Does Random Forest get better with other settings or inputs? (Nov 21)

Local sklearn replica of Hamza's GEE RF (100 trees, 8 bands, agrees ~94% with the GEE map).
Settings are chosen ONLY by 5-fold cross-validation on the training points; the validation points are used once,
at the end, to score each variant. Validation OA is reported two ways:
  sample  = plain share of the 250 points correct
  area-wt = each point weighted by its GEE-RF stratum's share of Milton (the sample was drawn 50 per GEE-RF class)

Variants:
  A  baseline: 100 trees, sqrt(8) ≈ 3 features per split, leaf 1 (= GEE defaults)
  B  tuned:    grid over trees / features per split / min leaf / class weights, best CV
  C  + neighbourhood: B plus 3x3 mean and 3x3 std of each band (16 extra features), like A2's colour mean/std segments
  D  3x3 blocks: each training point becomes its 3x3 block of pixels (9x the samples, like a small polygon),
     CV grouped by point so neighbours never sit in both train and test
  E  C + D together

Usage: uv run --with rasterio --with numpy --with scipy --with scikit-learn --with geopandas python scripts/rf_tuning.py
Writes results/rf_tuning.md.
"""
import sys, itertools, warnings
from pathlib import Path
import numpy as np, rasterio, geopandas as gpd
from rasterio.warp import transform as warp
from scipy import ndimage as ndi
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold, StratifiedGroupKFold, cross_val_score

sys.path.insert(0, str(Path(__file__).resolve().parent))
from accuracy import ROOT, join, matrix, stats  # noqa: E402
warnings.filterwarnings("ignore")
YEARS = [int(a) for a in sys.argv[1:]] or [2005, 2015, 2025]
GRID = dict(n_estimators=[100, 300], max_features=[2, 3, 5, 8], min_samples_leaf=[1, 3], class_weight=[None, "balanced"])


def neighbourhood(C):
    """3x3 mean and std per band, ignoring NaN outside Milton."""
    out = []
    for b in C:
        ok = ~np.isnan(b); v = np.where(ok, b, 0.0)
        n = ndi.uniform_filter(ok.astype(float), 3); n[n == 0] = np.nan
        m = ndi.uniform_filter(v, 3) / n
        m2 = ndi.uniform_filter(v * v, 3) / n
        out += [m, np.sqrt(np.clip(m2 - m * m, 0, None))]
    return np.concatenate([C, np.array(out)])


def best_params(X, y, groups=None):
    cv = StratifiedGroupKFold(5, shuffle=True, random_state=0) if groups is not None else StratifiedKFold(5, shuffle=True, random_state=0)
    best = (-1, None)
    for vals in itertools.product(*GRID.values()):
        p = dict(zip(GRID, vals))
        mf = min(p["max_features"], X.shape[1])
        rf = RandomForestClassifier(**{**p, "max_features": mf}, n_jobs=-1, random_state=0)
        s = cross_val_score(rf, X, y, cv=cv, groups=groups).mean()
        if s > best[0]:
            best = (s, {**p, "max_features": mf})
    return best


def main():
    lines = ["# Random Forest: settings and inputs (Nov 21)", "",
             "Local sklearn RF on the same composites and final training points. Settings picked by 5-fold CV on training points only; "
             "validation points (blind labels) used once to score. Sample = share of points correct; area-wt = weighted by GEE-RF stratum area.", ""]
    summary = []
    for yr in YEARS:
        with rasterio.open(ROOT / f"data/composites/milton_composite_{yr}.tif") as r:
            C = r.read(); T = r.transform; crs = r.crs
        gee = rasterio.open(ROOT / f"data/rf/milton_rf_{yr}.tif").read(1)
        N = neighbourhood(C)
        g = gpd.read_file(ROOT / f"data/envi/{yr}/train_{yr}_utm.shp").to_crs(crs)
        rc = np.array([rasterio.transform.rowcol(T, x, y) for x, y in zip(g.geometry.x, g.geometry.y)])
        lab = g.landcover.values.astype(int)
        # 3x3 blocks around each point (inside the image and Milton)
        br, bc, bl, bg = [], [], [], []
        for i, (r0, c0) in enumerate(rc):
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    rr, cc = r0 + dr, c0 + dc
                    if 0 <= rr < C.shape[1] and 0 <= cc < C.shape[2] and not np.isnan(C[:, rr, cc]).any():
                        br.append(rr); bc.append(cc); bl.append(lab[i]); bg.append(i)
        br, bc, bl, bg = map(np.array, (br, bc, bl, bg))

        pts, _, _ = join(yr)
        _, gee_cls, ref, _, lon, lat = map(list, zip(*pts))
        xs, ys = warp("EPSG:4326", crs, lon, lat)
        vrc = np.array([rasterio.transform.rowcol(T, x, y) for x, y in zip(xs, ys)])
        ref = np.array(ref); F = np.array(gee_cls)
        A = np.array([(gee == k).sum() for k in range(1, 6)], float); nh = np.array([(F == k).sum() for k in range(1, 6)], float)
        wt = (A / A.sum() / nh)[F - 1]

        def score(model, S):
            pred = model.predict(S[:, vrc[:, 0], vrc[:, 1]].T)
            oa, k, ua, pa = stats(matrix(pred, ref))
            return oa, (wt * (pred == ref)).sum() / wt.sum(), k, ua, pa

        oa_g, k_g, ua_g, pa_g = stats(matrix(gee_cls, ref))
        rows = [("GEE RF (the map we report)", "-", "100 trees, GEE defaults", oa_g, (wt * (F == ref)).sum() / wt.sum(), k_g, ua_g, pa_g)]
        variants = [("A baseline replica", C, False, dict(n_estimators=100, max_features=3, min_samples_leaf=1, class_weight=None)),
                    ("B tuned settings", C, False, None),
                    ("C + 3x3 mean/std", N, False, None),
                    ("D 3x3 blocks", C, True, None),
                    ("E 3x3 mean/std + blocks", N, True, None)]
        for name, S, blocks, fixed in variants:
            if blocks:
                X, y, grp = S[:, br, bc].T, bl, bg
            else:
                X, y, grp = S[:, rc[:, 0], rc[:, 1]].T, lab, None
            ok = ~np.isnan(X).any(1); X, y = X[ok], y[ok]; grp = grp[ok] if grp is not None else None
            if fixed:
                cv = StratifiedKFold(5, shuffle=True, random_state=0)
                cvs = cross_val_score(RandomForestClassifier(**fixed, n_jobs=-1, random_state=0), X, y, cv=cv).mean(); p = fixed
            else:
                cvs, p = best_params(X, y, grp)
            m = RandomForestClassifier(**p, n_jobs=-1, random_state=0).fit(X, y)
            oa, woa, k, ua, pa = score(m, S)
            ps = f"{p['n_estimators']} trees, {p['max_features']} feat/split, leaf {p['min_samples_leaf']}, {p['class_weight'] or 'no'} weights"
            rows.append((name, f"{cvs*100:.1f}%", ps, oa, woa, k, ua, pa))
            print(yr, name, f"CV {cvs*100:.1f}", f"val {oa*100:.1f} / {woa*100:.1f}", ps, flush=True)

        lines += [f"## {yr} ({len(g)} training points, {len(ref)} validation points)", "",
                  "| Variant | CV acc. (training) | Settings | Val. OA sample | Val. OA area-wt | Kappa | Urban UA/PA | Ag UA/PA | Bare UA/PA |",
                  "|---|---|---|---|---|---|---|---|---|"]
        for name, cvs, ps, oa, woa, k, ua, pa in rows:
            lines.append(f"| {name} | {cvs} | {ps} | {oa*100:.1f}% | {woa*100:.1f}% | {k:.2f} | "
                         f"{ua[0]*100:.0f}/{pa[0]*100:.0f} | {ua[1]*100:.0f}/{pa[1]*100:.0f} | {ua[4]*100:.0f}/{pa[4]*100:.0f} |")
        lines.append("")
        summary.append((yr, rows))

    lines += ["## Summary: validation OA (sample / area-weighted)", "", "| Variant | " + " | ".join(str(y) for y, _ in summary) + " |",
              "|---|" + "---|" * len(summary)]
    for i in range(len(summary[0][1])):
        lines.append(f"| {summary[0][1][i][0]} | " + " | ".join(f"{r[i][3]*100:.1f} / {r[i][4]*100:.1f}" for _, r in summary) + " |")
    (ROOT / "results/rf_tuning.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines[-(len(summary[0][1]) + 3):]))


if __name__ == "__main__":
    main()
