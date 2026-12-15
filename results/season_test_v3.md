# Season NDVI bands: do they help?

RF = 100 trees, sqrt features (GEE defaults), mean of 5 seeds; SVM = RBF, C 100, gamma 0.125. Same training points. Validation points used once. OA shown as sample / area-weighted.

| Year | Inputs | RF OA | RF κ | SVM OA | SVM κ | RF urban UA/PA | RF ag UA/PA | RF bare UA/PA |
|---|---|---|---|---|---|---|---|---|
| 2005 | 8 bands | 75.4 / 84.3 | 0.69 | 74.4 / 82.1 | 0.68 | 54/75 | 87/62 | 69/71 |
| 2005 | 8 bands + season max/p10 NDVI | 75.4 / 82.9 | 0.69 | 70.4 / 67.6 | 0.63 | 52/66 | 87/66 | 72/75 |
| 2005 | summer + spring + autumn (24) | 72.3 / 83.0 | 0.65 | 68.8 / 78.7 | 0.61 | 50/75 | 81/64 | 71/54 |
| 2005 | all: 3 seasons + season NDVI (26) | 73.1 / 81.8 | 0.66 | 68.0 / 77.5 | 0.60 | 50/75 | 84/63 | 73/59 |
| 2015 | 8 bands | 68.1 / 66.3 | 0.59 | 72.4 / 70.8 | 0.65 | 70/69 | 60/58 | 20/29 |
| 2015 | 8 bands + season max/p10 NDVI | 70.9 / 66.9 | 0.62 | 73.6 / 71.3 | 0.66 | 73/76 | 66/66 | 20/26 |
| 2015 | summer + spring + autumn (24) | 70.2 / 68.5 | 0.61 | 72.4 / 68.6 | 0.64 | 69/71 | 67/68 | 21/19 |
| 2015 | all: 3 seasons + season NDVI (26) | 71.5 / 69.7 | 0.63 | 72.8 / 68.7 | 0.65 | 72/76 | 67/69 | 27/26 |
| 2025 | 8 bands | 66.4 / 65.2 | 0.58 | 68.7 / 65.2 | 0.60 | 64/53 | 47/45 | 25/62 |
| 2025 | 8 bands + season max/p10 NDVI | 69.6 / 66.1 | 0.61 | 69.1 / 66.0 | 0.60 | 58/59 | 52/52 | 45/64 |
| 2025 | summer + spring + autumn (24) | 70.0 / 67.6 | 0.61 | 75.1 / 71.6 | 0.68 | 56/64 | 53/46 | 47/54 |
| 2025 | all: 3 seasons + season NDVI (26) | 72.1 / 68.8 | 0.64 | 77.9 / 73.1 | 0.72 | 60/64 | 57/56 | 53/54 |

## Map areas and McNemar (seed 0)

- 2005 RF all-inputs map areas km² (urban/ag/forest/water/bare): [30.8, 195.7, 131.4, 2.0, 4.6]; GEE RF: [21.7, 199.5, 137.2, 2.4, 6.1]
- 2005 RF McNemar 8 bands vs 8 bands + season max/p10 NDVI: b = 8, c = 9, χ² = 0.00
- 2005 SVM McNemar 8 bands vs 8 bands + season max/p10 NDVI: b = 19, c = 9, χ² = 2.89
- 2005 RF McNemar 8 bands vs summer + spring + autumn (24): b = 21, c = 15, χ² = 0.69
- 2005 SVM McNemar 8 bands vs summer + spring + autumn (24): b = 33, c = 19, χ² = 3.25
- 2005 RF McNemar 8 bands vs all: 3 seasons + season NDVI (26): b = 21, c = 14, χ² = 1.03
- 2005 SVM McNemar 8 bands vs all: 3 seasons + season NDVI (26): b = 33, c = 17, χ² = 4.50 (significant)
- 2015 RF all-inputs map areas km² (urban/ag/forest/water/bare): [39.0, 194.0, 126.5, 3.0, 2.8]; GEE RF: [36.3, 195.9, 124.1, 3.1, 7.5]
- 2015 RF McNemar 8 bands vs 8 bands + season max/p10 NDVI: b = 10, c = 15, χ² = 0.64
- 2015 SVM McNemar 8 bands vs 8 bands + season max/p10 NDVI: b = 10, c = 13, χ² = 0.17
- 2015 RF McNemar 8 bands vs summer + spring + autumn (24): b = 21, c = 19, χ² = 0.03
- 2015 SVM McNemar 8 bands vs summer + spring + autumn (24): b = 11, c = 11, χ² = 0.05
- 2015 RF McNemar 8 bands vs all: 3 seasons + season NDVI (26): b = 14, c = 21, χ² = 1.03
- 2015 SVM McNemar 8 bands vs all: 3 seasons + season NDVI (26): b = 10, c = 11, χ² = 0.00
- 2025 RF all-inputs map areas km² (urban/ag/forest/water/bare): [69.8, 150.9, 134.4, 4.1, 7.3]; GEE RF: [62.5, 150.5, 128.9, 3.5, 21.5]
- 2025 RF McNemar 8 bands vs 8 bands + season max/p10 NDVI: b = 3, c = 8, χ² = 1.45
- 2025 SVM McNemar 8 bands vs 8 bands + season max/p10 NDVI: b = 5, c = 6, χ² = 0.00
- 2025 RF McNemar 8 bands vs summer + spring + autumn (24): b = 5, c = 10, χ² = 1.07
- 2025 SVM McNemar 8 bands vs summer + spring + autumn (24): b = 8, c = 24, χ² = 7.03 (significant)
- 2025 RF McNemar 8 bands vs all: 3 seasons + season NDVI (26): b = 3, c = 16, χ² = 7.58 (significant)
- 2025 SVM McNemar 8 bands vs all: 3 seasons + season NDVI (26): b = 7, c = 30, χ² = 13.08 (significant)
