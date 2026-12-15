# Farmland Loss to Urban Growth in Milton, Ontario, 2005–2025

How much farmland did one of the fastest-growing towns in the Greater Toronto Area lose, and how sure can we be? Landsat land cover maps show **43.5 km² of farmland becoming urban, 81% of it outside the Greenbelt**. Design-based area estimates then put the mapped areas in context: urban area in 2025 is **97 ± 23 km²**, not the 71 km² that counting pixels gives.

<p align="center">
  <img src="figures/fig_farmland_to_urban_map.png" width="820" alt="Map of Milton showing farmland converted to urban land in 2005 to 2015 and 2015 to 2025, mostly outside the hatched Greenbelt area">
</p>

## Data and study area

The Town of Milton (367 km², 66% inside the Ontario Greenbelt). Landsat 5, 7, 8 and 9 surface reflectance for 2005, 2015 and 2025, with 1,219 training points and 250 stratified random validation points per year. Sources are in [`data/README.md`](data/README.md).

## Methods

- **Classification.** Random Forest on 26 inputs (spring, summer and autumn composites plus season NDVI), five classes. Maximum likelihood and SVM used the same inputs and points.
- **Accuracy.** Error matrices, Cohen's kappa, and user's and producer's accuracy per class.
- **Comparing classifiers.** McNemar's test, because all three were scored on the same points, so their errors are paired.
- **Area.** Pixel counts inherit classification error. The stratified estimator of Olofsson et al. (2014) corrects the areas using the error matrix and gives 95% confidence intervals.
- **Change.** From–to comparison after a published consistency rule (Liu & Zhou 2004): a pixel that is urban, other, urban stays urban in 2015.

## Results

| | 2005 | 2015 | 2025 |
|---|---|---|---|
| Overall accuracy (kappa) | 79.6% (0.74) | 77.2% (0.70) | 71.1% (0.63) |
| Urban area, pixel count | 30.7 km² | 40.9 km² | 70.8 km² |
| **Urban area, error-adjusted, 95% CI** | **35.4 ± 17.0 km²** | **69.8 ± 23.5 km²** | **97.0 ± 22.7 km²** |

<p align="center">
  <img src="figures/fig_urban_area_ci.png" width="620" alt="Urban area in 2005, 2015 and 2025: pixel counts fall below the error-adjusted estimates and outside the 95% interval in 2015 and 2025">
</p>

- **Classifiers.** Random Forest and maximum likelihood did not differ significantly in any year. Of nine comparisons, only SVM against Random Forest in 2025 had p < 0.05 (p = 0.037), and it does not survive a Bonferroni correction.
- **Farmland.** 22% of 2005 farmland became urban: 38% of farmland outside the Greenbelt and 8% inside.
- **Did conversion speed up?** On the maps, yes: 1.3 to 3.0 km² per year. The error-adjusted areas do not confirm it. Their point estimates show urban growth slowing from 34 to 27 km² per decade, with wide intervals.

## Limitations

- We did not test the change in conversion rate for significance, and the farmland conversion figures are mapped areas without confidence intervals.
- Accuracy missed the 80% target in every year. In 2025, agriculture (user's accuracy 55%) and urban (59%) were often confused.
- **2015 reference labels were made by an AI model (Claude)** from 2013–2017 aerial photos, and 90 of 250 are marked unsure. Twelve 2005 labels were not strictly blind. Details: [`results/quality_checks.md`](results/quality_checks.md).
- With no map from before 2005, the Greenbelt pattern cannot be read as a causal effect.

## Background and references

- Olofsson et al. (2014), [Good practices for estimating area and assessing accuracy of land change](https://doi.org/10.1016/j.rse.2014.02.015)
- Foody (2002), [Status of land cover classification accuracy assessment](https://doi.org/10.1016/S0034-4257(01)00295-4), and Foody (2004), Thematic map comparison, *PE&RS* 70, 627–633
- Liu & Zhou (2004), Rule-based rationality evaluation of change detection, *IJRS* 25, 1037–1050
- Furberg & Ban (2012), Urban sprawl in the Greater Toronto Area, *Environmental Management* 50, 1068–1088
- Belgiu & Drăguţ (2016), [Random forest in remote sensing](https://doi.org/10.1016/j.isprsjprs.2016.01.011)

## Team and contributions

Ziead Kaddoura (group leader), Hamza Alkhatib, Muhammad Hasan, Zaahid Mohamedali, Muhammad Ridwanur Rahman and Suleyman Yusuf. GGR335 Remote Sensing Applications, University of Toronto Mississauga, Fall 2026.

**My contribution (Ziead Kaddoura):**
- Coordinated the project and the report.
- Reviewed the accuracy-assessment literature and used it to design the validation.
- Ran the maximum likelihood and SVM classifications in ArcGIS Pro.
- Built the error matrices, kappa, McNemar's tests and error-adjusted areas, and wrote those parts of the report.

Hamza Alkhatib planned the workflow and built the composites, Muhammad Hasan led the change analysis, and Zaahid, Ridwan, Muhammad and Hamza made the training and validation data. This is a cleaned snapshot of a private group repository. Claude (Anthropic) also helped write the code.

## Reproduce

With [uv](https://docs.astral.sh/uv/) installed, this rebuilds every number above from the committed maps and labels:

```bash
uv run --with rasterio --with scipy python scripts/clean_maps.py
uv run --with rasterio python scripts/tables.py
uv run --with rasterio python scripts/area_estimates.py
uv run --with rasterio python scripts/greenbelt_split.py
```

Rebuilding the maps from imagery is described in [`scripts/README.md`](scripts/README.md).
