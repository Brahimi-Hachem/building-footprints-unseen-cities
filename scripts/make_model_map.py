"""Write the files of web/model.html: one Khartoum block, two models and the human labels.

Before: the model that never saw Khartoum. After: a model that also learned from 100 pool tiles.
Only tiles of the DEV zone can appear on the map. No model trained on them.
"""

import csv
import json
from collections import defaultdict

from footprints.evaluation import score_tile
from footprints.masks import IGNORE
from footprints.paths import RESULTS, WEB_DATA, image_path
from footprints.tiles import read_tile
from footprints.zones import load_zone

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
import shapely
from PIL import Image

# Blocks we do not show. Look at the street map first, then add yours.
SKIP = {"khartoum_r13_c07", "khartoum_r18_c08"}


def read_json(name):
    return json.loads((RESULTS / name).read_text(encoding="utf-8"))


def block_f1(rows):
    matches, drawn, real = (sum(int(r[k]) for r in rows) for k in ("matches", "drawn", "real"))
    return 2 * matches / (drawn + real)


# Two rules pick what is shown, not a person.
# The block: the full DEV block where the first model is closest to its score on the whole city.
city = read_json("unet_unseen.json")["cities"]["khartoum"]
dev = {number for _, number, _ in load_zone("dev")}
blocks = defaultdict(list)
with open(RESULTS / "unet_unseen.csv", encoding="utf-8") as file:
    for row in csv.DictReader(file):
        if int(row["number"]) in dev and row["block"] not in SKIP:
            blocks[row["block"]].append(row)
full = [rows for rows in blocks.values() if len(rows) >= 15]
chosen = min(full, key=lambda rows: abs(block_f1(rows) - city["f1"]))
numbers = [int(row["number"]) for row in chosen]

# The second model: of the five trained with 100 tiles, the one in the middle on FINAL.
curve = read_json("curve_final.json")
each = curve["points"]["100"]["f1_per_draw"]
after = f"local_100_{each.index(sorted(each)[len(each) // 2])}"
models = {"before": ("unet", "unet"), "after": (after, curve["winner"])}

corners = []
for number in numbers:
    with rasterio.open(image_path(number)) as src:
        corners.append((src.bounds.left, src.bounds.top, number))
size = 650 * 0.0000027
left, top = min(c[0] for c in corners), max(c[1] for c in corners)
columns = round((max(c[0] for c in corners) - left) / size) + 1
lines = round((top - min(c[1] for c in corners)) / size) + 1
picture = np.zeros((lines * 650, columns * 650, 4), dtype=np.uint8)
for x, y, number in corners:
    row, column = round((top - y) / size) * 650, round((x - left) / size) * 650
    colours, mask = read_tile("khartoum", number)
    window = picture[row : row + 650, column : column + 650]
    window[:, :, :3] = colours
    window[:, :, 3] = np.where(mask == IGNORE, 0, 255)  # see-through where no image exists
Image.fromarray(picture).save(WEB_DATA / "block.webp", quality=80)

shapes, block_scores = defaultdict(list), {}
for name, (run, recipe_of) in models.items():
    counts = np.zeros(3, dtype=int)
    for number in numbers:
        predicted, real, pairs = score_tile(
            run, "khartoum", number, read_json(f"recipe_{recipe_of}.json")
        )
        found = {p for p, _, _ in pairs}
        predicted["found"] = [i in found for i in predicted.index]
        shapes[name].append(predicted[["area_m2", "found", "geometry"]].to_crs(4326))
        if name == "before":  # the human labels are the same for both models
            real["area_m2"] = real.area.round(1)
            shapes["real"].append(real[["area_m2", "geometry"]].to_crs(4326))
        counts += (len(pairs), len(predicted), len(real))
    block_scores[name] = round(float(2 * counts[0] / (counts[1] + counts[2])), 3)

for name, tables in shapes.items():
    table = gpd.GeoDataFrame(pd.concat(tables, ignore_index=True), crs=4326)
    if "found" in table:
        table["found"] = table["found"].astype(bool)  # as text, "False" would count as true
    table["geometry"] = shapely.force_2d(table.geometry.values)
    table.to_file(WEB_DATA / f"{name}.geojson", driver="GeoJSON", COORDINATE_PRECISION=6)
    print(name, len(table), "shapes")


def score_row(name, role, f1, interval):
    return {"name": name, "role": role, "f1": f1, "low": interval[0], "high": interval[1]}


home = read_json("unet_test.json")["cities"]
facts = {"left": left, "top": top}
facts |= {"right": left + columns * size, "bottom": top - lines * size}
facts |= {"block": chosen[0]["block"], "block_f1": block_scores, "after": after}
facts["cities"] = [
    score_row(name, role, c["f1"], c["f1_interval_95"])
    for name, role, c in (
        ("Las Vegas", "training city, new blocks", home["vegas"]),
        ("Paris", "training city, new blocks", home["paris"]),
        ("Khartoum", "never seen, whole city", city),
    )
]
facts["khartoum"] = [
    score_row(name, role, curve["points"][point]["f1"], curve["points"][point]["interval_95"])
    for name, role, point in (
        ("First model", "no Khartoum tiles", "part_b"),
        ("Best of three new trainings", "no Khartoum tiles", "0"),
        ("After 25 local tiles", "average of 5 draws", "25"),
        ("After 50 local tiles", "average of 5 draws", "50"),
        ("After 100 local tiles", "average of 5 draws", "100"),
    )
]
facts["final_tiles"] = curve["tiles"]
(WEB_DATA / "block.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
print("block", facts["block"], block_scores, "| after:", after)
