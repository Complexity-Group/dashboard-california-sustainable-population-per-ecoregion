"""Work out each ecoregion's population in every census, and its land cover in every year.

Writes source-files/population_by_region.csv and source-files/land_cover_by_region.csv. Only needed
to check or redo those two files: build_data.py reads them as they are.

    python scripts/extract_history.py FOLDER

FOLDER holds these Census Bureau files, as published, and receives the land cover maps:
  STF1B-CAh.zip            www2.census.gov/census_1990/STF1B_ASCII/
  stf1axca.zip             www2.census.gov/census_1980/stf1a/
  bg_06_ca.txt             www2.census.gov/geo/docs/reference/cenpop2000/blkgrp/
  CenPop2010_Mean_BG06.txt www2.census.gov/geo/docs/reference/cenpop2010/blkgrp/
"""
import csv
import gzip
import re
import sys
import urllib.parse
import urllib.request
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np
import rasterio
import rasterio.features
import shapely
from pyproj import Transformer

from build_data import ALBERS, RAW, load_regions, project

YEARS = range(1985, 2026)
COVERAGE = "mrlc_Land-Cover-Native_conus_year_data"
CLASSES = {"cultivated_crops": [82], "forest": [41, 42, 43], "woody_wetlands": [90],
           "grassland": [71], "pasture_hay": [81], "shrubland": [52]}


def clean(name):
    """'ALAMEDA DIVISION' and 'Alameda division' both become 'alameda'."""
    return re.sub(r"\s+", " ", re.sub(r"\bdivision\b.*", "", name.lower())).strip()


class Places:
    """Finds the ecoregion at, or nearest to, points given in longitude and latitude."""

    def __init__(self, regions):
        self.codes, self.shapes = list(regions), [g for _, g in regions.values()]
        for g in self.shapes:
            shapely.prepare(g)
        self.to_albers = Transformer.from_crs(4326, ALBERS, always_xy=True).transform

    def find(self, lon, lat):
        pts = shapely.points(*self.to_albers(np.array(lon, float), np.array(lat, float)))
        out = np.full(len(pts), -1)
        for i, g in enumerate(self.shapes):
            out[shapely.contains(g, pts)] = i
        outside = out < 0
        out[outside] = np.argmin([shapely.distance(g, pts[outside]) for g in self.shapes], axis=0)
        return out

    def add_up(self, rows):
        """rows: (longitude, latitude, people)."""
        rows = [r for r in rows if r[2] > 0]
        out = np.zeros(len(self.codes))
        np.add.at(out, self.find([r[0] for r in rows], [r[1] for r in rows]), [r[2] for r in rows])
        return out


def census_2000_2010(folder, places):
    with open(folder / "bg_06_ca.txt", encoding="utf-8") as f:
        rows = [r for r in csv.reader(f) if int(r[4])]
        y2000 = places.add_up([(float(r[6]), float(r[5]), int(r[4])) for r in rows])
    with open(folder / "CenPop2010_Mean_BG06.txt", encoding="utf-8-sig") as f:
        y2010 = places.add_up([(float(r["LONGITUDE"]), float(r["LATITUDE"]), int(r["POPULATION"]))
                               for r in csv.DictReader(f)])
    return y2000, y2010


def census_2020(places):
    with gzip.open(RAW / "block_groups_california.csv.gz", "rt", encoding="utf-8", newline="") as f:
        return places.add_up([(float(r["longitude"]), float(r["latitude"]), int(r["population_2020"]))
                              for r in csv.DictReader(f)])


def census_1990(folder, places):
    """Every census block. Also returns how areas divide among the ecoregions, for earlier years."""
    blocks, divisions, towns = [], {}, {}
    with zipfile.ZipFile(folder / "STF1B-CAh.zip") as z:
        for name in z.namelist():
            for raw in z.open(name):
                s = raw.decode("latin-1")
                level, county, division, place = s[10:13], s[71:74], s[76:79], s[115:120]
                if level == "060":
                    divisions[county, division] = clean(s[191:257])
                elif level == "070":
                    towns[county, place] = re.sub(r" (city|town|CDP)\b.*", "", s[191:257].strip())
                elif level == "100" and int(s[290:299]):
                    blocks.append((county, division, place, s[51:57], int(s[268:277]) / 1e6,
                                   int(s[277:287]) / 1e6, int(s[290:299])))
    where = places.find([b[5] for b in blocks], [b[4] for b in blocks])
    split = defaultdict(lambda: np.zeros(len(places.codes)))
    total = np.zeros(len(places.codes))
    for (county, division, place, tract, _, _, people), r in zip(blocks, where):
        d = divisions[county, division]
        for key in (("tract+division", county, tract, d), ("tract4+division", county, tract[:4], d),
                    ("tract", county, tract), ("tract4", county, tract[:4]), ("division", county, d),
                    ("place", county, towns.get((county, place))), ("county", county)):
            split[key][r] += people
        total[r] += people
    return total, dict(split)


def census_1980(folder, split, n):
    """Each tract is divided like the same tract in 1990. People outside tracts follow their division."""
    people, names, tracts = {}, {}, defaultdict(list)
    with zipfile.ZipFile(folder / "stf1axca.zip") as z:
        for raw in z.open(z.namelist()[0]):
            s = raw.decode("latin-1")
            key = (s[39:42], s[42:45])
            if s[9:11] == "12":
                names[key], people[key] = clean(s[144:210]), int(s[252:261])
            elif s[9:11] == "14":
                tracts[key].append((s[49:55], int(s[252:261])))
    by_division = {}
    for (county, code), total in people.items():
        d, out, placed = names[county, code], np.zeros(n), 0
        for tract, count in tracts[county, code]:
            t = (tract.strip() + "00")[:6]
            t = t[:4] + "00" if t[4:] == "99" else t
            for key in (("tract+division", county, t, d), ("tract4+division", county, t[:4], d),
                        ("tract", county, t), ("tract4", county, t[:4])):
                if key in split:
                    out += count * split[key] / split[key].sum()
                    placed += count
                    break
        rest = split["division", county, d]
        by_division[county, d] = out + (total - placed) * rest / rest.sum()
    return by_division


def census_1960_1970(by_division, split, codes):
    """County divisions from the printed tables, divided like the area named in split_like."""
    with open(RAW / "counties_california.csv", encoding="utf-8", newline="") as f:
        fips = {r["county"].replace(" County", ""): r["county_fips"][2:] for r in csv.DictReader(f)}
    counties = defaultdict(lambda: np.zeros(len(codes)))
    for (county, _), v in by_division.items():
        counties[county] += v
    out = {1960: np.zeros(len(codes)), 1970: np.zeros(len(codes))}
    with open(RAW / "county_divisions_1960_1970.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            like, county = r["split_like"], fips[r["county"]]
            if like == "county":
                v = counties[county]
            elif like.startswith("region "):
                v = np.array([float(c == int(like[7:])) for c in codes])
            elif like.startswith("place: "):
                v = split["place", county, like[7:]]
            else:
                v = by_division[county, like.lower()]
            for year in out:
                out[year] += int(r[f"population_{year}"] or 0) * v / v.sum()
    return out


def land_cover(folder, regions):
    """Area of each kind of land, from one cell every 300 metres of the yearly maps."""
    with rasterio.open(RAW / "land_cover_california.tif") as src:
        box, width, height, grid = src.bounds, src.width, src.height, src.transform
    to_grid = project(ALBERS, 5070)
    zones = rasterio.features.rasterize(
        [(to_grid(g.simplify(50)), code) for code, (_, g) in regions.items()],
        out_shape=(height, width), transform=grid, fill=0, dtype="uint8")
    rows = []
    for year in YEARS:
        path = folder / f"land_cover_{year}.tif"
        if not path.exists():
            query = urllib.parse.urlencode({
                "service": "WCS", "version": "1.0.0", "request": "GetCoverage",
                "coverage": f"{COVERAGE}:{COVERAGE.removeprefix('mrlc_')}",
                "crs": "EPSG:5070", "response_crs": "EPSG:5070",
                "bbox": ",".join(map(str, box)), "width": width, "height": height,
                "format": "GeoTIFF", "time": f"{year}-01-01T00:00:00.000Z"})
            urllib.request.urlretrieve(f"https://www.mrlc.gov/geoserver/{COVERAGE}/wcs?{query}", path)
        with rasterio.open(path) as src:
            assert src.transform.almost_equals(grid, 0.1), "The map is on another grid"
            cover = src.read(1)
        for code in regions:
            cells = np.bincount(cover[zones == code], minlength=256)
            rows.append([year, code] + [int(cells[c].sum()) * 9 for c in CLASSES.values()])
    return rows


def write(name, header, rows):
    with open(RAW / name, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    folder = Path(sys.argv[1])
    regions = load_regions()
    places = Places(regions)
    counts = {}
    counts[1990], split = census_1990(folder, places)
    by_division = census_1980(folder, split, len(places.codes))
    counts[1980] = sum(by_division.values())
    counts |= census_1960_1970(by_division, split, places.codes)
    counts[2000], counts[2010] = census_2000_2010(folder, places)
    counts[2020] = census_2020(places)
    for year in sorted(counts):
        print(year, f"{counts[year].sum():,.0f}")
    write("population_by_region.csv", ["epa_code"] + [f"census_{y}" for y in sorted(counts)],
          [[c] + [round(counts[y][i]) for y in sorted(counts)] for i, c in enumerate(places.codes)])
    write("land_cover_by_region.csv", ["year", "epa_code"] + [f"{k}_ha" for k in CLASSES],
          land_cover(folder, regions))


if __name__ == "__main__":
    main()
