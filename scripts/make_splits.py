"""Write splits/tiles.csv: one line per tile, with its block and its split."""

import csv
from collections import Counter

from footprints.paths import image_path, tile_numbers
from footprints.splits import SPLITS_FILE, block_names, split_blocks

import rasterio

rows = []
for city in ("paris", "vegas", "khartoum", "shanghai"):
    numbers = tile_numbers(city)
    corners = []
    for number in numbers:
        with rasterio.open(image_path(number, city)) as src:
            corners.append((src.bounds.left, src.bounds.top))
    left, top = zip(*corners, strict=True)
    blocks = block_names(city, left, top)
    chosen = dict.fromkeys(blocks, "unseen") if city == "khartoum" else split_blocks(blocks)
    rows += [(city, n, b, chosen[b]) for n, b in zip(numbers, blocks, strict=True)]

    tiles = Counter(chosen[b] for b in blocks)
    for split, n_blocks in sorted(Counter(chosen.values()).items()):
        print(f"{city:<9}{split:<7}{n_blocks:4d} blocks {tiles[split]:5d} tiles")

SPLITS_FILE.parent.mkdir(exist_ok=True)
with open(SPLITS_FILE, "w", newline="", encoding="utf-8") as file:
    writer = csv.writer(file, lineterminator="\n")
    writer.writerow(["city", "number", "block", "split"])
    writer.writerows(rows)
print("saved", len(rows), "tiles")