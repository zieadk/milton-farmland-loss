# Random Forest: settings and inputs

Local sklearn RF on the same composites and final training points. Settings picked by 5-fold CV on training points only; validation points (blind labels) used once to score. Sample = share of points correct; area-wt = weighted by GEE-RF stratum area.

## 2005 (391 training points, 250 validation points)

| Variant | CV acc. (training) | Settings | Val. OA sample | Val. OA area-wt | Kappa | Urban UA/PA | Ag UA/PA | Bare UA/PA |
|---|---|---|---|---|---|---|---|---|
| GEE RF (the map we report) | - | 100 trees, GEE defaults | 76.0% | 86.3% | 0.70 | 62/82 | 94/57 | 66/80 |
| A baseline replica | 88.2% | 100 trees, 3 feat/split, leaf 1, no weights | 74.0% | 80.2% | 0.67 | 50/71 | 83/59 | 71/73 |
| B tuned settings | 88.8% | 100 trees, 3 feat/split, leaf 1, balanced weights | 72.4% | 79.1% | 0.65 | 49/71 | 90/56 | 63/76 |
| C + 3x3 mean/std | 91.8% | 300 trees, 2 feat/split, leaf 1, no weights | 75.6% | 81.6% | 0.69 | 50/92 | 92/59 | 76/63 |
| D 3x3 blocks | 90.3% | 100 trees, 2 feat/split, leaf 3, no weights | 77.6% | 84.7% | 0.72 | 58/84 | 93/66 | 78/76 |
| E 3x3 mean/std + blocks | 94.0% | 300 trees, 8 feat/split, leaf 1, no weights | 74.8% | 81.1% | 0.68 | 54/82 | 86/62 | 74/68 |

## 2015 (268 training points, 250 validation points)

| Variant | CV acc. (training) | Settings | Val. OA sample | Val. OA area-wt | Kappa | Urban UA/PA | Ag UA/PA | Bare UA/PA |
|---|---|---|---|---|---|---|---|---|
| GEE RF (the map we report) | - | 100 trees, GEE defaults | 59.6% | 63.7% | 0.49 | 66/58 | 52/35 | 14/41 |
| A baseline replica | 81.0% | 100 trees, 3 feat/split, leaf 1, no weights | 64.4% | 64.4% | 0.55 | 68/68 | 57/46 | 15/29 |
| B tuned settings | 82.1% | 100 trees, 2 feat/split, leaf 1, no weights | 62.4% | 63.0% | 0.53 | 70/68 | 51/38 | 16/41 |
| C + 3x3 mean/std | 87.4% | 100 trees, 8 feat/split, leaf 3, balanced weights | 64.4% | 66.3% | 0.55 | 64/72 | 57/46 | 13/24 |
| D 3x3 blocks | 85.5% | 300 trees, 2 feat/split, leaf 3, balanced weights | 65.2% | 62.7% | 0.56 | 63/77 | 57/43 | 20/29 |
| E 3x3 mean/std + blocks | 88.3% | 300 trees, 2 feat/split, leaf 1, balanced weights | 66.8% | 66.3% | 0.58 | 67/77 | 61/53 | 19/29 |

## 2025 (566 training points, 249 validation points)

| Variant | CV acc. (training) | Settings | Val. OA sample | Val. OA area-wt | Kappa | Urban UA/PA | Ag UA/PA | Bare UA/PA |
|---|---|---|---|---|---|---|---|---|
| GEE RF (the map we report) | - | 100 trees, GEE defaults | 65.5% | 66.9% | 0.57 | 60/45 | 54/47 | 22/65 |
| A baseline replica | 93.3% | 100 trees, 3 feat/split, leaf 1, no weights | 65.1% | 63.4% | 0.56 | 61/52 | 46/43 | 24/59 |
| B tuned settings | 94.0% | 100 trees, 8 feat/split, leaf 1, no weights | 66.3% | 63.6% | 0.57 | 59/58 | 47/45 | 28/53 |
| C + 3x3 mean/std | 93.8% | 300 trees, 5 feat/split, leaf 1, no weights | 64.7% | 61.7% | 0.55 | 55/61 | 43/45 | 36/53 |
| D 3x3 blocks | 93.7% | 300 trees, 2 feat/split, leaf 1, balanced weights | 65.9% | 62.6% | 0.57 | 66/62 | 46/41 | 24/53 |
| E 3x3 mean/std + blocks | 95.0% | 100 trees, 2 feat/split, leaf 1, no weights | 63.5% | 59.2% | 0.54 | 63/56 | 43/45 | 23/53 |

## Summary: validation OA (sample / area-weighted)

| Variant | 2005 | 2015 | 2025 |
|---|---|---|---|
| GEE RF (the map we report) | 76.0 / 86.3 | 59.6 / 63.7 | 65.5 / 66.9 |
| A baseline replica | 74.0 / 80.2 | 64.4 / 64.4 | 65.1 / 63.4 |
| B tuned settings | 72.4 / 79.1 | 62.4 / 63.0 | 66.3 / 63.6 |
| C + 3x3 mean/std | 75.6 / 81.6 | 64.4 / 66.3 | 64.7 / 61.7 |
| D 3x3 blocks | 77.6 / 84.7 | 65.2 / 62.7 | 65.9 / 62.6 |
| E 3x3 mean/std + blocks | 74.8 / 81.1 | 66.8 / 66.3 | 63.5 / 59.2 |
