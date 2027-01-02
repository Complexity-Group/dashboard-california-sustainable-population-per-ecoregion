# Source files

`scripts/build_data.py` reads the first four files to rebuild the dashboard's data. The first three are cut down to California from larger originals; nothing else in them was changed.

| File | What it is | Original and terms |
|---|---|---|
| `ecoregions_california.geojson.gz` | EPA Level III ecoregion boundaries around California. Coordinates are in the EPA's own projection, in metres, not longitude and latitude. | `ContinentalUsEcoregion3.rda`, from [tomroh/ecoregions](https://github.com/tomroh/ecoregions). MIT License, (c) 2021 Thomas Roh. Boundaries by the US EPA. |
| `land_cover_california.tif` | Land-cover classes around California | `gm_lc_v3_1_1.tif`, from [globalmaps/gm_lc_v3](https://github.com/globalmaps/gm_lc_v3). Required credit: "Global Land Cover by National Mapping Organizations: GLCNMO Version 3 (c) Geospatial Information Authority of Japan, Chiba University and Collaborating Organizations". |
| `cities_california.csv` | Populations of 1,242 California places | [GeoNames](https://www.geonames.org), CC BY 4.0, via `geonamescache` 3.0.2 |
| `us_states.json` | US state outlines, unchanged | `states-10m.json`, from [us-atlas](https://github.com/topojson/us-atlas) 3.0.1. ISC License, copyright 2013-2019 Michael Bostock. |
| `California_Biocapacity_1961-2026.xlsx` | The workbook behind the statewide capacity figures (see 2022 on its `Results` sheet) | Complexity Group, from version 2.16.1 of the [Ecological Footprint dashboard](https://github.com/Complexity-Group/dashboard-california-ecological-footprint). It uses factors from the National Footprint and Biocapacity Accounts, 2023 Edition, CC BY-SA 4.0. Its sources are listed on its last sheet. |

The full MIT and ISC license texts are in `NOTICES.txt`. The GPL v3 license of this repository does not cover these files.
