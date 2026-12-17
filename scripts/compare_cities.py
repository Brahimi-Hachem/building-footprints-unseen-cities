"""Compare cities in numbers: light, buildings and pixel shape. Writes one picture."""

import math
import sys

from footprints.geo import add_area_m2
from footprints.paths import OUTPUTS, image_path, label_path, tile_numbers

import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import rasterio

cities = sys.argv[1:] or ["paris", "vegas"]
fig, axes = plt.subplots(1, 3, figsize=(15, 4), sharey=True)
for city in cities:
    rng = np.random.default_rng(0)
    chosen = rng.choice(tile_numbers(city), 60, replace=False)
    pixels, areas, counts = [], [], []
    for number in chosen:
        with rasterio.open(image_path(number, city)) as src:
            image, middle = src.read(), (src.bounds.bottom + src.bounds.top) / 2
        has_data = image.sum(axis=0) > 0
        pixels.append(image[:, has_data][:, ::50])
        buildings = add_area_m2(gpd.read_file(label_path(number, city)))
        areas.append(buildings["area_m2"])
        counts.append(len(buildings))
    pixels, areas = np.concatenate(pixels, axis=1), np.concatenate(areas)
    high = 0.0000027 * 111_320
    print(f"{city}: pixel {high:.2f} m high, {high * math.cos(math.radians(middle)):.2f} m wide")
    print(f"  median red, green, blue: {np.median(pixels, axis=1).round().astype(int)}")
    print(f"  buildings per tile: median {np.median(counts):.0f}, most {max(counts)}")
    print(f"  building area: median {np.median(areas):.0f} m2")
    for ax, band, name in zip(axes, pixels, ["red", "green", "blue"], strict=True):
        ax.hist(band, bins=np.arange(0, 2001, 25), density=True, histtype="step", label=city)
        ax.set_title(name)
axes[0].legend()
OUTPUTS.mkdir(exist_ok=True)
fig.savefig(OUTPUTS / "compare_cities.png", dpi=80, bbox_inches="tight")
print("saved outputs/compare_cities.png")