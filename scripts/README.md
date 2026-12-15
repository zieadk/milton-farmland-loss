# Scripts

Run from the repository root with [uv](https://docs.astral.sh/uv/). Each script's docstring gives its command.

**From the committed maps and labels (no download needed):**

| Order | Script | Output |
|---|---|---|
| 1 | `clean_maps.py` | Applies Liu & Zhou's Rule IV to the Random Forest maps, writes `data/rf_clean/` |
| 2 | `tables.py` | Error matrices, overall accuracy, kappa, user's and producer's accuracy, McNemar's tests |
| 3 | `area_estimates.py` | Error-adjusted class areas with 95% confidence intervals |
| 4 | `greenbelt_split.py` | Farmland conversion inside and outside the Greenbelt |
| 5 | `figures.py`, `area_ci_figure.py`, `workflow_figure.py` | Figures |
| | `clean_maps_ml_svm.py`, `rationality_check.py` | Same rule on the other classifiers; trajectory check |

`accuracy.py` holds the shared accuracy functions (error matrix, kappa, McNemar, Olofsson estimator).

**From satellite imagery:** `season_composites.py`, `greenest_pixel.py` and `table1_scenes.py` read Landsat from Microsoft Planetary Computer. `final_rf.py`, `rf_tuning.py`, `svm_tuning.py`, `season_test.py` and `study_area_map.py` also need the summer composites, which were made in Google Earth Engine and are too large to include (see [`data/README.md`](../data/README.md)). `arcgis_classify.py` needs ArcGIS Pro with Spatial Analyst.
