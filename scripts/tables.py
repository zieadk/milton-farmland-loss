"""Tables 2 and 3 (Member 5) from the validation points.

Table 2: Random Forest accuracy per year (OA, kappa, UA/PA per class).
Table 3: RF vs maximum likelihood vs SVM per year (OA, kappa) and McNemar for each pair.

Usage:  uv run --with rasterio --with numpy python scripts/tables.py [--source final|envi|arcgis]
  final  -> RF data/rf_final/milton_rf_final_<yr>.tif (26 inputs, v3 points; scripts/final_rf.py) and
            ML/SVM data/arcgis_final/<yr>/milton_{ml,svm}_final_<yr>.tif (same inputs/points, ArcGIS Pro)
  envi   -> GEE RF + data/envi/<yr>/milton_ml_<yr>.tif, milton_svm_<yr>.tif (summer 8 bands, original points)
  arcgis -> GEE RF + data/arcgis/<yr>/milton_ml_arcgis_<yr>.tif, milton_svm_arcgis_<yr>.tif (summer 8 bands, original points)
Default: final. Writes results/tables.md (results/tables_<source>.md for envi/arcgis), table2.csv, table3.csv,
and for final the full error matrices in results/accuracy_final_<yr>.md.
The validation sample was drawn 50 per class of the GEE RF map, so area-weighted OA always uses the GEE RF strata.
"""
import argparse, csv, math, sys
from pathlib import Path
import numpy as np, rasterio
from rasterio.warp import transform as warp

sys.path.insert(0, str(Path(__file__).resolve().parent))
from accuracy import ROOT, NAMES, join, matrix, stats, mcnemar  # noqa: E402

YEARS = [2005, 2015, 2025]
SHORT = ["Urban", "Agriculture", "Forest", "Water", "Bare"]


def paths(src, y):
    if src == "final":
        d = ROOT / f"data/arcgis_final/{y}"; return d / f"milton_ml_final_{y}.tif", d / f"milton_svm_final_{y}.tif"
    if src == "envi":
        d = ROOT / f"data/envi/{y}"; return d / f"milton_ml_{y}.tif", d / f"milton_svm_{y}.tif"
    d = ROOT / f"data/arcgis/{y}"; return d / f"milton_ml_arcgis_{y}.tif", d / f"milton_svm_arcgis_{y}.tif"


def sample(path, lon, lat):
    with rasterio.open(path) as r:
        xs, ys = warp("EPSG:4326", r.crs, lon, lat)
        return [int(v[0]) for v in r.sample(zip(xs, ys))]


def p_value(chi):  # chi-square, 1 df
    return math.erfc(math.sqrt(chi / 2)) if chi > 0 else 1.0


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--source", choices=["final", "envi", "arcgis"], default="final"); a = ap.parse_args()
    src = a.source
    software = {"envi": "ENVI", "arcgis": "ArcGIS Pro", "final": "ArcGIS Pro"}[src]
    from accuracy import fmt  # noqa: E402
    t2, t3, overlap, gee_cmp = [], [], [], []
    for y in YEARS:
        pts, _, _ = join(y)
        _, gee_rf, ref, _, lon, lat = map(list, zip(*pts))
        rf = sample(ROOT / f"data/rf_final/milton_rf_final_{y}.tif", lon, lat) if src == "final" else gee_rf
        ml_p, svm_p = paths(src, y)
        maps = {"RF": rf, "ML": sample(ml_p, lon, lat), "SVM": sample(svm_p, lon, lat)}
        s = {k: stats(matrix(v, ref)) for k, v in maps.items()}
        # area-weighted OA: each point weighted by its RF stratum's share of Milton / points in that stratum,
        # so every classifier is scored without the 50-per-RF-class sampling favouring or penalising it
        with rasterio.open(ROOT / f"data/rf/milton_rf_{y}.tif") as r:
            arr = r.read(1)
        R = np.array(ref); F = np.array(gee_rf)
        A = np.array([(arr == c).sum() for c in range(1, 6)], float); nh = np.array([(F == c).sum() for c in range(1, 6)], float)
        wt = (A / A.sum() / nh)[F - 1]
        woa = {kk: (wt * (np.array(v) == R)).sum() / wt.sum() for kk, v in maps.items()}
        oa, k, ua, pa = s["RF"]
        t2.append([y, len(ref), oa, k, ua, pa])
        if src == "final":
            go = stats(matrix(gee_rf, ref)); gw = (wt * (F == R)).sum() / wt.sum()
            b_, c_, chi_ = mcnemar(ref, gee_rf, rf)
            gee_cmp.append((y, go[0], go[1], gw, oa, k, woa["RF"], b_, c_, chi_, p_value(chi_)))
            app = [f"# Error matrices {y}: final maps (26 inputs, reviewed v3 training points)", "",
                   "Rows = map class, columns = reference class (blind validation labels). Sample counts.", ""]
            for kk, v in maps.items():
                o_, k_, u_, p_ = s[kk]
                app += [f"## {kk}", "", "```", fmt(matrix(v, ref), u_, p_).rstrip(), "```", "",
                        f"OA {o_*100:.1f}%, kappa {k_:.2f}, area-weighted OA {woa[kk]*100:.1f}%.", ""]
            (ROOT / f"results/accuracy_final_{y}.md").write_text("\n".join(app), encoding="utf-8")
        row = [y, len(ref)] + [(s[c][0], s[c][1], woa[c]) for c in maps]
        for x, z in (("RF", "ML"), ("RF", "SVM"), ("ML", "SVM")):
            b, c, chi = mcnemar(ref, maps[x], maps[z]); row.append((x, z, b, c, chi, p_value(chi)))
        t3.append(row)
        # do the classifiers fail on the same points?
        R = np.array(ref); wrong = {kk: np.array(v) != R for kk, v in maps.items()}
        rf_wrong = wrong["RF"].sum()
        overlap.append((y, rf_wrong, (wrong["RF"] & wrong["ML"]).sum(), (wrong["RF"] & wrong["SVM"]).sum(),
                        (wrong["RF"] & wrong["ML"] & wrong["SVM"]).sum()))

    md = [f"# Tables 2 and 3 ({'final: 26 seasonal inputs, reviewed training points; ' if src == 'final' else ''}ML and SVM from {software})", "",
          f"Built by `scripts/tables.py --source {src}`. Validation: 250 stratified random points per year (50 per RF map class; "
          "2025 has 249 labelled). Rows of each error matrix are map classes, columns are reference classes.", ""]
    if src == "final":
        md += ["All three classifiers use the same 26 inputs (spring, summer and autumn composites plus Apr–Oct max and "
               "10th-percentile NDVI) and the same reviewed training points. RF: Python scikit-learn, 500 trees. "
               "ML and SVM: ArcGIS Pro (ENVI wasn't available).", ""]
    if src == "arcgis":
        md += ["**Provisional:** maximum likelihood and SVM were run in ArcGIS Pro because ENVI wasn't available. "
               "Rerun with `--source envi` once the ENVI maps exist.", ""]
    md += ["## Table 2. Random Forest classification accuracy, 2005, 2015 and 2025", "",
           "| Year | n | OA | Kappa | " + " | ".join(f"{c} UA / PA" for c in SHORT) + " |",
           "|---|---|---|---|" + "---|" * 5]
    for y, n, oa, k, ua, pa in t2:
        md.append(f"| {y} | {n} | {oa*100:.1f}% | {k:.2f} | " + " | ".join(f"{u*100:.0f} / {p*100:.0f}" for u, p in zip(ua, pa)) + " |")
    md += ["", "UA = user's accuracy (100 − commission error); PA = producer's accuracy (100 − omission error), in %. "
           f"Full error matrices are in `results/accuracy_{'final_' if src == 'final' else ''}<year>.md` (appendix).", "",
           "## Table 3. Random Forest vs maximum likelihood vs SVM, with McNemar's test", "",
           "| Year | RF OA (κ) [area-wt] | ML OA (κ) [area-wt] | SVM OA (κ) [area-wt] | RF vs ML: b / c, χ², p | RF vs SVM: b / c, χ², p | ML vs SVM: b / c, χ², p |",
           "|---|---|---|---|---|---|---|"]
    for row in t3:
        y, n, *rest = row
        accs, tests = rest[:3], rest[3:]
        cells = [f"{o*100:.1f}% ({k:.2f}) [{wo*100:.1f}%]" for o, k, wo in accs]
        cells += [f"{b} / {c}, {chi:.2f}, {'< 0.001' if p < 0.001 else f'{p:.3f}'}{' *' if chi > 3.84 else ''}" for _, _, b, c, chi, p in tests]
        md.append(f"| {y} | " + " | ".join(cells) + " |")
    md += ["", "b = first classifier right and second wrong; c = the reverse. χ² = (|b − c| − 1)² / (b + c), 1 df, with continuity correction "
           "(Foody 2004); χ² > 3.84 means p < 0.05 (marked *). All three classifiers use the same training points and are scored on the same validation points. "
           "OA and κ are from sample counts; [area-wt] weights each point by its RF map class's share of Milton, because the sample "
           "was drawn 50 per RF class, which over-samples RF's rare classes.", "",
           "## Do the classifiers fail on the same points?", "",
           "| Year | RF errors | also wrong in ML | also wrong in SVM | wrong in all three |", "|---|---|---|---|---|"]
    for y, w, wm, ws, wa in overlap:
        md.append(f"| {y} | {w} | {wm} ({wm/w*100:.0f}%) | {ws} ({ws/w*100:.0f}%) | {wa} ({wa/w*100:.0f}%) |")
    if gee_cmp:
        md += ["", "## Final RF vs the original GEE RF map (summer only, original training points)", "",
               "| Year | GEE RF OA (κ) [area-wt] | Final RF OA (κ) [area-wt] | McNemar b / c, χ², p |", "|---|---|---|---|"]
        for y, go, gk, gw, fo, fk, fw, b_, c_, chi_, p_ in gee_cmp:
            md.append(f"| {y} | {go*100:.1f}% ({gk:.2f}) [{gw*100:.1f}%] | {fo*100:.1f}% ({fk:.2f}) [{fw*100:.1f}%] | "
                      f"{b_} / {c_}, {chi_:.2f}, {'< 0.001' if p_ < 0.001 else f'{p_:.3f}'}{' *' if chi_ > 3.84 else ''} |")
        md += ["", "b = GEE right and final wrong; c = the reverse. Per-class UA/PA of the final maps are from sample counts; "
               "the sample was stratified on the GEE map, so treat them as indicative."]
    name = "tables.md" if src == "final" else f"tables_{src}.md"
    (ROOT / f"results/{name}").write_text("\n".join(md) + "\n", encoding="utf-8")

    with open(ROOT / "results/table2.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["year", "n", "OA", "kappa"] + [f"{c}_{m}" for c in NAMES for m in ("UA", "PA")])
        for y, n, oa, k, ua, pa in t2:
            w.writerow([y, n, round(oa * 100, 1), round(k, 2)] + [round(v * 100) for pair in zip(ua, pa) for v in pair])
    with open(ROOT / "results/table3.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["year", "software_ml_svm"] + [f"{c}_{m}" for c in ("RF", "ML", "SVM") for m in ("OA", "kappa", "OA_areawt")]
                   + [f"{x}_vs_{z}_{m}" for x, z in (("RF", "ML"), ("RF", "SVM"), ("ML", "SVM")) for m in ("b", "c", "chi2", "p")])
        for y, n, *rest in t3:
            w.writerow([y, software] + [v for o, k, wo in rest[:3] for v in (round(o * 100, 1), round(k, 2), round(wo * 100, 1))]
                       + [v for _, _, b, c, chi, p in rest[3:] for v in (b, c, round(chi, 2), round(p, 3))])
    print("\n".join(md))


if __name__ == "__main__":
    sys.exit(main())
