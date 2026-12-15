"""Table 4: error-adjusted (stratified) area estimates with 95% CI (Olofsson et al. 2014), and accuracy of the
cleaned final maps.

The validation sample was stratified on the GEE RF map (50 points per class), so the strata are the GEE map
classes. The estimated area of each *reference* class depends only on the strata and the reference labels,
so it is a valid, map-independent estimate to compare every map against.

Usage: uv run --with rasterio --with numpy python scripts/area_estimates.py
"""
import sys
from pathlib import Path
import numpy as np, rasterio
from rasterio.warp import transform as warp
sys.path.insert(0, str(Path(__file__).parent))
from accuracy import join, matrix, stats, olofsson, NAMES

ROOT = Path(__file__).resolve().parents[1]
PX = 0.0009
rows, acc = [], []
for y in (2005, 2015, 2025):
    pts, _, _ = join(y)
    _, strat, ref, _, lon, lat = map(list, zip(*pts))
    gee = rasterio.open(ROOT / f"data/rf/milton_rf_{y}.tif").read(1)
    W_km2 = np.array([(gee == k).sum() * PX for k in range(1, 6)])
    _, _, _, area, ci = olofsson(matrix(strat, ref), W_km2)
    maps = {}
    for tag, p in (("final", f"data/rf_final/milton_rf_final_{y}.tif"), ("clean", f"data/rf_clean/milton_rf_clean_{y}.tif")):
        with rasterio.open(ROOT / p) as r:
            a = r.read(1); xs, ys = warp("EPSG:4326", r.crs, lon, lat)
            rr, cc = rasterio.transform.rowcol(r.transform, xs, ys)
        maps[tag] = (a, a[rr, cc])
    a, cls = maps["clean"]
    ok = np.array(cls) == np.array(ref)
    n_h = np.array([np.sum(np.array(strat) == k) for k in range(1, 6)])
    oa_w = sum(W_km2[k - 1] / W_km2.sum() * ok[np.array(strat) == k].mean() for k in range(1, 6))
    oa, kap, _, _ = stats(matrix(cls, ref))
    acc.append(f"| {y} | {len(ref)} | {oa*100:.1f}% | {kap:.2f} | {oa_w*100:.1f}% |")
    for k, n in enumerate(NAMES):
        fin, cln = ((maps[t][0] == k + 1).sum() * PX for t in ("final", "clean"))
        inside = "yes" if abs(cln - area[k]) <= ci[k] else "no"
        rows.append(f"| {y} | {n} | {fin:.1f} | {cln:.1f} | {area[k]:.1f} ± {ci[k]:.1f} | {inside} |")
    assert abs(area.sum() - W_km2.sum()) < 0.01  # estimates partition Milton

out = ["# Table 4. Mapped vs error-adjusted class areas (km²), and accuracy of the cleaned maps", "",
       "Built by `scripts/area_estimates.py`. Error-adjusted areas use the stratified estimator of Olofsson et al. (2014): "
       "strata = GEE RF map classes (50 validation points each), weights = their mapped areas. ± is the 95% CI.", "",
       "Final RF = `data/rf_final` (26 inputs, reviewed points). Cleaned = final RF with the temporal urban rule "
       "(`scripts/clean_maps.py`: Liu & Zhou (2004) Rule IV: a pixel that is urban, other, urban keeps urban in the middle map; nothing else is edited).", "",
       "| Year | Class | Final RF map | Cleaned map | Error-adjusted estimate | Cleaned map inside 95% CI? |", "|---|---|---|---|---|---|", *rows, "",
       "## Accuracy of the cleaned maps (same 250 validation points)", "",
       "| Year | n | OA | Kappa | Area-weighted OA |", "|---|---|---|---|---|", *acc]
(ROOT / "results/table4_areas.md").write_text("\n".join(out) + "\n", encoding="utf-8")
print("\n".join(out))
