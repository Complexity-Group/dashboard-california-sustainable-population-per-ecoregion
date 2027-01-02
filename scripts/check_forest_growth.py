"""Check the statewide forest surveys against a wood balance (optional, changes no file).

Net growth between two dates is the change in standing timber plus the wood cut in between. This
treats every period alike, and it includes all natural deaths, because dead trees leave the stock."""
import csv
from pathlib import Path

import numpy as np

RAW = Path(__file__).resolve().parent.parent / "source-files"
# Cubic feet of timber removed per board foot harvested. Estimates from the removals that the Forest
# Service reports for 1965, 1976, 1996 and 2006 (WO-GTR-97, table 35) and the harvests before them
RATIO = {1965: 0.167, 1976: 0.172, 1994: 0.208, 2006: 0.25}


def read(name):
    with open(RAW / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def main():
    stock = {int(r["year"]): (float(r["growing_stock_million_cubic_feet"]),
                              float(r["timberland_thousand_acres"])) for r in read("timber_stock_california.csv")}
    harvest = {int(r["year"]): float(r["harvest_million_board_feet"]) for r in read("timber_harvest_california.csv")}
    surveys = {r["used"]: {} for r in read("forest_growth_statewide.csv")}
    for r in read("forest_growth_statewide.csv"):
        surveys[r["used"]][int(r["year"])] = float(r["net_growth_million_cubic_feet"])
    used = surveys["yes"]
    print("Net growth, million cubic feet a year")
    for a, b in ((1953, 1977), (1977, 1997), (1987, 1997), (1997, 2017)):
        years = range(a, b)
        cut = np.mean([harvest[y] * np.interp(y, list(RATIO), list(RATIO.values())) for y in years])
        (s0, a0), (s1, a1) = stock[a], stock[b]
        plain = (s1 - s0) / (b - a) + cut
        # The same, as if the area of timberland had not changed
        same_land = (s1 / a1 - s0 / a0) * (a0 + a1) / 2 / (b - a) + cut
        survey = np.mean([np.interp(y, list(used), list(used.values())) for y in years])
        print(f"{a} to {b}: balance {min(plain, same_land):.0f} to {max(plain, same_land):.0f}, "
              f"surveys used {survey:.0f}")
    print("Surveys left out:", surveys["no"])


if __name__ == "__main__":
    main()
