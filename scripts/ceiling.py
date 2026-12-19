"""Score the human masks as if a perfect network had painted them."""

import sys

from footprints.evaluation import load_labels
from footprints.paths import image_path
from footprints.scoring import f1_score, match_buildings
from footprints.splits import load_split
from footprints.tiles import read_tile
from footprints.vectorize import mask_to_polygons

import rasterio

unseen = "--open-the-unseen-city" in sys.argv
for city in ["khartoum"] if unseen else ["paris", "vegas"]:
    matches = drawn = real = 0
    tiles = load_split("unseen" if unseen else "val", city, open_the_unseen_city=unseen)
    for _, number, _ in tiles:
        with rasterio.open(image_path(number, city)) as src:
            transform, crs = src.transform, src.crs
        shapes = mask_to_polygons(read_tile(city, number)[1] == 1, transform, crs)
        labels = load_labels(city, number, shapes.crs)
        matches += len(match_buildings(shapes.geometry.values, labels.geometry.values))
        drawn += len(shapes)
        real += len(labels)
    print(
        f"{city}: {real} real buildings, {drawn} shapes, F1 {f1_score(matches, drawn, real)[2]:.3f}"
    )
