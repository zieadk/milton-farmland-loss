"""Accuracy assessment (Member 5): error matrix, OA, kappa, UA/PA, Olofsson et al. (2014) area estimates,
and McNemar's test when a second classifier's map is given.

Usage:  uv run --with rasterio --with numpy python scripts/accuracy.py 2005 [--ml data/envi/2005/milton_ml_2005.tif] [--svm data/envi/2005/milton_svm_2005.tif]
Validation labels are joined to the map-class file by coordinates (labellers' point IDs are not reliable).
"""
import argparse, csv, re, sys
from pathlib import Path
import numpy as np, rasterio
from rasterio.warp import transform as warp

ROOT = Path(__file__).resolve().parents[1]
V = ROOT / "data/validation"
NAMES = ["urban", "agriculture", "forest", "water", "bare"]
NAME2CODE = {n: i + 1 for i, n in enumerate(NAMES)} | {n[0]: i + 1 for i, n in enumerate(NAMES)}


def read_with_class(year):
    """GEE export: point_id, map class ('classification'), lon/lat."""
    txt = (V / f"with_class/validation_{year}_with_class.kml").read_text(encoding="utf-8")
    out = []
    for pm in re.findall(r"<Placemark>(.*?)</Placemark>", txt, re.S):
        pid = int(re.search(r"name='point_id'>\s*<value>(\d+)", pm).group(1))
        cls = int(re.search(r"name='classification'>\s*<value>(\d+)", pm).group(1))
        lon, lat = map(float, re.search(r"<coordinates>\s*([-\d.]+),([-\d.]+)", pm).groups())
        out.append((pid, cls, lon, lat))
    return out


def read_labels(year):
    """Labeller CSVs differ by person; normalise to (lon, lat, ref_class, unsure)."""
    rows = list(csv.DictReader(open(V / f"validation_{year}_labels.csv", encoding="utf-8-sig")))
    out = []
    for r in rows:
        k = {c.lower(): v for c, v in r.items()}
        lon = float(k.get("lon") or k.get("longitude"))
        lat = float(k.get("lat") or k.get("latitude"))
        ref = (k.get("ref_class") or k.get("reference class") or "").strip()
        if not ref:
            name = (k.get("ref_name") or k.get("name (landuse label)") or "").strip().lower()
            ref = NAME2CODE.get(name, "")
        unsure = str(k.get("unsure", "0")).strip() in ("1", "true", "yes")
        out.append((lon, lat, int(ref) if str(ref).strip() else None, unsure))
    return out


def join(year, tol_deg=1e-5):
    mc = read_with_class(year)
    lab = read_labels(year)
    pts, missing = [], 0
    L = np.array([(a, b) for a, b, *_ in lab])
    for pid, cls, lon, lat in mc:
        d = np.hypot(L[:, 0] - lon, L[:, 1] - lat)
        i = int(d.argmin())
        if d[i] > tol_deg or lab[i][2] is None:
            missing += 1
            continue
        pts.append((pid, cls, lab[i][2], lab[i][3], lon, lat))
    return pts, missing, len(mc)


def matrix(mapc, ref):
    m = np.zeros((5, 5), int)
    for a, b in zip(mapc, ref):
        m[a - 1, b - 1] += 1
    return m


def stats(m):
    n = m.sum(); oa = np.trace(m) / n
    pe = (m.sum(1) * m.sum(0)).sum() / n**2
    ua = np.diag(m) / np.maximum(m.sum(1), 1); pa = np.diag(m) / np.maximum(m.sum(0), 1)
    return oa, (oa - pe) / (1 - pe), ua, pa


def olofsson(m, map_km2):
    """Stratified estimator (Olofsson et al. 2014): area-weighted OA, UA, PA and class areas with 95% CI."""
    W = map_km2 / map_km2.sum(); n_i = m.sum(1)
    p = W[:, None] * m / n_i[:, None]
    area = p.sum(0) * map_km2.sum()
    se = np.sqrt(((W[:, None] ** 2) * (m / n_i[:, None]) * (1 - m / n_i[:, None]) / (n_i[:, None] - 1)).sum(0)) * map_km2.sum()
    oa = np.trace(p); ua = np.diag(p) / p.sum(1); pa = np.diag(p) / p.sum(0)
    return oa, ua, pa, area, 1.96 * se


def mcnemar(ref, a, b):
    ra, rb = np.array(a) == np.array(ref), np.array(b) == np.array(ref)
    b_, c_ = int((ra & ~rb).sum()), int((~ra & rb).sum())
    chi = (abs(b_ - c_) - 1) ** 2 / (b_ + c_) if b_ + c_ else 0.0
    return b_, c_, chi


def fmt(m, ua, pa):
    w = "Map \\ Ref".ljust(13) + "".join(n[:6].rjust(7) for n in NAMES) + "  total    UA\n"
    for i, n in enumerate(NAMES):
        w += n.ljust(13) + "".join(str(v).rjust(7) for v in m[i]) + f"{m[i].sum():7d}{ua[i]*100:6.0f}%\n"
    w += "total".ljust(13) + "".join(str(v).rjust(7) for v in m.sum(0)) + f"{m.sum():7d}\n"
    w += "PA".ljust(13) + "".join(f"{v*100:6.0f}%" for v in pa) + "\n"
    return w


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("year", type=int); ap.add_argument("--ml"); ap.add_argument("--svm")
    ap.add_argument("--rf", default=None); a = ap.parse_args()
    y = a.year
    rf_path = a.rf or ROOT / f"data/rf/milton_rf_{y}.tif"
    pts, missing, total = join(y)
    pid, mapc, ref, unsure, lon, lat = map(list, zip(*pts))
    with rasterio.open(rf_path) as r:
        arr = r.read(1); xs, ys = warp("EPSG:4326", r.crs, lon, lat)
        rf_check = [v[0] for v in r.sample(zip(xs, ys))]
    agree = np.mean(np.array(rf_check) == np.array(mapc))
    map_km2 = np.array([(arr == k).sum() * 0.0009 for k in range(1, 6)])
    m = matrix(mapc, ref); oa, kappa, ua, pa = stats(m)
    aoa, aua, apa, area, ci = olofsson(m, map_km2)
    out = [f"# Accuracy {y}: Random Forest", "",
           f"Points: {len(pts)} labelled of {total} ({missing} unlabelled/unmatched), {sum(unsure)} marked unsure.",
           f"Check: map class in the GEE export matches milton_rf_{y}.tif at {agree*100:.1f}% of points.", "",
           "```", fmt(m, ua, pa).rstrip(), "```", "",
           f"Overall accuracy {oa*100:.1f}%, kappa {kappa:.2f} (sample counts).",
           f"Area-weighted (Olofsson): OA {aoa*100:.1f}%.", "",
           "| Class | Map area km² | Estimated area km² (95% CI) | UA (area-wt) | PA (area-wt) |", "|---|---|---|---|---|"]
    for i, n in enumerate(NAMES):
        out.append(f"| {n} | {map_km2[i]:.1f} | {area[i]:.1f} ± {ci[i]:.1f} | {aua[i]*100:.0f}% | {apa[i]*100:.0f}% |")
    other = {}
    for label, path in (("Maximum likelihood", a.ml), ("Support vector machine", a.svm)):
        if not path:
            continue
        with rasterio.open(path) as r:
            xs, ys = warp("EPSG:4326", r.crs, lon, lat); c = [int(v[0]) for v in r.sample(zip(xs, ys))]
        other[label] = c
        m2 = matrix(c, ref); oa2, k2, ua2, pa2 = stats(m2)
        b_, c_, chi = mcnemar(ref, mapc, c)
        out += ["", f"## {label} ({Path(path).name})", "", "```", fmt(m2, ua2, pa2).rstrip(), "```", "",
                f"Overall accuracy {oa2*100:.1f}%, kappa {k2:.2f}.", "",
                f"McNemar vs RF: RF right / other wrong b = {b_}, other right / RF wrong c = {c_}, "
                f"chi² = {chi:.2f} ({'significant' if chi > 3.84 else 'not significant'} at p < 0.05)."]
    if len(other) == 2:
        b_, c_, chi = mcnemar(ref, *other.values())
        out += ["", f"McNemar ML vs SVM: ML right / SVM wrong b = {b_}, SVM right / ML wrong c = {c_}, "
                f"chi² = {chi:.2f} ({'significant' if chi > 3.84 else 'not significant'} at p < 0.05)."]
    txt = "\n".join(out) + "\n"
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / f"results/accuracy_{y}.md").write_text(txt, encoding="utf-8")
    print(txt)


if __name__ == "__main__":
    sys.exit(main())
