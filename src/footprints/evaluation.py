"""Score saved predictions, tile by tile."""

from footprints.paths import image_path, label_path
from footprints.scoring import match_buildings
from footprints.splits import load_split
from footprints.tiles import read_prediction
from footprints.vectorize import mask_to_polygons
from footprints.zones import load_zone

import geopandas as gpd
import rasterio


def choose_tiles(args):
    """Return the tiles named on the command line. The two locks need their own word."""
    if args.split in ("dev", "final"):
        return load_zone(args.split, open_the_final_zone=args.open_the_final_zone)
    return load_split(args.split, args.city, open_the_unseen_city=args.open_the_unseen_city)


def add_tile_options(parser):
    parser.add_argument("split", choices=["val", "test", "unseen", "dev", "final"])
    parser.add_argument("--city", help="one city only. Shanghai must be asked for by name")
    parser.add_argument("--open-the-unseen-city", action="store_true")
    parser.add_argument("--open-the-final-zone", action="store_true")


def load_labels(city, number, crs):
    """Return the human shapes in the given CRS, repaired if an outline crosses itself."""
    labels = gpd.read_file(label_path(number, city)).to_crs(crs)
    labels["geometry"] = labels.make_valid()
    return labels[~labels.is_empty].reset_index(drop=True)


def predicted_buildings(run, city, number, recipe):
    """Apply the recipe to one saved prediction."""
    with rasterio.open(image_path(number, city)) as src:
        transform, crs = src.transform, src.crs
    mask = read_prediction(run, city, number) > recipe["threshold"]
    return mask_to_polygons(mask, transform, crs, recipe["min_area_m2"], recipe["simplify_m"])


def score_tile(run, city, number, recipe):
    """Return the predicted shapes, the real shapes and the matched pairs."""
    predicted = predicted_buildings(run, city, number, recipe)
    real = load_labels(city, number, predicted.crs)
    return predicted, real, match_buildings(predicted.geometry.values, real.geometry.values)
