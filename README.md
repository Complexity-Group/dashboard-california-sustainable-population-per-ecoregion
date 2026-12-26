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
| `index.html` | Page text, layout and styles |
| `app.js` | The calculation, map and table. `DEFAULTS` sets the opening slider values |
| `data/regions.js` | Population and capacity by land type for each region |
| `data/shapes.js` | Map outlines |
| `scripts/build_data.py` | Rebuilds both data files (optional) |

## Method

People supported = biological capacity x (1 - share reserved) / footprint per person

- Statewide capacity by land type is from the Global Footprint Network (2008 data).
- Cropland, forest and grazing capacity is split among regions by mapped land-cover area.
- Fishing capacity is split 40% Coast Range, 35% central coast, 25% Southern California coast. **This split is an assumption.**
- Built-up land follows current population.
- Each city's population goes to the ecoregion at its center point, scaled to 39.2 million statewide.

## Limits

These are rough estimates, and any one region could be off by half or more. Differences in productivity within a land type, water limits, groundwater depletion and trade are not included.

## Rebuild the data

    pip install numpy shapely pyproj rasterio rdata geonamescache

Put these files in a folder named `raw/`, then run `python scripts/build_data.py`:

- `ContinentalUsEcoregion3.rda` from https://github.com/tomroh/ecoregions (in `data/`)
- `gm_lc_v3_1_1.tif`, unzipped from https://github.com/globalmaps/gm_lc_v3
- `states-10m.json` from the npm package `us-atlas`, version 3

## Data credits

- Ecoregion boundaries: US EPA Level III ecoregions, via the `tomroh/ecoregions` package (MIT)
- Biocapacity: Global Footprint Network, *The Ecological Footprint and Biocapacity of California* (2013)
- Land cover: Global Land Cover by National Mapping Organizations: GLCNMO Version 3 (c) Geospatial Information Authority of Japan, Chiba University and Collaborating Organizations
- City populations: GeoNames, CC BY 4.0, via `geonamescache`
- State outlines: `us-atlas` (US Census Bureau)

Check each provider's terms before commercial use.
