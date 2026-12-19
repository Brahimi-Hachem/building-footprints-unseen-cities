"""Cut Khartoum into zones: one to choose with, one to learn from, one that judges."""

import csv

from footprints.paths import ROOT

import numpy as np

ZONES_FILE = ROOT / "splits" / "khartoum_zones.csv"
SHARES = {"final": 0.40, "pool": 0.35, "dev": 0.25}


def deal_quarters(quarters, seed=0):
    """Give every quarter to one zone. Returns {quarter: zone}.

    `quarters` has one name per tile. The quarters are shuffled, and each one goes to the
    zone that is furthest behind its share of the tiles.
    """
    names, sizes = np.unique(quarters, return_counts=True)
    have = dict.fromkeys(SHARES, 0)
    chosen = {}
    for i in np.random.default_rng(seed).permutation(len(names)):
        zone = max(SHARES, key=lambda z: SHARES[z] - have[z] / sizes.sum())
        chosen[str(names[i])] = zone
        have[zone] += sizes[i]
    return chosen


def open_gaps(positions, zones):
    """Turn tiles that touch another zone into "gap", also when only the corners touch.

    `positions` has one (row, column) per tile. FINAL keeps all its tiles. DEV steps back
    from FINAL, and the pool steps back from both.
    """
    zone_at = dict(zip(positions, zones, strict=True))
    steps_back_from = {"final": set(), "dev": {"final"}, "pool": {"final", "dev"}}
    result = []
    for (row, column), zone in zip(positions, zones, strict=True):
        around = {zone_at.get((row + r, column + c)) for r in (-1, 0, 1) for c in (-1, 0, 1)}
        result.append("gap" if around & steps_back_from[zone] else zone)
    return result


def load_zone(zone, open_the_final_zone=False):
    """Return [("khartoum", number, block), ...] for one zone."""
    if zone == "final" and not open_the_final_zone:
        raise PermissionError("FINAL is locked. Open it once, when every choice is made.")
    with open(ZONES_FILE, newline="", encoding="utf-8") as file:
        rows = [r for r in csv.DictReader(file) if r["zone"] == zone]
    return [("khartoum", int(r["number"]), r["block"]) for r in rows]
