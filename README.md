# California ecoregion capacity

An interactive estimate of how many people each of California's 13 EPA Level III ecoregions could support on its own land and waters. Two sliders set the assumptions: the share reserved for nature, and the living standard (ecological footprint per person).

It is a static site in plain HTML, CSS and JavaScript, with no build step and no outside libraries. Open `index.html` in a browser to run it locally.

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
| `app.js` | The calculation, map and table. `DEFAULTS` sets the opening slider values |
| `data/regions.js` | Population and capacity by land type for each region |
| `data/shapes.js` | Map outlines |
| `scripts/build_data.py` | Rebuilds both data files (optional) |

## Method

People supported = biological capacity x (1 - share reserved) / footprint per person

- Statewide capacity by land type is for 2022, from [Complexity Group's update](https://github.com/Complexity-Group/dashboard-california-ecological-footprint) of the Global Footprint Network's 2008 account. Global Footprint Network has not reviewed the update.
- Cropland, forest and grazing capacity is split among regions by mapped land-cover area.
- Fishing capacity is split 40% Coast Range, 35% central coast, 25% Southern California coast. **This split is an assumption.**
- Built-up land follows current population.
- Each city's population goes to the ecoregion at its center point, scaled to 39,190,157 statewide (July 1, 2026).
- The living-standard options are 2022 footprints per person: world 2.6, Germany 4.4 and United States 7.5 (2026 Edition of the national accounts), and California 5.8 (Complexity Group's update, which uses a different method). The fair global share, 1.5, is world biocapacity per person.

## Limits

These are rough estimates, and any one region could be off by half or more. Differences in productivity within a land type, water limits, groundwater depletion and trade are not included.

Forest, grazing and built-up land areas are still from the 2013 study. Tree nuts, missing from the 2008 account, make up about half of cropland capacity, so the change from the earlier 2008 figures is not a trend.

## Statewide capacity, before and after the December 2026 update

| Land type | 2008 account (gha) | 2022 update (gha) |
|---|---|---|
| Cropland | 12,361,631 | 13,715,820 |
| Forest | 9,933,040 | 9,991,367 |
| Grazing | 2,836,741 | 2,843,071 |
| Fishing | 8,246,214 | 6,679,392 |
| Built-up | 4,259,005 | 4,802,486 |
| **Total** | **37,636,631** | **38,032,136** |

## Rebuild the data

    pip install numpy shapely pyproj rasterio rdata geonamescache

Put these files in a folder named `raw/`, then run `python scripts/build_data.py`:

- `ContinentalUsEcoregion3.rda` from https://github.com/tomroh/ecoregions (in `data/`)
- `gm_lc_v3_1_1.tif`, unzipped from https://github.com/globalmaps/gm_lc_v3
- `states-10m.json` from the npm package `us-atlas`, version 3

## Data credits

- Ecoregion boundaries: US EPA Level III ecoregions, via the `tomroh/ecoregions` package (MIT)
- Biocapacity: Complexity Group, [*California's Ecological Footprint, 2008 and 2022*](https://github.com/Complexity-Group/dashboard-california-ecological-footprint) (2026), updating Global Footprint Network, *The Ecological Footprint and Biocapacity of California* (2013)
- National and world footprints: York University, FoDaFo and Global Footprint Network, [National Footprint and Biocapacity Accounts, 2026 Edition](https://data.footprintnetwork.org)
- Land cover: Global Land Cover by National Mapping Organizations: GLCNMO Version 3 (c) Geospatial Information Authority of Japan, Chiba University and Collaborating Organizations
- City populations: GeoNames, CC BY 4.0, via `geonamescache`
- State outlines: `us-atlas` (US Census Bureau)

Check each provider's terms before commercial use.

## How to cite

> Complexity Group. (2026). *California Sustainable Population Ecoregion Capacity* [Interactive dashboard]. https://complexity-group.github.io/dashboard-california-sustainable-population-per-ecoregion/

## Research methods disclosure

During the preparation of this update, the author, Complexity Group, used Claude (Claude Opus 5.6, Anthropic) on December 26, 2026 to assist with updating the statewide capacity, population and living-standard figures, revising the source notes and citation, and editing the code. After using this tool, the author reviewed, edited, and validated all code and outputs and takes full responsibility for the final product.
