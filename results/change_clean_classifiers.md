# Rule IV on all three classifiers (final maps)

Urban area in km2 for 2005 / 2015 / 2025 after Rule IV; agriculture -> urban in km2 as raw -> after Rule IV. ML and SVM were run in ArcGIS Pro. Accuracy of the cleaned ML and SVM maps was not re-scored.

| Classifier | Urban km2 (05 / 15 / 25) | Urban growth | Ag -> urban 2005-15 | Ag -> urban 2015-25 | Speed-up after 2015 |
|---|---|---|---|---|---|
| RF | 30.7 / 40.9 / 70.8 | 2.3x | 14.9 -> 13.0 | 33.8 -> 30.0 | 2.3x |
| ML | 32.1 / 41.2 / 75.7 | 2.4x | 10.9 -> 10.4 | 42.7 -> 34.6 | 3.3x |
| SVM | 42.6 / 42.1 / 58.8 | 1.4x | 12.5 -> 10.8 | 19.4 -> 16.6 | 1.5x |
