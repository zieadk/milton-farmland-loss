# Tables 2 and 3 (final: 26 seasonal inputs, reviewed training points; ML and SVM from ArcGIS Pro)

Built by `scripts/tables.py --source final`. Validation: 250 stratified random points per year (50 per RF map class; 2025 has 249 labelled). Rows of each error matrix are map classes, columns are reference classes.

All three classifiers use the same 26 inputs (spring, summer and autumn composites plus Apr–Oct max and 10th-percentile NDVI) and the same reviewed training points. RF: Python scikit-learn, 500 trees. ML and SVM: ArcGIS Pro (ENVI wasn't available).

## Table 2. Random Forest classification accuracy, 2005, 2015 and 2025

| Year | n | OA | Kappa | Urban UA / PA | Agriculture UA / PA | Forest UA / PA | Water UA / PA | Bare UA / PA |
|---|---|---|---|---|---|---|---|---|
| 2005 | 250 | 79.6% | 0.74 | 68 / 76 | 79 / 76 | 81 / 88 | 88 / 88 | 85 / 72 |
| 2015 | 250 | 72.8% | 0.65 | 77 / 75 | 68 / 70 | 80 / 72 | 84 / 88 | 35 / 41 |
| 2025 | 249 | 71.1% | 0.63 | 59 / 61 | 55 / 52 | 87 / 81 | 98 / 98 | 47 / 64 |

UA = user's accuracy (100 − commission error); PA = producer's accuracy (100 − omission error), in %. Full error matrices are in `results/accuracy_final_<year>.md` (appendix).

## Table 3. Random Forest vs maximum likelihood vs SVM, with McNemar's test

| Year | RF OA (κ) [area-wt] | ML OA (κ) [area-wt] | SVM OA (κ) [area-wt] | RF vs ML: b / c, χ², p | RF vs SVM: b / c, χ², p | ML vs SVM: b / c, χ², p |
|---|---|---|---|---|---|---|
| 2005 | 79.6% (0.74) [85.0%] | 74.4% (0.68) [82.6%] | 75.6% (0.69) [80.1%] | 29 / 16, 3.20, 0.074 | 19 / 9, 2.89, 0.089 | 21 / 24, 0.09, 0.766 |
| 2015 | 72.8% (0.65) [70.1%] | 69.2% (0.59) [62.6%] | 71.2% (0.63) [68.0%] | 26 / 17, 1.49, 0.222 | 16 / 12, 0.32, 0.571 | 24 / 29, 0.30, 0.583 |
| 2025 | 71.1% (0.63) [68.2%] | 73.9% (0.66) [69.0%] | 75.5% (0.68) [71.2%] | 13 / 20, 1.09, 0.296 | 6 / 17, 4.35, 0.037 * | 15 / 19, 0.26, 0.607 |

b = first classifier right and second wrong; c = the reverse. χ² = (|b − c| − 1)² / (b + c), 1 df, with continuity correction (Foody 2004); χ² > 3.84 means p < 0.05 (marked *). All three classifiers use the same training points and are scored on the same validation points. OA and κ are from sample counts; [area-wt] weights each point by its RF map class's share of Milton, because the sample was drawn 50 per RF class, which over-samples RF's rare classes.

## Do the classifiers fail on the same points?

| Year | RF errors | also wrong in ML | also wrong in SVM | wrong in all three |
|---|---|---|---|---|
| 2005 | 51 | 35 (69%) | 42 (82%) | 33 (65%) |
| 2015 | 68 | 51 (75%) | 56 (82%) | 44 (65%) |
| 2025 | 72 | 52 (72%) | 55 (76%) | 45 (62%) |

## Final RF vs the original GEE RF map (summer only, original training points)

| Year | GEE RF OA (κ) [area-wt] | Final RF OA (κ) [area-wt] | McNemar b / c, χ², p |
|---|---|---|---|
| 2005 | 78.8% (0.74) [85.0%] | 79.6% (0.74) [85.0%] | 14 / 16, 0.03, 0.855 |
| 2015 | 60.0% (0.50) [64.4%] | 72.8% (0.65) [70.1%] | 12 / 44, 17.16, < 0.001 * |
| 2025 | 64.7% (0.56) [66.0%] | 71.1% (0.63) [68.2%] | 6 / 22, 8.04, 0.005 * |

b = GEE right and final wrong; c = the reverse. Per-class UA/PA of the final maps are from sample counts; the sample was stratified on the GEE map, so treat them as indicative.
