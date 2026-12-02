"""Replay the published mass comparison using four version-pinned author tables."""

import argparse
import csv
from decimal import Decimal
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def mass(rows, column):
    return sum(Decimal(row[column]) for row in rows if row[column])


def replay(directory):
    provenance = json.loads((HERE / "sources.json").read_text(encoding="utf-8"))
    tables = {}
    for name, expected in provenance["archive"]["files"].items():
        path = directory / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(f"Source version differs for {name}.")
        with path.open(newline="", encoding="utf-8") as rows:
            tables[name] = list(csv.DictReader(rows))
    land = mass(tables["wild_land_mammal_biomass.csv"], "biomass_g") / 10**12
    orders = mass(tables["results_grouped_by_order.csv"], "biomass_g") / 10**12
    if abs(orders - land) > Decimal("0.00000001"):
        raise ValueError("The independent land totals disagree at the stated tolerance.")
    sea = mass(tables["wild_marine_biomass.csv"], "biomass_Mt")
    domestic = {r["Item"]: Decimal(r["biomass_Mt"]) for r in tables["human_and_domesticated.csv"]}
    wild = land + sea
    if not wild > domestic["Sheep"] > land or not wild > domestic["Dog"]:
        raise ValueError("The recorded ordering did not reproduce.")
    return {
        "unit": "million tonnes wet mass", "wildLand": f"{land:.2f}", "wildMarine": f"{sea:.2f}",
        "allWild": f"{wild:.2f}", "sheep": f"{domestic['Sheep']:.2f}", "dogs": f"{domestic['Dog']:.2f}",
        "allWildToSheep": f"{wild / domestic['Sheep']:.2f}", "allWildToDogs": f"{wild / domestic['Dog']:.2f}",
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, default=HERE / "inputs")
    args = parser.parse_args()
    print(json.dumps(replay(args.inputs), indent=2))
