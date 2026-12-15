"""Rule-based rationality check of the raw final RF maps (2005, 2015, 2025), after Liu & Zhou (2004, IJRS 25(5), 1037-1050).

Usage: uv run --with rasterio --with numpy python scripts/rationality_check.py
Reads data/rf_final/ (raw maps); changes nothing. Writes results/rationality_check.md.

Every pixel's three-date trajectory (a, b, c) is labelled, in Liu & Zhou's sequential rule order:
  t = number of class changes between consecutive dates (0..2).
  Rule I   t=0                                   -> correct
  Rule II  t=1, change not out of urban          -> correct
  Rule III t=1, urban -> other                   -> incorrect (reverse change)
  Rule IV  t=2, a == c (A -> B -> A)             -> correct (one-off error in the middle date)
  Rule V   t=2, a != c, no change out of urban   -> fuzzy (uncertain)
           t=2, a != c, a change out of urban    -> incorrect (reverse change, Rule III exclusion)
  Rule VI  needs t > 2; three dates give t <= 2, so it never applies here.
"""
import sys
from pathlib import Path
import numpy as np, rasterio
from rasterio.warp import transform as warp
sys.path.insert(0, str(Path(__file__).parent))
from accuracy import join

ROOT = Path(__file__).resolve().parents[1]
YEARS = (2005, 2015, 2025)
KM2 = 0.0009
NAMES = {1: "urban", 2: "agri", 3: "forest", 4: "water", 5: "bare"}
RULES = ["I", "II", "III", "IV", "V (fuzzy)", "V (reverse)"]


def rule(a, b, c):
    """Per-pixel rule index into RULES (-1 where any date is nodata)."""
    r = np.full(a.shape, -1, np.int8)
    ok = (a > 0) & (b > 0) & (c > 0)
    ab, bc = a != b, b != c
    t = ab.astype(int) + bc
    out_of_urban = ((a == 1) & ab) | ((b == 1) & bc)
    r[ok & (t == 0)] = 0
    r[ok & (t == 1) & ~out_of_urban] = 1
    r[ok & (t == 1) & out_of_urban] = 2
    r[ok & (t == 2) & (a == c)] = 3
    r[ok & (t == 2) & (a != c) & ~out_of_urban] = 4
    r[ok & (t == 2) & (a != c) & out_of_urban] = 5
    return r


def verdict(r):
    return np.select([np.isin(r, (0, 1, 3)), r == 4, np.isin(r, (2, 5))], [0, 1, 2], -1)  # 0 correct, 1 fuzzy, 2 incorrect


m = {}
for y in YEARS:
    with rasterio.open(ROOT / f"data/rf_final/milton_rf_final_{y}.tif") as s:
        m[y] = s.read(1); prof = s.profile
a, b, c = (m[y] for y in YEARS)
r = rule(a, b, c)
v = verdict(r)
n = int((r >= 0).sum())
L = ["# Rationality check of the raw final RF maps (Liu & Zhou 2004 rules)", "",
     "Script `scripts/rationality_check.py`. Raw maps in `data/rf_final/`, nothing edited. Pixel = 30 m (0.0009 km²). "
     "Rules from Liu & Zhou (2004), *International Journal of Remote Sensing* 25(5), 1037-1050, applied to each pixel's 2005-2015-2025 trajectory. "
     "Rule VI needs more than two changes, so it can't apply with three dates. Their method assesses accuracy; it does not edit the maps.", "",
     f"Valid pixels (all three dates classified): {n:,} = {n * KM2:.1f} km².", "",
     "## Result by rule", "", "| Rule | Verdict | Pixels | km² | % of valid |", "|---|---|---|---|---|"]
verd = ["correct", "correct", "incorrect", "correct", "fuzzy", "incorrect"]
for i, name in enumerate(RULES):
    k = int((r == i).sum())
    L.append(f"| {name} | {verd[i]} | {k:,} | {k * KM2:.1f} | {100 * k / n:.2f} |")
L += ["", "| Verdict | Pixels | km² | % of valid |", "|---|---|---|---|"]
for i, name in enumerate(["correct", "fuzzy", "incorrect"]):
    k = int((v == i).sum())
    L.append(f"| {name} | {k:,} | {k * KM2:.1f} | {100 * k / n:.2f} |")
chg = int(((r >= 1)).sum())
L += ["", f"Of the {chg:,} pixels that change at all ({chg * KM2:.1f} km²), "
      f"{100 * int((v == 2).sum()) / chg:.1f}% are incorrect and {100 * int((v == 1).sum()) / chg:.1f}% are fuzzy.", ""]

L += ["## Incorrect and fuzzy pixels by trajectory (top 12)", "", "| 2005 → 2015 → 2025 | Rule | km² |", "|---|---|---|"]
traj = (a.astype(int) * 100 + b * 10 + c)
bad = np.isin(r, (2, 4, 5))
vals, cnt = np.unique(traj[bad], return_counts=True)
for i in np.argsort(-cnt)[:12]:
    t = vals[i]; pa, pb, pc = t // 100, t // 10 % 10, t % 10
    ri = r[bad][traj[bad] == t][0]
    L.append(f"| {NAMES[pa]} → {NAMES[pb]} → {NAMES[pc]} | {RULES[ri]} | {cnt[i] * KM2:.2f} |")

L += ["", "## Do flagged pixels coincide with validation errors?", "",
      "Each year's raw map at the validation points, split by the verdict of the pixel's trajectory (same points and labels as Table 2; "
      "2015 labels are the Claude-made ones). Small samples, so indicative only.", "",
      "| Year | Verdict | Points | Correct | Map accuracy |", "|---|---|---|---|---|"]
for yi, y in enumerate(YEARS):
    pts, _, _ = join(y)
    _, mapc, ref, _, lon, lat = map(list, zip(*pts))
    xs, ys = warp("EPSG:4326", prof["crs"], lon, lat)
    rr, cc = rasterio.transform.rowcol(prof["transform"], xs, ys)
    pv = v[rr, cc]; mc = m[y][rr, cc]; ref = np.array(ref)
    for i, name in enumerate(["correct", "fuzzy", "incorrect"]):
        sel = pv == i
        if sel.sum():
            k = int((mc[sel] == ref[sel]).sum())
            L.append(f"| {y} | {name} | {int(sel.sum())} | {k} | {100 * k / sel.sum():.0f}% |")
    sel = pv == -1
    if sel.sum():
        L.append(f"| {y} | nodata | {int(sel.sum())} | | |")

rev = int((((a == 1) & (b > 1)) | ((b == 1) & (c > 1))).sum())
uxu = int(((a == 1) & (b > 1) & (c == 1)).sum())
xux = int(((a > 1) & (a == c) & (b == 1)).sum())
L += ["", "## Link to the cleanup rule", "",
      f"Urban → non-urban transitions in the raw maps: {rev * KM2:.1f} km². Rules III and V (reverse) flag {int((v == 2).sum()) * KM2:.1f} km² of it as incorrect. "
      f"The rest is Rule IV: urban → other → urban ({uxu * KM2:.1f} km²) and other → urban → other ({xux * KM2:.1f} km²), which Liu & Zhou accept as one-off errors in the middle date.",
      "", "The final cleanup (`scripts/clean_maps.py`, default `rule4`) applies Rule IV only: urban → other → urban keeps 2015 urban. "
      "The pixels flagged by Rules III and V stay as mapped, because the rules say they are errors but not which date is wrong."]
(ROOT / "results/rationality_check.md").write_text("\n".join(L) + "\n", encoding="utf-8")
print("\n".join(L))
