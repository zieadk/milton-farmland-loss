# Data

Raw imagery is not stored here. What is included is small and derived: the classified maps, the training points and the validation labels.

## Sources

| Data | Used for | Source |
|---|---|---|
| Landsat 5, 7, 8 and 9 Collection 2 Level-2 surface reflectance (paths 017 and 018, row 030) | Classifier inputs | [USGS](https://www.usgs.gov/landsat-missions/landsat-collection-2), through [Google Earth Engine](https://developers.google.com/earth-engine/datasets/catalog/landsat) (summer) and [Microsoft Planetary Computer](https://planetarycomputer.microsoft.com/dataset/landsat-c2-l2) (spring, autumn, season NDVI) |
| Greenbelt outer boundary, clipped here to Milton | Inside/outside split | [Ontario GeoHub](https://geohub.lio.gov.on.ca/) |
| Milton census subdivision, 2021 | Study area | [Statistics Canada](https://www12.statcan.gc.ca/census-recensement/2021/geo/sip-pis/boundary-limites/index2021-eng.cfm) |
| Aerial photographs | Checking training points, labelling validation points | Scholars GeoPortal and Esri (not redistributable, not included) |

Every scene used is listed in [`results/table1_scenes.csv`](../results/table1_scenes.csv). The summer composites are June–August per-pixel medians after QA_PIXEL masking: bands blue, green, red, NIR, SWIR1, SWIR2, plus NDVI and NDBI.

Contains information licensed under the Open Government Licence – Ontario and the Statistics Canada Open Licence.

## Folders

| Folder | Contents |
|---|---|
| `rf_final/` | Random Forest maps, 26 inputs, 500 trees |
| `rf_clean/` | The same maps after Liu & Zhou's (2004) Rule IV. Used for the change results |
| `arcgis_final/` | Maximum likelihood and SVM maps from the same inputs and points |
| `rf/` | First, summer-only Random Forest maps. Their classes are the strata of the validation sample |
| `training/v3/` | Reviewed training points |
| `validation/` | Blind reference labels, and the map class at each point (`with_class/`) |

Class codes: 1 urban, 2 agriculture, 3 forest, 4 water, 5 bare, 0 outside Milton.

**Who labelled the validation points.** Group members labelled 2005 and 2025. The 2015 labels were made from aerial imagery by an AI model (Claude), after errors were found in a first set. The `labeller` column records this.
