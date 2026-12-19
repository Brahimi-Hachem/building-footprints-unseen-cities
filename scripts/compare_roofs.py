"""How different are roofs and ground in each city, as the network sees them?

Paris, Las Vegas and Shanghai: training tiles. Khartoum: DEV tiles only.
"""

import sys

from footprints.masks import IGNORE
from footprints.paths import OUTPUTS
from footprints.splits import load_split
from footprints.tiles import read_tile
from footprints.zones import load_zone

import matplotlib.pyplot as plt
import numpy as np

cities = sys.argv[1:] or ["vegas", "paris", "khartoum"]
fig, axes = plt.subplots(1, len(cities), figsize=(5 * len(cities), 3.5), sharey=True)
for ax, city in zip(axes, cities, strict=True):
    tiles = load_zone("dev") if city == "khartoum" else load_split("train", city)
    order = np.random.default_rng(0).permutation(len(tiles))
    roofs, grounds, steps, noise = [], [], [], []
    for i in order:
        picture, mask = read_tile(city, tiles[i][1])
        if (mask == 1).sum() < 5000 or (mask == IGNORE).mean() > 0.5:
            continue  # too little to compare
        grey = picture.mean(axis=2)
        roof, ground = grey[mask == 1], grey[mask == 0]
        roofs.append(roof[::50])
        grounds.append(ground[::50])
        steps.append(roof.mean() - ground.mean())
        noise.append(ground.std())
        if len(steps) == 150:
            break
    steps, noise = np.array(steps), np.array(noise)
    print(
        f"{city:<9} {len(steps)} tiles | roof minus ground: median {np.median(steps):+.0f}, "
        f"roofs brighter in {np.mean(steps > 0):.0%} of tiles | "
        f"step divided by ground variation: {np.median(np.abs(steps) / noise):.2f}"
    )
    for values, name in ((np.concatenate(roofs), "roofs"), (np.concatenate(grounds), "ground")):
        ax.hist(values, bins=np.arange(0, 257, 8), density=True, histtype="step", label=name)
    ax.set_title(city)
    ax.set_xlabel("brightness after the stretch")
axes[0].legend()
fig.savefig(OUTPUTS / "compare_roofs.png", dpi=80, bbox_inches="tight")
print("saved outputs/compare_roofs.png")
