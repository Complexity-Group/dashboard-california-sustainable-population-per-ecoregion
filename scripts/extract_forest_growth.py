"""Work out measured forest growth in each ecoregion from the US Forest Service's inventory.

    pip install numpy pandas shapely pyproj rasterio openpyxl
    python scripts/extract_forest_growth.py FOLDER

FOLDER holds CA_POP_STRATUM.csv, CA_POP_PLOT_STRATUM_ASSGN.csv, CA_PLOT.csv and CA_TREE_GRM_COMPONENT.csv,
from https://apps.fs.usda.gov/fia/datamart/. Writes source-files/forest_growth_by_region.csv.

Each inventory averages about ten years of plots, each measured twice about ten years apart. Net growth is
growth less natural deaths of merchantable trees on all forest land. Plot positions in the public files are
moved slightly, mostly by less than a mile.
"""
import csv
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import shapely

from build_data import ALBERS, NAMES, RAW, load_regions, projector


def main(folder):
    def read(table, cols):
        return pd.read_csv(Path(folder) / f"CA_{table}.csv", usecols=cols, low_memory=False)

    strata = read("POP_STRATUM", ["CN", "EVALID", "EXPNS", "P2POINTCNT", "ADJ_FACTOR_MACR", "ADJ_FACTOR_SUBP",
                                  "ADJ_FACTOR_MICR"]).rename(columns={"CN": "STRATUM_CN"})
    assigned = read("POP_PLOT_STRATUM_ASSGN", ["STRATUM_CN", "PLT_CN", "EVALID"])
    plots = read("PLOT", ["CN", "LAT", "LON"]).rename(columns={"CN": "PLT_CN"})
    size, grow, died = "SUBP_SUBPTYP_GRM_GS_FOREST", "SUBP_TPAGROW_UNADJ_GS_FOREST", "SUBP_TPAMORT_UNADJ_GS_FOREST"
    trees = read("TREE_GRM_COMPONENT", ["PLT_CN", size, grow, died, "GROWCFGS_FOREST", "MORTCFGS_FOREST"])

    regions = load_regions()
    points = shapely.points(*projector(4269, ALBERS)(plots.LON.values, plots.LAT.values))
    code = np.zeros(len(plots), int)
    for c, (_, geom) in regions.items():
        shapely.prepare(geom)
        code[shapely.contains(geom, points)] = c
    for i in np.flatnonzero(code == 0):
        code[i] = min(regions, key=lambda c: regions[c][1].distance(points[i]))
    plots["code"] = code

    rows = []
    for evalid in sorted(strata.EVALID.unique()):
        if evalid % 100 != 3:  # the evaluations made for growth, removals and deaths
            continue
        base = assigned[assigned.EVALID == evalid].merge(strata.drop(columns="EVALID"), on="STRATUM_CN")
        m = base.merge(trees, on="PLT_CN").merge(plots, on="PLT_CN")
        if not len(m):
            continue
        adj = m.ADJ_FACTOR_SUBP.where(m[size] == 1, m.ADJ_FACTOR_MICR.where(
            m[size] == 2, m.ADJ_FACTOR_MACR.where(m[size] == 3, 0)))
        m["net"] = (m[grow] * m.GROWCFGS_FOREST * adj).fillna(0)
        m["dead"] = (m[died] * m.MORTCFGS_FOREST * adj).fillna(0)
        for c in [0, *NAMES]:
            part = m if c == 0 else m[m.code == c]
            # Plots without trees count as zero in the mean and spread of their stratum
            y = part.groupby(["STRATUM_CN", "PLT_CN"]).net.sum().reset_index()
            s = y.groupby("STRATUM_CN").net.agg(a="sum", b=lambda v: (v ** 2).sum()).reset_index().merge(strata, on="STRATUM_CN")
            n = s.P2POINTCNT
            spread = (s.b - s.a ** 2 / n) / (n - 1).clip(lower=1)
            error = np.sqrt(((s.EXPNS * n) ** 2 * spread / n).sum())
            rows.append([2000 + evalid // 100 % 100, c, NAMES.get(c, "California"),
                         round((part.net * part.EXPNS).sum() / 1e6, 1), round((part.dead * part.EXPNS).sum() / 1e6, 1),
                         round(error / 1e6, 1)])
    with open(RAW / "forest_growth_by_region.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["inventory_year", "epa_code", "ecoregion", "net_growth_million_cubic_feet",
                    "natural_deaths_million_cubic_feet", "standard_error_net_growth"])
        w.writerows(rows)


if __name__ == "__main__":
    main(sys.argv[1])
