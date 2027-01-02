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
- Cropland, forest, and grazing capacity is split among regions by mapped land-cover area.
- Fishing capacity, part of which comes from lakes and rivers, is split 40% Coast Range, 35% central coast, 25% Southern California coast. **This split is an assumption.**
- Built-up land follows current population.
- Each city's population goes to the ecoregion at its center point, scaled to 39,190,157 statewide (July 1, 2026).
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

## Rebuild the data

    pip install numpy shapely pyproj rasterio
    python scripts/build_data.py

The script reads everything it needs from `source-files/`.

## Data credits

- Ecoregion boundaries: US EPA Level III ecoregions, via the `tomroh/ecoregions` package (MIT)
- Biocapacity: Complexity Group, [*California's Ecological Footprint, 1961 to 2026*](https://github.com/Complexity-Group/dashboard-california-ecological-footprint) (version 2.16.1, 2027), based on the method of Global Footprint Network, *The Ecological Footprint and Biocapacity of California* (2013)
- National and world footprints: York University, FoDaFo and Global Footprint Network, [National Footprint and Biocapacity Accounts, 2026 Edition](https://data.footprintnetwork.org)
- Land cover: Global Land Cover by National Mapping Organizations: GLCNMO Version 3 (c) Geospatial Information Authority of Japan, Chiba University and Collaborating Organizations
- City populations: GeoNames, CC BY 4.0, via `geonamescache`
- State outlines: `us-atlas` (US Census Bureau)

Check each provider's terms before commercial use.

## Principal Investigator

[Dr. Garry Sotnik](https://www.linkedin.com/in/garry-sotnik/), shown with photo at the top of the page.

## How to cite

> Complexity Group. (2027). *California Sustainable Population Ecoregion Capacity* [Interactive dashboard]. https://www.complexitygroup.org/dashboard-california-sustainable-population-per-ecoregion/

## Acknowledgements

Complexity Group used Claude (Opus 5.6, Anthropic) to create this dashboard.
