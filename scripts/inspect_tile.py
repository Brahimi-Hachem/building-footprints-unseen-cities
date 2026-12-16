"""Print the facts about one image and its labels."""

import sys

from footprints.paths import image_path, label_path

import geopandas as gpd
import rasterio

number = sys.argv[1] if len(sys.argv) > 1 else "134"

with rasterio.open(image_path(number)) as src:
    image = src.read()
    print("bands, rows, cols:", image.shape)
    print("number type:      ", image.dtype)
    print("CRS:              ", src.crs)
    print("pixel size:       ", src.res)
    print("bounds:           ", tuple(round(v, 6) for v in src.bounds))
    print("colour tags:      ", [c.name for c in src.colorinterp])
for i, band in enumerate(image, start=1):
    print(f"band {i}: min {band.min()}, mean {band.mean():.0f}, max {band.max()}")

labels = gpd.read_file(label_path(number))
print("buildings:        ", len(labels))
print("label CRS:        ", labels.crs)
print("shape types:      ", labels.geom_type.value_counts().to_dict())
print("columns:          ", list(labels.columns))
