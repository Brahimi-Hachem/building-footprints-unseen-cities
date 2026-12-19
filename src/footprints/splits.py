"""Decide which tiles teach, which ones tune, and which ones judge."""

import csv

from footprints.paths import ROOT

import numpy as np

SPLITS_FILE = ROOT / "splits" / "tiles.csv"


def block_names(city, left, top, tiles_per_side=5):
    """Return one block name per tile. Tiles that sit together share a name.

    `left` and `top` are the corners of the tiles in degrees. All tiles of a
    city have the same size and sit on one regular grid.
    """
    left, top = np.asarray(left), np.asarray(top)
    tile_size = 650 * 0.0000027  # degrees
    column = np.round((left - left.min()) / tile_size).astype(int)
    row = np.round((top.max() - top) / tile_size).astype(int)
    return [
        f"{city}_r{r:02d}_c{c:02d}"
        for r, c in zip(row // tiles_per_side, column // tiles_per_side, strict=True)
    ]


def split_blocks(blocks, val=0.15, test=0.15, seed=0):
    """Give every block to train, val or test. Returns {block: split}."""
    #
    # np.random.seed(seed)
    
    unique = sorted(set(blocks))
    np.random.default_rng(seed).shuffle(unique)
    n_val, n_test = round(len(unique) * val), round(len(unique) * test)
    names = ["val"] * n_val + ["test"] * n_test
    names += ["train"] * (len(unique) - len(names))

    return dict(zip(unique, names, strict=True))


def load_split(split, city=None, open_the_unseen_city=False):
    """Return [(city, number, block), ...] for one split.

    Without a city: Paris and Las Vegas, or Khartoum for "unseen". Shanghai joined later,
    for one experiment, so it only comes when it is asked for by name.
    """
    if split == "unseen" and not open_the_unseen_city:
        raise PermissionError("Khartoum is locked. Open it once, in chapter B8.")
    with open(SPLITS_FILE, newline="", encoding="utf-8") as file:
        rows = [r for r in csv.DictReader(file) if r["split"] == split]
    cities = [city] if city else ["paris", "vegas", "khartoum"]
    return [(r["city"], int(r["number"]), r["block"]) for r in rows if r["city"] in cities]
