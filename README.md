# How Many People Could Each California Ecoregion Support?

**Live dashboard:** https://www.complexitygroup.org/dashboard-california-sustainable-population-per-ecoregion/

An interactive estimate of how many people each of California's 13 EPA Level III ecoregions could support on its own land and waters. Two sliders set the assumptions: the share reserved for nature, and the living standard (ecological footprint per person).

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
| `app.js` | The calculation, map, and table. `DEFAULTS` sets the opening slider values |
| `data/regions.js` | Population and capacity by land type for each region |
| `data/shapes.js` | Map outlines |
| `scripts/build_data.py` | Rebuilds both data files (optional) |
| `source-files/` | The input data, with its origins and terms |

## Method

People supported = biological capacity x (1 - share reserved) / footprint per person

- Statewide capacity by land type is for 2022, from Complexity Group's [California's Ecological Footprint](https://github.com/Complexity-Group/dashboard-california-ecological-footprint) dashboard, version 2.16.1. It follows Global Footprint Network's 2013 method, uses yearly records of California's harvests, and corrects the 2013 figures for forest growth, the ocean shelf and inland water. Global Footprint Network has not reviewed these estimates.
- Cropland, forest, and grazing capacity is split among regions by the area of each type in the Annual National Land Cover Database for 2022: cultivated crops for cropland; forest and woody wetlands for forest; grassland, pasture and hay for grazing, with shrubland at a quarter of its area. **The weight for shrubland is an assumption.**
- Fishing capacity, part of which comes from lakes and rivers, is split 40% Coast Range, 35% central coast, 25% Southern California coast. **This split is an assumption.**
- Built-up land follows current population.
- Population comes from the 2020 census. Each of 25,557 block groups goes to the ecoregion at its center of population. The counts follow each county's growth to July 2025, the latest county estimates from the Census Bureau, and are scaled to its estimate of 39,190,157 statewide (July 1, 2026).
- The living-standard options are 2022 footprints per person: world 2.6, Germany 4.4 and United States 7.5 (2026 Edition of the national accounts), and California 6.0 (Complexity Group's estimate, which uses a different method and has an indicative range of 5.4 to 6.6). The fair global share, 1.5, is world biocapacity per person.

## Limits

These are rough estimates, and any one region could be off by half or more. Differences in productivity within a land type, water limits, groundwater depletion, and trade are not included.

The statewide capacity has an indicative range of 32 to 50 million gha around the estimate of 44.9 million. With the opening settings, that is about 8.7 to 13.4 million people around 12.1 million. Forest is counted as growing by the same amount every year, as in the national accounts. With the growth measured in 2022, capacity would be 32.6 million gha, enough for about 8.8 million people.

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

    pip install numpy shapely pyproj rasterio
    python scripts/build_data.py

The script reads everything it needs from `source-files/`.

## Data credits

- Ecoregion boundaries: US EPA Level III ecoregions, via the `tomroh/ecoregions` package (MIT)
- Biocapacity: Complexity Group, [*California's Ecological Footprint, 1961 to 2026*](https://github.com/Complexity-Group/dashboard-california-ecological-footprint) (version 2.16.1, 2027), based on the method of Global Footprint Network, *The Ecological Footprint and Biocapacity of California* (2013)
- National and world footprints: York University, FoDaFo and Global Footprint Network, [National Footprint and Biocapacity Accounts, 2026 Edition](https://data.footprintnetwork.org)
- Land cover: US Geological Survey, [Annual National Land Cover Database](https://www.mrlc.gov/data), Collection 1.2, 2022
- Population: US Census Bureau, 2020 census [centers of population](https://www2.census.gov/geo/docs/reference/cenpop2020/blkgrp/) and population estimates for [counties](https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/counties/totals/) (2025) and [states](https://www2.census.gov/programs-surveys/popest/datasets/2020-2026/state/totals/) (2026)
- State outlines: `us-atlas` (US Census Bureau)

Check each provider's terms before commercial use.

## Principal Investigator

[Dr. Garry Sotnik](https://www.linkedin.com/in/garry-sotnik/), shown with photo at the top of the page.

## How to cite

> Complexity Group. (2027). *California Sustainable Population Ecoregion Capacity* [Interactive dashboard]. https://www.complexitygroup.org/dashboard-california-sustainable-population-per-ecoregion/

## Acknowledgements

Complexity Group used Claude (Opus 5.6, Anthropic) to create this dashboard.
