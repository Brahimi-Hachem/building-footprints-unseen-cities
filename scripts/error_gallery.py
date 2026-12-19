"""Draw tiles with every shape coloured: found, invented or missed.

In Khartoum it shows tiles of the DEV zone only. Nobody looks at FINAL.
"""

import csv
import json
import sys

from footprints.evaluation import score_tile
from footprints.paths import OUTPUTS, RESULTS, image_path
from footprints.tiles import read_tile
from footprints.zones import load_zone

import matplotlib.pyplot as plt
import rasterio
from matplotlib.lines import Line2D

run, split = sys.argv[1], sys.argv[2]
recipe = json.loads((RESULTS / f"recipe_{run}.json").read_text(encoding="utf-8"))
with open(RESULTS / f"{run}_{split}.csv", encoding="utf-8") as file:
    rows = [r for r in csv.DictReader(file) if int(r["real"]) >= 10]
if split == "unseen":
    dev = {number for _, number, _ in load_zone("dev")}
    rows = [r for r in rows if int(r["number"]) in dev]
for r in rows:
    r["f1"] = 2 * int(r["matches"]) / (int(r["drawn"]) + int(r["real"]))
rows.sort(key=lambda r: r["f1"])
# fixed positions in the sorted list, so nobody picks pretty ones: worst, quarter, middle, best
chosen = [rows[round(q * (len(rows) - 1))] for q in (0, 0.1, 0.25, 0.5, 0.75, 1)]

fig, axes = plt.subplots(2, 3, figsize=(18, 12))
for ax, r in zip(axes.flat, chosen, strict=True):
    city, number = r["city"], int(r["number"])
    predicted, real, pairs = score_tile(run, city, number, recipe)
    with rasterio.open(image_path(number, city)) as src:
        bounds, crs = src.bounds, src.crs
    ax.imshow(
        read_tile(city, number)[0], extent=(bounds.left, bounds.right, bounds.bottom, bounds.top)
    )
    found_p, found_r = {p for p, _, _ in pairs}, {r for _, r, _ in pairs}
    groups = [
        (real[~real.index.isin(found_r)], "red"),
        (predicted[~predicted.index.isin(found_p)], "orange"),
        (predicted[predicted.index.isin(found_p)], "lime"),
    ]
    for shapes, colour in groups:
        if len(shapes):
            shapes.to_crs(crs).boundary.plot(ax=ax, color=colour, linewidth=1.3)
    ax.set_xlim(bounds.left, bounds.right)
    ax.set_ylim(bounds.bottom, bounds.top)
    ax.set_title(f"{city} {number}: F1 {r['f1']:.2f}")
    ax.set_axis_off()
labels = [("lime", "found"), ("orange", "drawn, no match"), ("red", "real, missed")]
fig.legend(
    handles=[Line2D([], [], color=c, label=t) for c, t in labels], loc="lower center", ncol=3
)
fig.savefig(OUTPUTS / f"gallery_{run}_{split}.png", dpi=70, bbox_inches="tight")
print("saved", f"outputs/gallery_{run}_{split}.png", [(r["city"], r["number"]) for r in chosen])
