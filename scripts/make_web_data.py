"""Turn one labelled tile into the three files the web map reads."""

import json
import sys

from footprints.geo import prepare_for_web
from footprints.paths import WEB_DATA, image_path, label_path
from footprints.viewing import stretch_to_uint8

import geopandas as gpd
import matplotlib.image
import rasterio

number = sys.argv[1] if len(sys.argv) > 1 else "134"
WEB_DATA.mkdir(parents=True, exist_ok=True)

with rasterio.open(image_path(number)) as src:
    picture = stretch_to_uint8(src.read()).transpose(1, 2, 0)
    left, bottom, right, top = src.bounds
matplotlib.image.imsave(WEB_DATA / "tile.png", picture)

buildings = prepare_for_web(gpd.read_file(label_path(number)))
buildings.to_file(WEB_DATA / "buildings.geojson", driver="GeoJSON")

tile = {"image": number, "left": left, "bottom": bottom, "right": right, "top": top}
(WEB_DATA / "tile.json").write_text(json.dumps(tile, indent=2), encoding="utf-8")

whole = buildings[~buildings["cut_by_edge"]]
print("buildings:", len(buildings), "| cut by the tile edge:", len(buildings) - len(whole))
print(f"whole buildings: median {whole['area_m2'].median():.1f} m2")
print(f"smallest {whole['area_m2'].min():.1f} m2, largest {whole['area_m2'].max():.1f} m2")
