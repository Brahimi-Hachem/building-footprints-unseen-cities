"""Turn building polygons into pixels."""

import numpy as np
from rasterio.features import rasterize

IGNORE = 255  # no image here: never learn from this pixel, never judge it


def make_mask(buildings, transform, has_data):
    """Return a uint8 mask: 1 building, 0 ground, 255 no image.

    `has_data` is a (rows, cols) array of True and False.
    """
    shapes = [(shape, 1) for shape in buildings.geometry if shape and not shape.is_empty]
    if shapes:
        mask = rasterize(shapes, has_data.shape, transform=transform, fill=0, dtype="uint8")
    else:
        mask = np.zeros(has_data.shape, dtype=np.uint8)
    mask[~has_data] = IGNORE
    return mask
