"""Save the predicted buildings of one tile as GeoJSON."""

import json
import sys

from footprints.evaluation import predicted_buildings
from footprints.paths import OUTPUTS, RESULTS

run, city, number = sys.argv[1:4]
recipe = json.loads((RESULTS / f"recipe_{run}.json").read_text(encoding="utf-8"))
buildings = predicted_buildings(run, city, number, recipe)
middle = buildings["area_m2"].median()
print(buildings.crs.to_epsg(), "|", len(buildings), "buildings |", f"median {middle:.1f} m2")
out = OUTPUTS / f"{run}_{city}_{number}.geojson"
buildings.to_crs(4326).to_file(out, driver="GeoJSON")
print("saved", f"outputs/{out.name}", f"{out.stat().st_size / 1000:.0f} KB")
