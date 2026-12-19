from footprints.vectorize import mask_to_polygons

import numpy as np
import pytest
from rasterio.transform import from_origin

# 0.0000027 degrees per pixel near Khartoum, like the real tiles
GRID = from_origin(32.5, 15.6, 0.0000027, 0.0000027)


def empty_mask():
    return np.zeros((100, 100), dtype=bool)


def test_two_separate_squares_give_two_shapes_in_metres():
    mask = empty_mask()
    mask[10:30, 10:30] = True
    mask[50:70, 50:90] = True
    result = mask_to_polygons(mask, GRID, "EPSG:4326")
    assert result.crs.to_epsg() == 32636
    # 20 x 20 pixels, each about 0.299 m high and 0.289 m wide
    assert sorted(result["area_m2"]) == pytest.approx([34.6, 69.2], abs=0.5)


def test_squares_that_touch_become_one_shape():
    mask = empty_mask()
    mask[10:30, 10:30] = True
    mask[10:30, 30:50] = True
    assert len(mask_to_polygons(mask, GRID, "EPSG:4326")) == 1


def test_small_shapes_are_dropped():
    mask = empty_mask()
    mask[10:30, 10:30] = True
    mask[50:53, 50:53] = True
    assert len(mask_to_polygons(mask, GRID, "EPSG:4326", min_area_m2=5)) == 1


def test_simplify_removes_the_stairs_and_keeps_the_area():
    mask = np.array(
        [[60 <= r + c <= 120 and abs(r - c) < 25 for c in range(100)] for r in range(100)]
    )
    stairs = mask_to_polygons(mask, GRID, "EPSG:4326").geometry.iloc[0]
    smooth = mask_to_polygons(mask, GRID, "EPSG:4326", simplify_m=0.5).geometry.iloc[0]
    assert len(smooth.exterior.coords) < len(stairs.exterior.coords) / 5
    assert smooth.area == pytest.approx(stairs.area, rel=0.03)


def test_an_empty_mask_gives_an_empty_table():
    result = mask_to_polygons(empty_mask(), GRID, "EPSG:4326", min_area_m2=5, simplify_m=0.5)
    assert len(result) == 0
