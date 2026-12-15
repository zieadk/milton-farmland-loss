"""Post-classification cleanup of the final RF maps: 3x3 majority filter, then a temporal urban rule.

Usage: uv run --with rasterio --with numpy --with scipy python scripts/clean_maps.py [rule4|rule4_backward|backward_nofilter|backward|forward|none]
  rule4 (default, used for the final results, Nov 23 night) = Liu & Zhou (2004) Rule IV only, on the unfiltered maps.
    Rule IV: a pixel that goes A -> B -> A (same class in 2005 and 2025) has the middle date set to A (one-off error in the middle map).
    Pixels that go urban -> other -> other are left as mapped (9.4 km2 of urban -> non-urban changes remain).
  rule4_backward (used Nov 23 evening) = Rule IV, then our own backward step (urban only if still urban in the next map).
  backward_nofilter (used Nov 21-23 before Liu & Zhou) = backward rule on the unfiltered maps.
  forward  = "once urban, always urban": urban in an earlier year stays urban later.
  backward = urban only if still urban in the next map (removes early false urban instead).
  none     = majority filter only.
Writes data/rf_clean/milton_rf_clean_<yr>.tif and prints validation OA per variant so the choice is evidence-based.
"""
import sys
from pathlib import Path
import numpy as np, rasterio
from scipy.ndimage import uniform_filter
sys.path.insert(0, str(Path(__file__).parent))
from accuracy import join, matrix, stats
from rasterio.warp import transform as warp

ROOT = Path(__file__).resolve().parents[1]
YEARS = (2005, 2015, 2025)


def majority(a):
    """3x3 majority: a pixel takes the most common class around it only if that class beats its own count."""
    counts = np.stack([uniform_filter((a == k).astype(np.float32), 3, mode="nearest") for k in range(1, 6)])
    best = counts.argmax(0) + 1
    own = np.take_along_axis(counts, np.clip(a, 1, 5)[None].astype(int) - 1, 0)[0]
    out = np.where(counts.max(0) > own + 1e-6, best, a).astype(np.uint8)
    out[a == 0] = 0
    return out


def temporal(m, rule):
    m = {y: v.copy() for y, v in m.items()}
    if rule == "forward":
        for y0, y1 in zip(YEARS, YEARS[1:]):
            m[y1][(m[y0] == 1) & (m[y1] > 0)] = 1
    elif rule == "backward":  # urban at y0 that is not urban at y1 takes its y1 class
        for y0, y1 in reversed(list(zip(YEARS, YEARS[1:]))):
            flip = (m[y0] == 1) & (m[y1] > 1)
            m[y0][flip] = m[y1][flip]
    return m


def rule4(m):
    """Liu & Zhou (2004) Rule IV: A -> B -> A means the middle date is the error, so it takes A."""
    m = {y: v.copy() for y, v in m.items()}
    f = (m[2005] == m[2025]) & (m[2015] != m[2005]) & (m[2005] > 0)
    m[2015][f] = m[2005][f]
    return m


def oa(m, prof):
    res = {}
    for y in YEARS:
        pts, _, _ = join(y)
        _, _, ref, _, lon, lat = map(list, zip(*pts))
        xs, ys = warp("EPSG:4326", prof.crs, lon, lat)
        r, c = rasterio.transform.rowcol(prof.transform, xs, ys)
        res[y] = stats(matrix(m[y][r, c], ref))[0] * 100
    return res


raw = {}
for y in YEARS:
    with rasterio.open(ROOT / f"data/rf_final/milton_rf_final_{y}.tif") as s:
        raw[y] = s.read(1); prof = s.profile; T = s
filt = {y: majority(a) for y, a in raw.items()}
for y0, y1 in zip(YEARS, YEARS[1:]):  # sanity: rule removes all urban reversals
    assert not ((temporal(filt, "forward")[y0] == 1) & (temporal(filt, "forward")[y1] > 1)).any()
variants = {"raw": raw, "filter": filt, "forward": temporal(filt, "forward"), "backward": temporal(filt, "backward"), "backward_nofilter": temporal(raw, "backward"), "rule4_backward": temporal(rule4(raw), "backward"), "rule4": rule4(raw)}
for k, m in variants.items():
    o = oa(m, T)
    rev = sum(((m[a] == 1) & (m[b] > 1)).sum() for a, b in zip(YEARS, YEARS[1:])) * 0.0009
    print(f"{k:17s} OA " + " ".join(f"{y}:{o[y]:.1f}%" for y in YEARS) + f" | urban km2 " +
          " ".join(f"{(m[y]==1).sum()*0.0009:.1f}" for y in YEARS) + f" | urban reversals {rev:.1f} km2")
rule = sys.argv[1] if len(sys.argv) > 1 else "rule4"
out = variants["filter" if rule == "none" else rule]  # forward|backward|backward_nofilter|rule4_backward|rule4
(ROOT / "data/rf_clean").mkdir(exist_ok=True)
for y in YEARS:
    with rasterio.open(ROOT / f"data/rf_clean/milton_rf_clean_{y}.tif", "w", **dict(prof, compress="lzw")) as w:
        w.write(out[y], 1)
print(f"wrote data/rf_clean/ with rule: {rule}")
