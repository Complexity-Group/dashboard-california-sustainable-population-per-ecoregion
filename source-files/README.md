# Source files

`scripts/build_data.py` reads the files below to rebuild the dashboard's data, except the workbook, whose 2022 figures are copied into the script. The boundaries, land cover and census files are cut down to California from larger originals.

| File | What it is | Original and terms |
|---|---|---|
| `ecoregions_california.geojson.gz` | EPA Level III ecoregion boundaries around California. Coordinates are in the EPA's own projection, in metres, not longitude and latitude. | `ContinentalUsEcoregion3.rda`, from [tomroh/ecoregions](https://github.com/tomroh/ecoregions). MIT License, (c) 2021 Thomas Roh. Boundaries by the US EPA. |
| `land_cover_california.tif` | Land cover around California in 2022, one cell every 300 metres, in the map's own equal-area projection (EPSG:5070) | US Geological Survey, [Annual National Land Cover Database](https://www.mrlc.gov/data-services-page), Collection 1.2, sampled through its web coverage service. US government data, public domain in the United States. |
| `block_groups_california.csv.gz` | 2020 census population and center of population of 25,557 block groups. Those without residents are left out. | US Census Bureau, [CenPop2020_Mean_BG06.txt](https://www2.census.gov/geo/docs/reference/cenpop2020/blkgrp/CenPop2020_Mean_BG06.txt). Public domain in the United States. |
| `counties_california.csv` | Population of the 58 counties in the 2020 census (the sum of their block groups) and in July 2025 | US Census Bureau, [co-est2025-alldata.csv](https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/counties/totals/co-est2025-alldata.csv). Public domain in the United States. |
| `us_states.json` | US state outlines, unchanged | `states-10m.json`, from [us-atlas](https://github.com/topojson/us-atlas) 3.0.1. ISC License, copyright 2013-2019 Michael Bostock. |
| `California_Biocapacity_1961-2026.xlsx` | The workbook behind the statewide capacity figures (see 2022 on its `Results` sheet) | Complexity Group, from version 2.16.1 of the [Ecological Footprint dashboard](https://github.com/Complexity-Group/dashboard-california-ecological-footprint). It uses factors from the National Footprint and Biocapacity Accounts, 2023 Edition, CC BY-SA 4.0. Its sources are listed on its last sheet. |

The full MIT and ISC license texts are in `NOTICES.txt`. The GPL v3 license of this repository does not cover these files.
