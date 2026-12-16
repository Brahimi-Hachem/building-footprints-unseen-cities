"""Solution for A4. Try it yourself first: the tests are the real teacher."""

import shapely


def utm_epsg(lon, lat):
    """Return the EPSG code of the UTM zone that contains this point."""
    zone = min(int((lon + 180) // 6) + 1, 60)  # lon = 180 would give zone 61
    return (32600 if lat >= 0 else 32700) + zone


def add_area_m2(buildings):
    """Return a copy with an `area_m2` column, measured in a metric CRS."""
    if buildings.crs is None:
        raise ValueError("These shapes have no CRS, so their area has no meaning.")
    result = buildings.copy()
    if result.empty:
        result["area_m2"] = []
        return result
    left, bottom, right, top = result.to_crs(4326).total_bounds
    metric = result.to_crs(utm_epsg((left + right) / 2, (bottom + top) / 2))
    result["area_m2"] = metric.area.round(1)
    return result


def prepare_for_web(buildings):
    """Return flat EPSG:4326 shapes with only the columns the map needs."""
    result = add_area_m2(buildings)
    result["building_id"] = range(1, len(result) + 1)
    result["cut_by_edge"] = result["partialBuilding"] == 1
    result = result[["building_id", "area_m2", "cut_by_edge", "geometry"]].to_crs(4326)
    result["geometry"] = shapely.force_2d(result.geometry.values)
    return result
