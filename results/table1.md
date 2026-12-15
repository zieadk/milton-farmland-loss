# Table 1. Landsat scenes used for each year

Landsat Collection 2 Level-2 surface reflectance (USGS; atmospherically corrected with LEDAPS for TM/ETM+ and LaSRC for OLI). Clouds, cloud shadow, cirrus and snow masked with the QA_PIXEL band. Full scene list: `results/table1_scenes.csv`.

| Year | Layer | Satellite / sensor | Scenes | Acquisition dates |
|---|---|---|---|---|
| 2005 | summer (Jun-Aug) | Landsat 5 TM | 7 | 2005-06-07 to 2005-08-26 |
| 2005 | spring (Apr-May) | Landsat 5 TM, Landsat 7 ETM+ | 13 | 2004-04-09 to 2006-05-17 (years 2004, 2005, 2006) |
| 2005 | autumn (Sep-Oct) | Landsat 5 TM, Landsat 7 ETM+ | 5 | 2005-09-03 to 2005-10-29 |
| 2005 | season NDVI (Apr-Oct) | Landsat 5 TM, Landsat 7 ETM+ | 28 | 2005-04-04 to 2005-10-29 |
| 2015 | summer (Jun-Aug) | Landsat 8 OLI | 6 | 2015-06-03 to 2015-08-22 |
| 2015 | spring (Apr-May) | Landsat 7 ETM+, Landsat 8 OLI | 13 | 2014-04-13 to 2016-05-28 (years 2014, 2015, 2016) |
| 2015 | autumn (Sep-Oct) | Landsat 7 ETM+, Landsat 8 OLI | 6 | 2015-09-07 to 2015-10-25 |
| 2015 | season NDVI (Apr-Oct) | Landsat 7 ETM+, Landsat 8 OLI | 23 | 2015-04-16 to 2015-10-25 |
| 2025 | summer (Jun-Aug) | Landsat 8 OLI, Landsat 9 OLI-2 | 10 | 2025-06-06 to 2025-08-25 |
| 2025 | spring (Apr-May) | Landsat 8 OLI, Landsat 9 OLI-2 | 2 | 2025-04-03 to 2025-04-27 |
| 2025 | autumn (Sep-Oct) | Landsat 8 OLI, Landsat 9 OLI-2 | 14 | 2024-09-07 to 2026-10-31 (years 2024, 2025, 2026) |
| 2025 | season NDVI (Apr-Oct) | Landsat 8 OLI, Landsat 9 OLI-2 | 18 | 2025-04-03 to 2025-10-28 |

Summer scenes: Google Earth Engine (WRS paths 017 and 018, row 030), from `data/scene_details.csv`, which also lists each scene's geometric RMSE (4.0–8.1 m). Spring, autumn and season-NDVI scenes: Microsoft Planetary Computer (WRS paths 017 and 018, row 030), < 70% scene cloud cover; spring and autumn keep scenes with at least 5% of Milton clear, and add the same months of the neighbouring years where a pixel had fewer than two clear looks. Landsat 7 ETM+ scenes after 2003 have SLC-off stripes; the median skips the gaps.

Check against the scene counts printed when the composites were built:

- 2005 ndvi: 28 scenes (logged 28)
- 2005 spring: 13 scenes (logged 13)
- 2005 autumn: 5 scenes (logged 5)
- 2015 ndvi: 23 scenes (logged 23)
- 2015 spring: 13 scenes (logged 13)
- 2015 autumn: 6 scenes (logged 6)
- 2025 ndvi: 18 scenes (logged 18)
- 2025 spring: 2 scenes (logged 2)
- 2025 autumn: 14 scenes (logged 14)
