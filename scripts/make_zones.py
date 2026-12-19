"""Write splits/khartoum_zones.csv. It only looks at where tiles are, not at their content."""

import csv

from footprints.paths import image_path, tile_numbers
from footprints.splits import block_names
from footprints.zones import ZONES_FILE, deal_quarters, open_gaps

import numpy as np
import rasterio

numbers = tile_numbers("khartoum")
corners = []
for number in numbers:
    with rasterio.open(image_path(number)) as src:
        corners.append((src.bounds.left, src.bounds.top, src.width * src.res[0]))
left, top, size = np.array(corners).T
blocks = block_names("khartoum", left, top)
quarters = block_names("khartoum", left, top, tiles_per_side=10)
rows = np.round((top.max() - top) / size).astype(int).tolist()
columns = np.round((left - left.min()) / size).astype(int).tolist()

zone_of = deal_quarters(quarters)
zones = open_gaps(list(zip(rows, columns, strict=True)), [zone_of[q] for q in quarters])
for zone in ("dev", "pool", "final", "gap"):
    inside = [i for i, z in enumerate(zones) if z == zone]
    n_blocks, n_quarters = len({blocks[i] for i in inside}), len({quarters[i] for i in inside})
    print(f"{zone:<6}{len(inside):5d} tiles {n_blocks:4d} blocks {n_quarters:3d} quarters")

if ZONES_FILE.exists():
    raise SystemExit("splits/khartoum_zones.csv exists. The zones are fixed, nothing written.")
with open(ZONES_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow(["number", "block", "zone"])
    writer.writerows(zip(numbers, blocks, zones, strict=True))
print("saved", len(zones), "tiles")
