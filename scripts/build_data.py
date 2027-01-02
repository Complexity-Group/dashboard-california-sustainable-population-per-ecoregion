"""Rebuild data/regions.js, data/decades.js and data/shapes.js from the files in source-files/."""
import csv
import gzip
import json
from pathlib import Path

import numpy as np
import openpyxl
import rasterio
import rasterio.features
import shapely
from pyproj import Transformer
from shapely.geometry import Point, Polygon, shape
from shapely.ops import polylabel, transform, unary_union

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "source-files"

YEARS = range(1961, 2027)
STATE_POPULATION = 39_190_157  # July 1, 2026 estimate
# Statewide biocapacity in global hectares, 2022: the Results sheet of
# source-files/California_Biocapacity_1961-2026.xlsx, from Complexity Group's Ecological Footprint
# dashboard: https://github.com/Complexity-Group/dashboard-california-ecological-footprint
BIOCAPACITY = {"cropland": 13_896_799, "forest": 21_429_254, "grazing": 2_914_412,
               "fishing": 1_798_704, "built": 4_842_910}
# ASSUMPTION: how fishing capacity divides among the coastal regions, in percent
FISHING = {1: 40, 6: 35, 85: 25}
# ASSUMPTION: weight given to shrubland, which is only partly productive for grazing
SHRUB = 0.25
NAMES = {1: "Coast Range", 4: "Cascades", 5: "Sierra Nevada", 7: "Central Valley",
         6: "Central foothills and coastal mountains", 8: "Southern California mountains",
         9: "Eastern Cascades", 13: "Central Basin and Range", 14: "Mojave",
         78: "Klamath Mountains", 80: "Northern Basin and Range", 81: "Sonoran",
         85: "Southern California coast"}

ALBERS = "EPSG:3310"  # California Albers, equal area, metres
EPA_CRS = "+proj=aea +lat_1=29.5 +lat_2=45.5 +lat_0=23 +lon_0=-96 +ellps=GRS80 +units=m"


def projector(src, dst):
    return Transformer.from_crs(src, dst, always_xy=True).transform


def project(src, dst):
    """Like projector, for whole shapes."""
    to = projector(src, dst)
    return lambda geom: transform(to, geom)


def polygons(geom):
    return [p for p in getattr(geom, "geoms", [geom]) if p.geom_type == "Polygon"]


def load_states():
    """Return a function giving a state's outline by FIPS code."""
    topo = json.loads((RAW / "us_states.json").read_text())
    scale, shift = topo["transform"]["scale"], topo["transform"]["translate"]
    arcs = [np.cumsum(np.array(a), 0) * scale + shift for a in topo["arcs"]]
    to_albers = projector(4269, ALBERS)

    def ring(ids):
        pts = []
        for i in ids:
            arc = arcs[i] if i >= 0 else arcs[~i][::-1]
            pts += arc.tolist()[1 if pts else 0:]
        return pts

    def state(fips):
        g = next(s for s in topo["objects"]["states"]["geometries"] if s["id"] == fips)
        parts = [g["arcs"]] if g["type"] == "Polygon" else g["arcs"]
        return transform(to_albers, unary_union(
            [Polygon(ring(p[0]), [ring(h) for h in p[1:]]).buffer(0) for p in parts]))
    return state


def load_regions():
    """EPA Level III ecoregions clipped to California: {code: (EPA name, geometry)}."""
    table = json.loads(gzip.open(RAW / "ecoregions_california.geojson.gz").read())["features"]

    # Extend 8 km offshore so the EPA's own, finer coastline is kept
    state = load_states()
    clip = state("06").buffer(8000).difference(unary_union([state(f) for f in ("41", "32", "04")]))
    to_albers, parts, names = projector(EPA_CRS, ALBERS), {}, {}
    for row in table:
        code, name = row["properties"]["us_l3code"], row["properties"]["us_l3name"]
        poly = transform(to_albers, shape(row["geometry"]))
        if poly.intersects(clip):
            piece = poly.buffer(0).intersection(clip)
            if piece.area > 0:
                parts.setdefault(int(code), []).append(piece)
                names[int(code)] = str(name)
    merged = {c: unary_union(p) for c, p in parts.items()}
    return {c: (names[c], g) for c, g in merged.items() if g.area > 2e8}


def population(regions):
    """Assign each census block group to the region at (or nearest) its centre of population.

    The 2020 census counts follow each county's growth to July 2025, then the total is scaled to
    the state estimate for July 2026."""
    with open(RAW / "counties_california.csv", encoding="utf-8", newline="") as f:
        growth = {c["county_fips"]: int(c["estimate_july_2025"]) / int(c["census_2020"])
                  for c in csv.DictReader(f)}
    to_albers, totals = projector(4326, ALBERS), dict.fromkeys(regions, 0.0)
    with gzip.open(RAW / "block_groups_california.csv.gz", "rt", encoding="utf-8", newline="") as f:
        for b in csv.DictReader(f):
            pt = Point(*to_albers(float(b["longitude"]), float(b["latitude"])))
            code = min(regions, key=lambda k: regions[k][1].distance(pt))
            totals[code] += int(b["population_2020"]) * growth[b["block_group"][:5]]
    factor = STATE_POPULATION / sum(totals.values())
    return {k: v * factor for k, v in totals.items()}


def land_cover(regions):
    """Weighted area of cropland, forest and grazing land in each region, 2022 (Annual NLCD classes)."""
    with rasterio.open(RAW / "land_cover_california.tif") as src:
        cover, tf = src.read(1), src.transform
    to_grid = projector(ALBERS, 5070)
    zones = rasterio.features.rasterize(
        [(transform(to_grid, g.simplify(50)), code) for code, (_, g) in regions.items()],
        out_shape=cover.shape, transform=tf, fill=0, dtype="uint8")
    cell_ha = abs(tf.a * tf.e) / 1e4  # the grid is equal-area
    out = {}
    for code in regions:
        a = np.bincount(cover[zones == code], minlength=256) * cell_ha
        out[code] = {"cropland": a[82],                        # cultivated crops
                     "forest": a[41] + a[42] + a[43] + a[90],  # forest and woody wetlands
                     "grazing": a[71] + a[81] + SHRUB * a[52]}  # grassland, pasture and hay, shrub
    return out


def land_cover_by_year():
    """{year: {code: weighted area}}, as in land_cover. The maps start in 1985."""
    out = {}
    with open(RAW / "land_cover_by_region.csv", encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            out.setdefault(int(r["year"]), {})[int(r["epa_code"])] = {
                "cropland": int(r["cultivated_crops_ha"]),
                "forest": int(r["forest_ha"]) + int(r["woody_wetlands_ha"]),
                "grazing": int(r["grassland_ha"]) + int(r["pasture_hay_ha"])
                + SHRUB * int(r["shrubland_ha"])}
    return out


def statewide_by_year():
    """Capacity by land type, its range, population and footprint per person for 1961 to 2026."""
    with open(RAW / "footprint_by_year.csv", encoding="utf-8", newline="") as f:
        footprint = {int(r["year"]): float(r["footprint_gha_per_person"]) for r in csv.DictReader(f)}
    book = openpyxl.load_workbook(RAW / "California_Biocapacity_1961-2026.xlsx", data_only=True)
    out = {}
    for r in book["Results"].iter_rows(values_only=True):
        if isinstance(r[0], int):
            out[r[0]] = {"cropland": r[2] * 1e6, "grazing": r[3] * 1e6, "fishing": r[4] * 1e6,
                         "forest": r[5] * 1e6, "built": r[6] * 1e6, "capacity": r[7] * 1e6,
                         "people": r[8], "low": r[15] * r[8], "high": r[16] * r[8],
                         "footprint": footprint[r[0]]}
    return out


def population_shares(today):
    """Each region's share of residents, from the censuses and today's estimate, with even change
    between them."""
    with open(RAW / "population_by_region.csv", encoding="utf-8", newline="") as f:
        rows = {int(r["epa_code"]): r for r in csv.DictReader(f)}
    points = {y: {c: int(r[f"census_{y}"]) for c, r in rows.items()} for y in range(1960, 2030, 10)}
    points[YEARS[-1]] = today
    at = sorted(points)
    share = {c: [points[y][c] / sum(points[y].values()) for y in at] for c in rows}
    return {y: {c: float(np.interp(y, at, share[c])) for c in rows} for y in YEARS}


def decades(regions, today):
    """Average residents and capacity of each region in each decade, and statewide yearly figures."""
    cover, state, share = land_cover_by_year(), statewide_by_year(), population_shares(today)
    assert list(state) == list(YEARS)
    out = []
    for start in range(1960, 2030, 10):
        years = [y for y in YEARS if start <= y < start + 10]
        # Before the first map, the pattern of 1985 to 1989
        mapped = [y for y in cover if start <= y < start + 10] or [y for y in cover if y < 1990]
        area = {c: {t: sum(cover[y][c][t] for y in mapped) for t in ("cropland", "forest", "grazing")}
                for c in regions}
        total = {t: sum(a[t] for a in area.values()) for t in ("cropland", "forest", "grazing")}
        mean = {k: sum(state[y][k] for y in years) / len(years) for k in state[years[0]]}
        rows = {}
        for c in regions:
            gha = sum(mean[t] * area[c][t] / total[t] for t in total)
            gha += mean["fishing"] * FISHING.get(c, 0) / 100
            gha += sum(state[y]["built"] * share[y][c] for y in years) / len(years)
            rows[c] = {"people": round(sum(state[y]["people"] * share[y][c] for y in years) / len(years)),
                       "capacity_gha": round(gha)}
        assert abs(sum(r["capacity_gha"] for r in rows.values()) - mean["capacity"]) < 50
        out.append({"id": f"{start}s", "from": years[0], "to": years[-1],
                    "footprint": round(mean["footprint"], 2), "low_gha": round(mean["low"]),
                    "high_gha": round(mean["high"]), "regions": rows})
    yearly = [[y, s["people"], round(s["capacity"]), s["footprint"]] for y, s in state.items()]
    return out, yearly


def outlines(regions, width=460):
    """Simplified SVG paths and label positions."""
    codes = list(regions)
    x0, y0, x1, y1 = shapely.total_bounds([regions[c][1] for c in codes])
    k = width / (x1 - x0)
    rows = []
    for code, geom in zip(codes, shapely.coverage_simplify([regions[c][1] for c in codes], 2500)):
        path = ""
        for p in polygons(geom):
            if p.area < 1.2e7:
                continue
            for r in (p.exterior, *p.interiors):
                path += "M" + "L".join(f"{(x - x0) * k:.1f} {(y1 - y) * k:.1f}"
                                       for x, y in list(r.coords)[:-1]) + "Z"
        c = polylabel(max(polygons(geom), key=lambda p: p.area), 2000)
        rows.append({"region": NAMES[code], "epa_code": code, "x": round((c.x - x0) * k, 1),
                     "y": round((y1 - c.y) * k, 1), "path": path})
    return rows


def main():
    regions = load_regions()
    assert set(regions) == set(NAMES), "Expected California's 13 Level III ecoregions"
    people, cover = population(regions), land_cover(regions)
    totals = {t: sum(c[t] for c in cover.values()) for t in ("cropland", "forest", "grazing")}
    rows = []
    for code, (epa_name, _) in regions.items():
        share = {t: 100 * cover[code][t] / totals[t] for t in totals}
        share["fishing"] = FISHING.get(code, 0)
        share["built"] = 100 * people[code] / STATE_POPULATION
        gha = {f"{t}_gha": round(BIOCAPACITY[t] * share[t] / 100) for t in BIOCAPACITY}
        rows.append({"region": NAMES[code], "epa_code": code, "epa_name": epa_name,
                     "people_now": round(people[code]), **gha, "capacity_gha": sum(gha.values())})
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data/regions.js").write_text("window.REGIONS = " + json.dumps(rows, indent=1) + ";\n")
    (ROOT / "data/shapes.js").write_text("window.SHAPES = " + json.dumps(outlines(regions)) + ";\n")
    by_decade, yearly = decades(regions, people)
    (ROOT / "data/decades.js").write_text(
        "window.DECADES = [\n" + ",\n".join(json.dumps(d) for d in by_decade) + "\n];\n"
        "// Year, residents, capacity in global hectares, California's footprint per person\n"
        "window.YEARLY = [\n" + ",\n".join(json.dumps(r) for r in yearly) + "\n];\n")
    print(f"Wrote {len(rows)} regions")


if __name__ == "__main__":
    main()
