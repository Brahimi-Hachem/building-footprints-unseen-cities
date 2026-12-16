"""Draw one image with its labels, raw and stretched side by side."""

import sys

from footprints.paths import ROOT, image_path, label_path
from footprints.viewing import stretch_to_uint8

import geopandas as gpd
import matplotlib.pyplot as plt
import rasterio
from rasterio.plot import plotting_extent

number = sys.argv[1] if len(sys.argv) > 1 else "134"
with rasterio.open(image_path(number)) as src:
    image = src.read()
    extent = plotting_extent(src)
labels = gpd.read_file(label_path(number))

raw = (image / 65535).transpose(1, 2, 0)  # matplotlib wants (rows, cols, bands)
stretched = stretch_to_uint8(image).transpose(1, 2, 0)

fig, axes = plt.subplots(1, 3, figsize=(18, 6))
pictures = [(raw, "raw"), (stretched, "stretched"), (stretched, f"{len(labels)} labels")]
for ax, (picture, title) in zip(axes, pictures, strict=True):
    ax.imshow(picture, extent=extent)
    ax.set_title(title)
    ax.set_axis_off()
if len(labels):
    labels.boundary.plot(ax=axes[2], color="yellow", linewidth=1.2)

out = ROOT / "outputs" / f"tile_{number}.png"
out.parent.mkdir(exist_ok=True)
fig.savefig(out, dpi=80, bbox_inches="tight")
print("saved", out.relative_to(ROOT))
