from footprints.geo import add_area_m2, prepare_for_web, utm_epsg

import geopandas as gpd
import pytest
from shapely.geometry import Polygon, box


def hundred_metre_square():
    square = box(450_000, 1_720_000, 450_100, 1_720_100)  # metres, UTM 36N, Khartoum
    return gpd.GeoDataFrame({"partialBuilding": [0.0]}, geometry=[square], crs=32636).to_crs(4326)


def test_utm_zone():
    assert utm_epsg(32.5, 15.5) == 32636  # Khartoum
    assert utm_epsg(3.06, 36.75) == 32631  # Algiers
    assert utm_epsg(-46.6, -23.5) == 32723  # Sao Paulo, south of the equator
    assert utm_epsg(180, 10) == 32660  # the last zone, not 61


def test_area_is_in_square_metres():
    result = add_area_m2(hundred_metre_square())
    assert result["area_m2"].iloc[0] == pytest.approx(10_000, rel=0.001)


def test_area_keeps_the_crs_and_the_input():
    buildings = hundred_metre_square()
    result = add_area_m2(buildings)
    assert result.crs == buildings.crs
    assert "area_m2" not in buildings.columns


def test_area_needs_a_crs():
    with pytest.raises(ValueError):
        add_area_m2(gpd.GeoDataFrame(geometry=[box(0, 0, 1, 1)]))


def test_area_accepts_a_tile_without_buildings():
    empty = gpd.GeoDataFrame({"partialBuilding": []}, geometry=[], crs=4326)
    assert len(add_area_m2(empty)) == 0


def test_web_table_is_small_flat_and_in_degrees():
    flat = hundred_metre_square()
    with_height = Polygon([(x, y, 0.0) for x, y in flat.geometry.iloc[0].exterior.coords])
    buildings = gpd.GeoDataFrame(
        {"partialBuilding": [1.0], "Shape_Area": [5.0]}, geometry=[with_height], crs=4326
    )
    result = prepare_for_web(buildings)
    assert list(result.columns) == ["building_id", "area_m2", "cut_by_edge", "geometry"]
    assert result["building_id"].tolist() == [1]
    assert result["cut_by_edge"].tolist() == [True]
    assert result.crs.to_epsg() == 4326
    assert not result.has_z.any()
