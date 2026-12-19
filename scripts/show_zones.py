"""Draw where the Khartoum zones are. One small square is one tile."""

import csv

from footprints.paths import OUTPUTS, image_path
from footprints.zones import ZONES_FILE

import matplotlib.pyplot as plt
import rasterio
from matplotlib.patches import Patch, Rectangle

COLOURS = {"final": "#d1495b", "pool": "#2e8b7f", "dev": "#edae49", "gap": "#c8c8c8"}
NAMES = {"final": "FINAL, locked", "pool": "pool, for training", "dev": "DEV, for choosing"}
NAMES["gap"] = "gap, not used"

fig, ax = plt.subplots(figsize=(6, 9))
with open(ZONES_FILE, newline="", encoding="utf-8") as file:
    rows = list(csv.DictReader(file))
for row in rows:
    with rasterio.open(image_path(row["number"])) as src:
        left, bottom, right, top = src.bounds
    colour = COLOURS[row["zone"]]
    ax.add_patch(Rectangle((left, bottom), right - left, top - bottom, color=colour, lw=0))
ax.autoscale_view()
ax.set_aspect(1 / 0.963)  # one degree east is shorter than one degree north at 15.6 degrees
ax.set_axis_off()
count = {zone: sum(r["zone"] == zone for r in rows) for zone in COLOURS}
handles = [Patch(color=COLOURS[z], label=f"{NAMES[z]} ({count[z]} tiles)") for z in COLOURS]
ax.legend(handles=handles, loc="upper right", bbox_to_anchor=(0.45, 1), frameon=False)
fig.savefig(OUTPUTS / "zones.png", dpi=90, bbox_inches="tight")
print("saved outputs/zones.png")
