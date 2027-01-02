# How Many People Could Each California Ecoregion Support?

**Live dashboard:** https://www.complexitygroup.org/dashboard-california-sustainable-population-per-ecoregion/

An interactive estimate of how many people each of California's 13 EPA Level III ecoregions could support on its own land and waters, today and in each decade since the 1960s. Two sliders set the assumptions: the share reserved for nature, and the living standard (ecological footprint per person).

It is a static site in plain HTML, CSS, and JavaScript, with no build step and no outside libraries. Open `index.html` in a browser to run it locally.

## Publish on GitHub Pages

1. Create a new repository on GitHub.
2. Upload the contents of this folder so that `index.html` sits at the top level.
3. Go to **Settings > Pages**. Under **Build and deployment**, choose **Deploy from a branch**, then `main` and `/ (root)`, and save.
4. After a minute or two the site is at `https://YOUR-USERNAME.github.io/YOUR-REPOSITORY/`.

## Files

| Path | What it is |
|---|---|
| `index.html` | Page text and layout |
| `styles.css` | Styles, with the Newsreader and Manrope typefaces built in ([SIL Open Font License 1.1](https://openfontlicense.org)) |
| `app.js` | The calculation, map, chart, and tables. `DEFAULTS` sets the opening slider values |
| `data/regions.js` | Population and capacity by land type for each region |
| `data/decades.js` | Average population and capacity of each region in each decade, and statewide figures for each year |
| `data/shapes.js` | Map outlines |
| `scripts/build_data.py` | Rebuilds the three data files (optional) |
| `scripts/extract_history.py` | Works out past population and land cover by region from the census files and yearly maps (optional) |
| `source-files/` | The input data, with its origins and terms |

## Method

People supported = biological capacity x (1 - share reserved) / footprint per person

- Statewide capacity by land type is for 2022, from Complexity Group's [California's Ecological Footprint](https://github.com/Complexity-Group/dashboard-california-ecological-footprint) dashboard, version 2.16.1. It follows Global Footprint Network's 2013 method, uses yearly records of California's harvests, and corrects the 2013 figures for forest growth, the ocean shelf and inland water. Global Footprint Network has not reviewed these estimates.
- Cropland, forest, and grazing capacity is split among regions by the area of each type in the Annual National Land Cover Database for 2022: cultivated crops for cropland; forest and woody wetlands for forest; grassland, pasture and hay for grazing, with shrubland at a quarter of its area. **The weight for shrubland is an assumption.**
- Fishing capacity, part of which comes from lakes and rivers, is split 40% Coast Range, 35% central coast, 25% Southern California coast. **This split is an assumption.**
- Built-up land follows current population.
- Population comes from the 2020 census. Each of 25,557 block groups goes to the ecoregion at its center of population. The counts follow each county's growth to July 2025, the latest county estimates from the Census Bureau, and are scaled to its estimate of 39,190,157 statewide (July 1, 2026).
- The living-standard options are 2022 footprints per person: world 2.6, Germany 4.4 and United States 7.5 (2026 Edition of the national accounts), and California 6.0 (Complexity Group's estimate, which uses a different method and has an indicative range of 5.4 to 6.6). The fair global share, 1.5, is world biocapacity per person.

### Decades

The steps above are for "Today", which sets the residents of July 2026 against the capacity of 2022. The decade buttons use averages instead. The 1960s are 1961 to 1969 and the 2020s are 2020 to 2026, of which 2025 and 2026 are partly projected.

- **Statewide capacity, population and California's footprint** for each year come from version 2.16.2 of the Ecological Footprint dashboard. A decade's capacity is the average of its years. "California" under living standard is the decade's average footprint, to one decimal. In the trend chart it is each year's own footprint.
- **Land cover** uses the yearly maps of 1985 to 2025. Each decade uses all its maps. The 1960s, 1970s and 1980s use the maps of 1985 to 1989.
- **Population by region** comes from seven censuses. Each region's share of the state changes evenly between them, and from 2020 to the 2026 estimate.

| Census | How people are placed in regions |
|---|---|
| 2000, 2010, 2020 | Block groups, at their center of population |
| 1990 | Every census block, at its internal point |
| 1980 | Tracts. Each is divided among the regions as the same tract was in 1990. The 3% of people without a matching tract follow their county division |
| 1960, 1970 | County divisions, copied from the printed tables. Each is divided as in 1980. Divisions that no longer existed in 1980 use a neighbor's split, or one region, as listed in `source-files/county_divisions_1960_1970.csv` |

The copied divisions add up to the published total of every county in both years, and to the state's 15,717,204 and 19,953,134. As a test of the method for 1960 and 1970, the 1980 population was worked out from county divisions divided as in 1990. Every region was within 4% of the count by tract.

Residents divided by capacity, with the opening settings:

| Ecoregion | 1960s | 1970s | 1980s | 1990s | 2000s | 2010s | 2020s |
|---|---|---|---|---|---|---|---|
| Southern California coast | 18 | 18 | 17 | 18 | 19 | 20 | 22 |
| Central foothills and coastal mountains | 3.2 | 3.5 | 3.9 | 4.5 | 4.9 | 5.2 | 5.4 |
| Mojave | 1.1 | 1.3 | 2.1 | 3.2 | 3.9 | 4.8 | 5.3 |
| Sonoran | 0.6 | 0.7 | 0.9 | 1.2 | 1.6 | 1.8 | 1.9 |
| Central Valley | 0.9 | 0.9 | 1.1 | 1.3 | 1.5 | 1.7 | 1.9 |
| Southern California mountains | 0.2 | 0.2 | 0.3 | 0.3 | 0.4 | 0.6 | 0.6 |
| Coast Range | 0.2 | 0.3 | 0.3 | 0.4 | 0.4 | 0.4 | 0.3 |
| Central Basin and Range | 0.2 | 0.2 | 0.3 | 0.3 | 0.3 | 0.3 | 0.3 |
| Sierra Nevada | 0.05 | 0.08 | 0.1 | 0.2 | 0.2 | 0.2 | 0.2 |
| Eastern Cascades | 0.08 | 0.08 | 0.09 | 0.1 | 0.1 | 0.10 | 0.08 |
| Cascades | 0.05 | 0.06 | 0.09 | 0.10 | 0.10 | 0.08 | 0.06 |
| Klamath Mountains | 0.03 | 0.03 | 0.04 | 0.04 | 0.04 | 0.05 | 0.05 |
| Northern Basin and Range | 0.05 | 0.05 | 0.05 | 0.05 | 0.06 | 0.05 | 0.04 |

## Limits

These are rough estimates, and any one region could be off by half or more. Differences in productivity within a land type, water limits, groundwater depletion, and trade are not included.

The statewide capacity has an indicative range of 32 to 50 million gha around the estimate of 44.9 million. With the opening settings, that is about 8.7 to 13.4 million people around 12.1 million. Forest is counted as growing by the same amount every year, as in the national accounts. With the growth measured in 2022, capacity would be 32.6 million gha, enough for about 8.8 million people.

The split among regions is rougher before the 1990s. Cultivated land on the Southern California coast shrank from 2.7% of the state's total in 1985 to 1.2% in 2025. If it was already shrinking before 1985, the page gives the coast too little capacity in the 1960s and 1970s, and the Central Valley too much. County tables of the farm census could test this, but the copies online could not be reached.

## What changed in January 2027

The statewide capacity now matches version 2.16.1 of the Ecological Footprint dashboard, which has the same 2022 results as version 2.15.0. With the opening settings, California could support about 12.1 million people. The page gave 10.2 million before.

| Land type | 2022, before (gha) | 2022, now (gha) | Main reason |
|---|---|---|---|
| Cropland | 13,715,820 | 13,896,799 | Yearly records of 58 crops. Almonds are counted with the shell weight in USDA records, and alfalfa hay at green weight, as in the world yield |
| Forest | 9,991,367 | 21,429,254 | The 2013 study's growth rate was too low, because a conversion from acres to hectares was reversed |
| Grazing | 2,843,071 | 2,914,412 | Pasture and range from a US land survey |
| Fishing | 6,679,392 | 1,798,704 | The 2013 study's ocean shelf was about five times too large, and its inland water included ocean near the coast. The ocean now has a yield measured off California |
| Built-up | 4,802,486 | 4,842,910 | A corrected crop yield, which the accounts also use for built-up land |
| **Total** | **38,032,136** | **44,882,079** | |

These are corrections to the data for one year and not a change over time. They move capacity from the coast to the forested regions.

Two inputs that divide the state among its ecoregions are also newer. The statewide results do not depend on them.

- **Population** uses 2020 census block groups and county estimates instead of a list of cities. The list left out many people who live outside cities and counted some neighborhoods twice
- **Land cover** uses the US Geological Survey's map for 2022, the same year as the capacity, instead of a world map based on 2013 images. The new map shows 3.9 million hectares of cropland, 80% of it in the Central Valley. The old one showed 4.4 million, 61% of it there

Residents divided by capacity, with the opening settings:

| Ecoregion | Before | Now |
|---|---|---|
| Southern California coast | 19 | 22 |
| Mojave | 4.0 | 5.5 |
| Central foothills and coastal mountains | 3.5 | 5.4 |
| Sonoran | 2.0 | 2.1 |
| Central Valley | 2.1 | 2.0 |
| Southern California mountains | 0.4 | 0.6 |
| Coast Range | 0.3 | 0.3 |
| Central Basin and Range | 0.2 | 0.3 |
| Sierra Nevada | 0.1 | 0.2 |
| Eastern Cascades | 0.03 | 0.08 |
| Cascades | 0.1 | 0.06 |
| Klamath Mountains | 0.02 | 0.05 |
| Northern Basin and Range | 0.01 | 0.04 |

Five regions are over capacity, as before. On the map, the Mojave and the central foothills and coastal mountains move to the darkest color, over 5 times capacity.

## Rebuild the data

    pip install numpy openpyxl shapely pyproj rasterio
    python scripts/build_data.py

The script reads everything it needs from `source-files/`. To redo the two extracts of past population and land cover first, download the census files named in `scripts/extract_history.py` and run it with their folder.

## Data credits

- Ecoregion boundaries: US EPA Level III ecoregions, via the `tomroh/ecoregions` package (MIT)
- Biocapacity: Complexity Group, [*California's Ecological Footprint, 1961 to 2026*](https://github.com/Complexity-Group/dashboard-california-ecological-footprint) (version 2.16.2, 2027), based on the method of Global Footprint Network, *The Ecological Footprint and Biocapacity of California* (2013)
- National and world footprints: York University, FoDaFo and Global Footprint Network, [National Footprint and Biocapacity Accounts, 2026 Edition](https://data.footprintnetwork.org)
- Land cover: US Geological Survey, [Annual National Land Cover Database](https://www.mrlc.gov/data), Collection 1.2, 2022, and the yearly maps of 1985 to 2025
- Population: US Census Bureau, 2020 census [centers of population](https://www2.census.gov/geo/docs/reference/cenpop2020/blkgrp/) and population estimates for [counties](https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/counties/totals/) (2025) and [states](https://www2.census.gov/programs-surveys/popest/datasets/2020-2026/state/totals/) (2026). Earlier censuses are listed in `source-files/README.md`
- State outlines: `us-atlas` (US Census Bureau)

Check each provider's terms before commercial use.

## Principal Investigator

[Dr. Garry Sotnik](https://www.linkedin.com/in/garry-sotnik/), shown with photo at the top of the page.

## How to cite

> Complexity Group. (2027). *California Sustainable Population Ecoregion Capacity* [Interactive dashboard]. https://www.complexitygroup.org/dashboard-california-sustainable-population-per-ecoregion/

## Acknowledgements

Complexity Group used Claude (Opus 5.6, Anthropic) to create this dashboard.
