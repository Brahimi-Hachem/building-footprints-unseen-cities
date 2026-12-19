"""Turn a mask back into building shapes."""

from footprints.geo import utm_epsg

import geopandas as gpd
from rasterio.features import shapes
from shapely.geometry import shape


def mask_to_polygons(mask, transform, crs, min_area_m2=0.0, simplify_m=0.0):
    """Return one shape per group of touching True pixels, in UTM metres, with `area_m2`.

    Shapes smaller than `min_area_m2` are dropped. Outlines may move by `simplify_m`.
    """
    pixels = mask.astype("uint8")
    found = [
        shape(outline)
        for outline, _ in shapes(pixels, mask=mask, connectivity=4, transform=transform)
    ]
    buildings = gpd.GeoDataFrame(geometry=found, crs=crs)  # the shapes ARE in this system
    rows, cols = mask.shape
    lon, lat = transform * (cols / 2, rows / 2)
    buildings = buildings.to_crs(utm_epsg(lon, lat))  # now the numbers change: metres
    buildings = buildings[buildings.area >= min_area_m2].reset_index(drop=True)
    if simplify_m:
        buildings["geometry"] = buildings.simplify(simplify_m).make_valid()
    buildings["area_m2"] = buildings.area.round(1)
    return buildings
