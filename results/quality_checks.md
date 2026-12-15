# Quality checks and verification

Summary of the checks behind the results. Imagery chips are not included, because the air photo licences do not allow redistribution.

## 1. Training data review

- 170 training points flagged automatically:
  - bare points in fields;
  - urban points that later turned back to farmland;
  - edge or mixed pixels.
- Each one checked on high-resolution air photos (GTA 2005, GTA 2013 + SCOOP 2018, Esri Wayback May 2015, current Esri imagery).
- 44 points changed (18 relabelled, 16 deleted, 10 bare points added for 2015). 33 of the 44 were in 2015.
  - Final set: `data/training/v3/` (1,219 points: 387 / 271 / 561).
- New points kept at least 200 m from the validation points.

## 2. Classifier and input tests

- **Tuning:** RF and SVM tuned by 5-fold cross-validation on the training points only (`results/rf_tuning.md`, `results/svm_tuning.md`). No gain on the validation points, so the defaults were kept (RF 500 trees).
- **Seasonal inputs:** adding spring and autumn composites plus season max and 10th-percentile NDVI (26 inputs) raised OA significantly in 2015 and 2025 (McNemar; `results/season_test_v3.md`).
- **Three classifiers on identical inputs and points:** RF, maximum likelihood and SVM.
  - 8 of 9 McNemar comparisons are not significant. The exception is SVM > RF in 2025 (p = 0.037), which is not significant after Bonferroni.
  - The classifiers share 63–75% of their errors (`results/tables.md`), so the limit is the 30 m data, not the algorithm.

## 3. Post-classification urban rule

- Seven variants scored on the validation points (`scripts/clean_maps.py`): raw, 3×3 majority filter, filter + forward rule ("once urban, always urban"), filter + backward rule, backward rule alone, Rule IV + backward rule, and Rule IV alone.
- After the label recheck, variants without Rule IV are within about 1 point of raw OA, except the forward rule (−5 points in 2025). Rule IV raises 2015 OA from 72.8% to 77.2% (11 of 250 points).
- **Final rule: Liu & Zhou's Rule IV only.** Liu & Zhou (2004, *IJRS* 25(5), 1037–1050) treat conversion to urban as irreversible in urban-fringe areas and judge a trajectory by rules. Rule IV: urban → other → urban means the middle date is the error, so 2015 stays urban (fixes 6.8 km²). Nothing else is edited, so 9.4 km² of other urban → non-urban changes remain as mapped. We dropped our own backward step (trust the later map) because it has no published basis; it is kept in the script as the `rule4_backward` variant.
- It was chosen for its basis in the literature, not for accuracy. It scores 79.6 / 77.2 / 71.1%.
- `scripts/rationality_check.py` (`results/rationality_check.md`) applies their rules to the raw maps without editing them: 96.7% of pixels follow an expected trajectory, 0.8% are fuzzy and 2.6% (9.4 km²) are flagged incorrect.
- The acceleration is 2.26× on the raw maps and 2.31× with the rule, so the cleanup barely changes it.

## 4. Blind recheck of all validation labels

Relabelled from point ids and coordinates only (no map class, no old label), on imagery as close to each year as exists.
Labels were changed only where the recheck was sure.

| Year | Points | Imagery | Agreement with original | Fixed |
|---|---|---|---|---|
| 2005 | 250 | GTA 2005 orthophoto (Apr 2005, 20 cm) | 79% (89% where sure) | 19 |
| 2015 | 91 marked unsure | Wayback captures Oct 2014–May 2015; GTA 2013 vs SCOOP 2018 | 73% | 1 |
| 2025 | 250 | Oakville orthophoto Apr 2023 (10 cm), 8 pts Apr 2025 | 87% (98% where sure) | 4 |

- Effect on cleaned-map OA: 78.4 / 71.2 / 71.5% → **80.0 / 71.6 / 71.1%** (kappa 0.75 / 0.63 / 0.63) with the backward step alone, then **79.6 / 77.2 / 71.1%** (kappa 0.74 / 0.70 / 0.63) with the final Rule IV only (raw RF: 79.6 / 72.8 / 71.1%).
- Inter-labeller agreement (79–87%) is itself a useful number for the limitations: reference labels from 30 cm imagery for 30 m pixels are uncertain at edges.

## 5. Limitations

- **2015 reference labels:**
  - Made from aerial imagery by an AI model (Claude), replacing a first set in which the group found errors.
  - 154 of the 250 were labelled from 2013/2017 imagery bracketing 2015, because no 2015 orthophoto is served for Halton.
  - 90 remain marked unsure.
- **2005 labels:** 12 points were relabelled after their map class had been seen, so they are not strictly blind.
- **2025 reference imagery:** the newest is from April 2023, two years before the 2025 maps, so recent construction may be missed.
- **Validation sample:** it was stratified on the original GEE map. Area-weighted OA and the Olofsson areas use those strata.
- **Error-adjusted areas vs the speed-up:**
  - Error-adjusted urban: 35.4 ± 17.0 / 69.8 ± 23.5 / 97.0 ± 22.7 km². The maps under-count urban, so the farmland loss is conservative.
  - These estimates are too uncertain to confirm or reject the post-2015 speed-up on their own.
- **Classifiers:** ML and SVM ran in ArcGIS Pro, not ENVI.
- **2025 spring composite:** built from only 2 scenes.
