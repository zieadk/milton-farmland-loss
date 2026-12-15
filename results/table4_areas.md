# Table 4. Mapped vs error-adjusted class areas (km²), and accuracy of the cleaned maps

Built by `scripts/area_estimates.py`. Error-adjusted areas use the stratified estimator of Olofsson et al. (2014): strata = GEE RF map classes (50 validation points each), weights = their mapped areas. ± is the 95% CI.

Final RF = `data/rf_final` (26 inputs, reviewed points). Cleaned = final RF with the temporal urban rule (`scripts/clean_maps.py`: Liu & Zhou (2004) Rule IV: a pixel that is urban, other, urban keeps urban in the middle map; nothing else is edited).

| Year | Class | Final RF map | Cleaned map | Error-adjusted estimate | Cleaned map inside 95% CI? |
|---|---|---|---|---|---|
| 2005 | urban | 30.7 | 30.7 | 35.4 ± 17.0 | yes |
| 2005 | agriculture | 197.4 | 197.4 | 200.6 ± 23.1 | yes |
| 2005 | forest | 130.6 | 130.6 | 120.8 ± 16.2 | yes |
| 2005 | water | 2.1 | 2.1 | 2.3 ± 0.9 | yes |
| 2005 | bare | 6.1 | 6.1 | 7.7 ± 2.2 | yes |
| 2015 | urban | 38.8 | 40.9 | 69.8 ± 23.5 | no |
| 2015 | agriculture | 192.4 | 188.4 | 125.7 ± 29.3 | no |
| 2015 | forest | 128.1 | 130.7 | 158.8 ± 27.0 | no |
| 2015 | water | 3.0 | 3.0 | 5.0 ± 4.9 | yes |
| 2015 | bare | 4.5 | 3.9 | 7.5 ± 8.1 | yes |
| 2025 | urban | 70.8 | 70.8 | 97.0 ± 22.7 | no |
| 2025 | agriculture | 150.8 | 150.8 | 106.6 ± 23.3 | no |
| 2025 | forest | 133.3 | 133.3 | 148.6 ± 19.2 | yes |
| 2025 | water | 4.1 | 4.1 | 4.7 ± 2.5 | yes |
| 2025 | bare | 7.8 | 7.8 | 10.0 ± 7.3 | yes |

## Accuracy of the cleaned maps (same 250 validation points)

| Year | n | OA | Kappa | Area-weighted OA |
|---|---|---|---|---|
| 2005 | 250 | 79.6% | 0.74 | 85.0% |
| 2015 | 250 | 77.2% | 0.70 | 73.4% |
| 2025 | 249 | 71.1% | 0.63 | 68.2% |
