"""Write splits/local_draws.csv: which pool tiles each draw uses, in which order."""

import csv

from footprints.curve import draw_tiles
from footprints.masks import IGNORE
from footprints.paths import ROOT
from footprints.tiles import read_tile
from footprints.zones import load_zone

DRAWS_FILE = ROOT / "splits" / "local_draws.csv"

pool = [number for _, number, _ in load_zone("pool")]
# only the image decides here, never the labels
useful = [n for n in pool if (read_tile("khartoum", n)[1] != IGNORE).mean() >= 0.5]
print(f"{len(pool)} pool tiles, {len(useful)} with an image on at least half of the area")

if DRAWS_FILE.exists():
    raise SystemExit("splits/local_draws.csv exists. The draws are fixed, nothing written.")
with open(DRAWS_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow(["draw", "place", "number"])
    for draw, numbers in enumerate(draw_tiles(useful)):
        writer.writerows((draw, place, number) for place, number in enumerate(numbers))
print("saved", DRAWS_FILE.name)
