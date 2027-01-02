# California Ecoregion Capacity

**Live dashboard:** https://www.complexitygroup.org/dashboard-california-ecoregion-capacity/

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
| `scripts/extract_forest_growth.py` | Works out forest growth by region from the Forest Service's plots (optional) |
| `scripts/check_forest_growth.py` | Checks the older forest surveys against a wood balance (optional) |
| `scripts/extract_history.py` | Works out past population and land cover by region from the census files and yearly maps (optional) |
| `source-files/` | The input data, with its origins and terms |

## Method

People supported = biological capacity x (1 - share reserved) / footprint per person

- Statewide capacity by land type is for 2022, from Complexity Group's [California's Ecological Footprint](https://github.com/Complexity-Group/dashboard-california-ecological-footprint) dashboard, version 2.16.2. It follows Global Footprint Network's 2013 method, uses yearly records of California's harvests, and corrects the 2013 figures for forest growth, the ocean shelf and inland water. Global Footprint Network has not reviewed these estimates. Two things differ from that dashboard:
  - **Built-up land is left out**, of capacity and of the living standards. The national accounts count cities and roads as average cropland on both sides. That cancels out when the two are compared, but here it would add people that the land does not supply.
  - **Forest counts at its measured growth**, which is growth less natural deaths. The national accounts hold growth the same in every year. From 2016 on, the series is the "Forest with measured growth" column of the same workbook. Earlier years use `source-files/forest_growth_statewide.csv`.
- Cropland and grazing capacity is split among regions by the area of each type in the Annual National Land Cover Database for 2022: cultivated crops for cropland; grassland, pasture and hay for grazing, with shrubland at a quarter of its area. **The weight for shrubland is an assumption.**
- Fishing capacity, part of which comes from lakes and rivers, is split 40% Coast Range, 35% central coast, 25% Southern California coast. **This split is an assumption.**
- Forest capacity is split by net growth on the plots in each region, from the Forest Service's inventory (`source-files/forest_growth_by_region.csv`). "Today" lies between the inventories of 2021 and 2023, because there is none for 2022. Where forests lost more wood than they grew, forest counts as zero, and the loss comes off the other regions' forests in proportion, so that the regions add up to the state.
- Population comes from the 2020 census. Each of 25,557 block groups goes to the ecoregion at its center of population. The counts follow each county's growth to July 2025, the latest county estimates from the Census Bureau, and are scaled to its estimate of 39,190,157 statewide (July 1, 2026).
- The living-standard options are 2022 footprints per person: world 2.5, Germany 4.2 and United States 7.4 (2026 Edition of the national accounts), and California 5.9 (Complexity Group's estimate, which uses a different method and has an indicative range of 5.3 to 6.5). The fair global share, 1.4, is world biocapacity per person. All are without built-up land. With it, they are 2.6, 4.4, 7.5, 6.0 and 1.5.

### Decades

The steps above are for "Today", which sets the residents of July 2026 against the capacity of 2022. The decade buttons use averages instead. The 1960s are 1961 to 1969 and the 2020s are 2020 to 2026, of which 2025 and 2026 are partly projected.

- **Statewide capacity, population and California's footprint** for each year come from version 2.16.2 of the Ecological Footprint dashboard. A decade's capacity is the average of its years. "California" under living standard is the decade's average footprint, to one decimal. In the trend chart it is each year's own footprint.
- **Forest growth** by region is measured from the inventory of 2016 on. Before that, deaths by region are not recorded, so the split follows growth before deaths in the inventory of 2016. The growth of 2024 is used for 2025 and 2026.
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

| Ecoregion | 1960s | 1970s | 1980s | 1990s | 2000s | 2010s | 2020s | Today |
|---|---|---|---|---|---|---|---|---|
| Southern California coast | 39 | 44 | 51 | 66 | 78 | 89 | 95 | 98 |
| Central foothills and coastal mountains | 5.0 | 5.5 | 5.9 | 7.0 | 7.8 | 8.4 | 11 | 11 |
| Mojave | 1.2 | 1.5 | 2.4 | 3.8 | 4.9 | 6.3 | 7.2 | 7.7 |
| Southern California mountains | 1.1 | 1.4 | 1.8 | 2.1 | 1.9 | 2.5 | 4.3 | 4.6 |
| Sierra Nevada | 0.08 | 0.1 | 0.1 | 0.2 | 0.2 | 0.2 | 2.2 | 3.6 |
| Sonoran | 0.6 | 0.7 | 0.9 | 1.3 | 1.7 | 1.9 | 2.0 | 2.3 |
| Central Valley | 0.9 | 0.9 | 1.1 | 1.4 | 1.6 | 1.7 | 1.9 | 2.1 |
| Central Basin and Range | 0.5 | 0.6 | 0.7 | 0.7 | 0.7 | 0.9 | 1.0 | 1.0 |
| Klamath Mountains | 0.04 | 0.04 | 0.04 | 0.04 | 0.04 | 0.05 | 0.3 | 0.4 |
| Coast Range | 0.2 | 0.2 | 0.2 | 0.2 | 0.2 | 0.2 | 0.2 | 0.2 |
| Eastern Cascades | 0.1 | 0.1 | 0.1 | 0.1 | 0.1 | 0.1 | 0.2 | 0.1 |
| Cascades | 0.06 | 0.07 | 0.08 | 0.08 | 0.08 | 0.07 | 0.09 | 0.07 |
| Northern Basin and Range | 0.07 | 0.07 | 0.07 | 0.07 | 0.08 | 0.07 | 0.06 | 0.06 |

## Limits

These are rough estimates, and any one region could be off by half or more. Differences in productivity within a land type, water limits, groundwater depletion, and trade are not included.

The statewide capacity has an indicative range of 25 to 30 million gha around the estimate of 27.7 million. With the opening settings, that is about 7.0 to 8.5 million people around 7.8 million. The range combines possible errors of 10% for cropland (15% before 1976), 30% for grazing and fishing, and two standard errors for the measured forest growth. Before 2016 it uses 25% for forest, as a judgment: the older surveys differ in method. It does not cover the choice of method.

Measured forest growth is thin before the national inventory. It rests on surveys for 1952, 1962, 1975, 1976, 1986 and 1991 and on plots measured twice between 2001 and 2015, with even change between them. Two published figures are left out, as explained under "Did forest growth really rise?" below. Several early surveys cover only timberland, but in the inventory of 2016 net growth on timberland (1,024 million cubic feet) was almost the same as on all forest land (1,029 million).

Each inventory averages about ten years of plots, and each plot is measured twice about ten years apart. The figures therefore follow changes in the forests with a delay.

The split among regions is rougher before the 1990s. Cultivated land on the Southern California coast shrank from 2.7% of the state's total in 1985 to 1.2% in 2025. If it was already shrinking before 1985, the page gives the coast too little capacity in the 1960s and 1970s, and the Central Valley too much. County tables of the farm census could test this, but the copies online could not be reached.

## Did forest growth really rise?

The surveys show net growth of about 650 million cubic feet a year in 1962, 1,045 million in 1986 and 1,300 million in 1994. Because their methods differ, they were tested against a wood balance, which works the same way in every period: net growth is the change in standing timber plus the wood cut in between. `scripts/check_forest_growth.py` does this, in million cubic feet a year:

| Period | Wood balance | Surveys used |
|---|---|---|
| 1953 to 1977 | 420 to 540 | 680 |
| 1977 to 1997 | 850 to 1,110 | 1,000 |
| 1987 to 1997 | 710 to 1,110 | 1,080 |
| 1997 to 2017 | 970 to 1,220 | 1,090 |

One end of each range takes the timber stock as published, and the other holds the area of timberland constant. The stock of 1953 was later revised upward. With the figure first published, the first row would be 610 to 720.

- **The rise from the 1960s to the 1980s is real.** The balance shows it too, and so does the Forest Service's own comparison over time (519 million in 1952 and 792 million in 1976, with Hawaii). A likely reason is that slow-growing old forests were cut and replaced by faster-growing young ones
- **The further rise to 1,300 million in the 1990s is not supported.** It is more than any version of the balance allows, so the survey of 1994 is left out
- **The 1,547 million published for 2006 is left out** as well. Plots measured in 2001 to 2005 and again in 2011 to 2015 show 1,087 million

The page therefore uses nearly level growth from 1986 to 2015. Against the first version with measured growth, the 1990s go from 12.4 to 11.5 million people and the 2000s from 12.4 to 11.6 million. No other decade changes by more than 0.1 million, and "Today" does not change.

The balance is rough. The harvests from 1969 to 2012 are read off a chart, those after 2012 are assumed, and the wood removed for each board foot harvested is estimated. The footprint dashboard's workbook still lists the survey of 1994.

## Built-up land and forest growth, January 2027

The page used to follow the national accounts on both points. This is the change for 2022, "Today":

| Land type | Standard method (gha) | This page (gha) |
|---|---|---|
| Cropland | 13,896,799 | 13,896,799 |
| Forest | 21,429,254 | 9,126,179 |
| Grazing | 2,914,412 | 2,914,412 |
| Fishing | 1,798,704 | 1,798,704 |
| Built-up | 4,842,910 | left out |
| **Total** | **44,882,079** | **27,736,093** |

With the opening settings, California could support about 7.8 million people instead of 12.1 million. Before, capacity stayed between 10.9 and 12.8 million.

Seven regions are over capacity today instead of five. The two new ones are the Sierra Nevada, whose forests lost more wood than they grew in the inventories of 2021, 2023 and 2024, and the Southern California mountains, whose forests did so in every inventory since 2016.

## Earlier changes in January 2027

The figures in this section are from before the change above.


The statewide capacity was matched to version 2.16.2 of the Ecological Footprint dashboard. With the opening settings, California could then support about 12.1 million people. The page gave 10.2 million before.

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

Five regions were over capacity, as before. On the map, the Mojave and the central foothills and coastal mountains moved to the darkest color, over 5 times capacity.

## Rebuild the data

    pip install numpy openpyxl shapely pyproj rasterio
    python scripts/build_data.py

The script reads everything it needs from `source-files/`. To redo the two extracts of past population and land cover first, download the census files named in `scripts/extract_history.py` and run it with their folder.

## Data credits

- Ecoregion boundaries: US EPA Level III ecoregions, via the `tomroh/ecoregions` package (MIT)
- Biocapacity: Complexity Group, [*California's Ecological Footprint, 1961 to 2026*](https://github.com/Complexity-Group/dashboard-california-ecological-footprint) (version 2.16.2, 2027), based on the method of Global Footprint Network, *The Ecological Footprint and Biocapacity of California* (2013)
- National and world footprints: York University, FoDaFo and Global Footprint Network, [National Footprint and Biocapacity Accounts, 2026 Edition](https://data.footprintnetwork.org)
- Statewide forest growth before 2016, and the timber stocks and harvests used to check it: US Forest Service, [Forest Resources of the United States, 2017](https://research.fs.usda.gov/treesearch/57903) and the earlier reports listed in `source-files/README.md`
- Forest growth by region: US Forest Service, [Forest Inventory and Analysis DataMart](https://apps.fs.usda.gov/fia/datamart/)
- Land cover: US Geological Survey, [Annual National Land Cover Database](https://www.mrlc.gov/data), Collection 1.2, 2022, and the yearly maps of 1985 to 2025
- Population: US Census Bureau, 2020 census [centers of population](https://www2.census.gov/geo/docs/reference/cenpop2020/blkgrp/) and population estimates for [counties](https://www2.census.gov/programs-surveys/popest/datasets/2020-2025/counties/totals/) (2025) and [states](https://www2.census.gov/programs-surveys/popest/datasets/2020-2026/state/totals/) (2026). Earlier censuses are listed in `source-files/README.md`
- State outlines: `us-atlas` (US Census Bureau)

Check each provider's terms before commercial use.

## Principal Investigator

[Dr. Garry Sotnik](https://www.linkedin.com/in/garry-sotnik/), shown with photo at the top of the page.

## How to cite

> Complexity Group. (2027). *California Ecoregion Capacity* [Interactive dashboard]. https://www.complexitygroup.org/dashboard-california-ecoregion-capacity/

## Acknowledgements

Complexity Group used Claude (Opus 5.6, Anthropic) to create this dashboard.
