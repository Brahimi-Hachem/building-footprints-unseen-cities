"""Draw a few tiles with their masks on top, to check them by eye."""

from footprints.paths import OUTPUTS
from footprints.tiles import read_tile

import matplotlib.pyplot as plt
import numpy as np

TILES = [("paris", 102), ("paris", 203), ("vegas", 154)]

fig, axes = plt.subplots(len(TILES), 3, figsize=(12, 12))
for row, (city, number) in zip(axes, TILES, strict=True):
    picture, mask = read_tile(city, number)
    painted = picture.copy()
    painted[mask == 1] = painted[mask == 1] // 2 + np.array([127, 0, 0], dtype=np.uint8)
    grey = np.where(mask == 255, 128, mask * 255)  # ground black, building white, no image grey
    row[0].imshow(picture)
    row[1].imshow(grey, cmap="gray", vmin=0, vmax=255)
    row[2].imshow(painted)
    row[0].set_title(f"{city} {number}", loc="left")
    for ax in row:
        ax.set_axis_off()
OUTPUTS.mkdir(exist_ok=True)
fig.savefig(OUTPUTS / "masks.png", dpi=80, bbox_inches="tight")
print("saved outputs/masks.png")