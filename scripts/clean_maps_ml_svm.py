"""Liu & Zhou (2004) Rule IV on the final ML and SVM maps (same rule as RF in clean_maps.py), plus change numbers for all three classifiers.

Usage: uv run --with rasterio --with numpy python scripts/clean_maps_ml_svm.py
Writes data/ml_clean/milton_ml_clean_<yr>.tif, data/svm_clean/milton_svm_clean_<yr>.tif and results/change_clean_classifiers.md.
"""
from pathlib import Path
import numpy as np, rasterio

ROOT = Path(__file__).resolve().parents[1]
YEARS = (2005, 2015, 2025)
KM2 = 0.0009  # one 30 m pixel
SRC = {"RF": "data/rf_final/milton_rf_final_{y}.tif",
       "ML": "data/arcgis_final/{y}/milton_ml_final_{y}.tif",
       "SVM": "data/arcgis_final/{y}/milton_svm_final_{y}.tif"}


def rule4(m):
    """A -> B -> A: the middle date is the error, so it takes A."""
    m = {y: v.copy() for y, v in m.items()}
    f = (m[2005] == m[2025]) & (m[2015] != m[2005]) & (m[2005] > 0)
    m[2015][f] = m[2005][f]
    return m


def change(m, a, b):
    return ((m[a] == 2) & (m[b] == 1)).sum() * KM2, ((m[a] == 1) & (m[b] > 1)).sum() * KM2


rows = []
for name, pat in SRC.items():
    raw, prof = {}, None
    for y in YEARS:
        with rasterio.open(ROOT / pat.format(y=y)) as s:
            raw[y] = s.read(1); prof = s.profile
    out = rule4(raw)
    if name != "RF":  # RF cleaned maps come from clean_maps.py
        d = ROOT / f"data/{name.lower()}_clean"; d.mkdir(exist_ok=True)
        for y in YEARS:
            with rasterio.open(d / f"milton_{name.lower()}_clean_{y}.tif", "w", **prof) as w:
                w.write(out[y], 1)
    u = [(out[y] == 1).sum() * KM2 for y in YEARS]
    a1, a2 = change(out, 2005, 2015)[0], change(out, 2015, 2025)[0]
    r1, r2 = change(raw, 2005, 2015)[0], change(raw, 2015, 2025)[0]
    rows.append(f"| {name} | {u[0]:.1f} / {u[1]:.1f} / {u[2]:.1f} | {u[2]/u[0]:.1f}x | {r1:.1f} -> {a1:.1f} | {r2:.1f} -> {a2:.1f} | {a2/a1:.1f}x |")

txt = ("# Rule IV on all three classifiers (final maps)\n\n"
       "Urban area in km2 for 2005 / 2015 / 2025 after Rule IV; agriculture -> urban in km2 as raw -> after Rule IV. "
       "ML and SVM were run in ArcGIS Pro. Accuracy of the cleaned ML and SVM maps was not re-scored.\n\n"
       "| Classifier | Urban km2 (05 / 15 / 25) | Urban growth | Ag -> urban 2005-15 | Ag -> urban 2015-25 | Speed-up after 2015 |\n|---|---|---|---|---|---|\n"
       + "\n".join(rows) + "\n")
(ROOT / "results/change_clean_classifiers.md").write_text(txt)
print(txt)
