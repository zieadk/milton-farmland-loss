# Farmland Loss to Urban Growth in Milton, Ontario, 2005–2025

**[Interactive project page](https://zieadkaddoura.dev/projects/milton/)** · [zieadkaddoura.dev](https://zieadkaddoura.dev)

How much farmland did one of the fastest-growing towns in the Greater Toronto Area lose, and how sure can we be? Landsat land cover maps show **43.5 km² of farmland becoming urban, 81% of it outside the Greenbelt**. Design-based area estimates then put the mapped areas in context: urban area in 2025 is **97 ± 23 km²**, not the 71 km² that counting pixels gives.

<p align="center">
  <img src="figures/fig_farmland_to_urban_map.png" width="820" alt="Map of Milton showing farmland converted to urban land in 2005 to 2015 and 2015 to 2025, mostly outside the hatched Greenbelt area">
</p>

## Research

**Question.** How much Milton farmland became urban between 2005 and 2025, and where?

**The gap.** [Furberg & Ban (2012)](https://doi.org/10.1007/s00267-012-9944-0) mapped Greater Toronto's urban growth from satellite images, but only to 2005, the year the Greenbelt Plan took effect. This study extends the record by 20 years for one fast-growing town.

| What the literature shows | What it decided here |
|---|---|
| A map needs its accuracy measured before its changes mean anything ([Foody 2002](https://doi.org/10.1016/S0034-4257(01)00295-4)) | Error matrix, kappa and per-class accuracy for every year |
| Pixel counts are biased by map errors ([Olofsson et al. 2014](https://doi.org/10.1016/j.rse.2014.02.015)) | Stratified random sample, error-adjusted areas, 95% intervals |
| Maps scored on the same points are not independent (Foody 2004, *PE&RS* 70, 627–633) | McNemar's test between classifiers |
| Random Forest handles many correlated inputs well ([Belgiu & Drăguţ 2016](https://doi.org/10.1016/j.isprsjprs.2016.01.011)) | Main classifier, tested against maximum likelihood and SVM |
| Urban land rarely reverts (Liu & Zhou 2004, *IJRS* 25, 1037–1050) | Consistency rule applied before measuring change |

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

- **Accuracy.** Figures are for the final maps. The consistency rule raised 2015 from 72.8% (kappa 0.65) and left the other years unchanged.
- **Classifiers.** Random Forest and maximum likelihood did not differ significantly in any year. Of nine comparisons, only SVM against Random Forest in 2025 had p < 0.05 (p = 0.037), and it does not survive a Bonferroni correction.
- **Hypotheses.** On the maps, urban area more than doubled (2.3 times) and 87% of new urban land was farmland (both decades pooled), as expected. The third, that growth would slow after 2015, is not supported by the maps and not settled by the adjusted areas.
- **Farmland.** 22% of 2005 farmland became urban: 38% of farmland outside the Greenbelt and 8% inside.
- **Did conversion speed up?** On the maps, yes: 1.3 to 3.0 km² per year. The error-adjusted areas do not confirm it. Their point estimates show urban growth slowing from 34 to 27 km² per decade, with wide intervals.

## Limitations

- We did not test the change in conversion rate for significance, and the farmland conversion figures are mapped areas without confidence intervals.
- Accuracy missed the 80% target in every year. In 2025, agriculture (user's accuracy 55%) and urban (59%) were often confused.
- Validation points were placed by stratified random sampling. Group members labelled 2005 and 2025; an AI model (Claude) labelled 2015 from 2013–2017 aerial photos, with 90 of 250 marked unsure. Twelve 2005 labels were not strictly blind. Details: [`results/quality_checks.md`](results/quality_checks.md).
- With no map from before 2005, the Greenbelt pattern cannot be read as a causal effect.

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
