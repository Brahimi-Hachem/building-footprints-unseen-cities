from footprints.masks import make_mask

import geopandas as gpd
import numpy as np
from rasterio.transform import from_origin
from shapely.geometry import Polygon, box

GRID = from_origin(0, 6, 1, 1)  # 6 x 6 pixels of 1 x 1, top left corner at (0, 6)
ALL_REAL = np.ones((6, 6), dtype=bool)


def shapes(*polygons):
    return gpd.GeoDataFrame(geometry=list(polygons), crs=32631)


def test_a_square_becomes_the_right_pixels():
    mask = make_mask(shapes(box(1, 2, 4, 5)), GRID, ALL_REAL)
    assert mask.dtype == np.uint8
    assert mask.sum() == 9
    assert mask[1:4, 1:4].all()


def test_only_pixels_with_their_centre_inside_count():
    assert make_mask(shapes(box(1.6, 2, 4, 5)), GRID, ALL_REAL).sum() == 6


def test_a_courtyard_stays_ground():
    ring = Polygon(box(0, 0, 5, 5).exterior.coords, [box(2, 2, 3, 3).exterior.coords])
    assert make_mask(shapes(ring), GRID, ALL_REAL).sum() == 24


def test_a_tile_without_buildings_is_all_ground():
    assert make_mask(shapes(), GRID, ALL_REAL).tolist() == np.zeros((6, 6)).tolist()


def test_pixels_without_image_are_marked_255_and_the_rest_stays():
    has_data = ALL_REAL.copy()
    has_data[:, 3:] = False
    mask = make_mask(shapes(box(1, 2, 4, 5)), GRID, has_data)
    assert mask.shape == (6, 6)
    assert (mask[:, 3:] == 255).all()
    assert (mask[:, :3] == 1).sum() == 6