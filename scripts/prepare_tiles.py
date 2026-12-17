"""Save every tile as two small files: the stretched picture and its mask."""

import sys
import time
from concurrent.futures import ProcessPoolExecutor

from footprints.masks import make_mask
from footprints.paths import PREPARED, image_path, label_path, tile_numbers
from footprints.viewing import stretch_to_uint8

import geopandas as gpd
import rasterio
from PIL import Image


def prepare(job):
    city, number = job
    with rasterio.open(image_path(number, city)) as src:
        image, transform, crs = src.read(), src.transform, src.crs
    buildings = gpd.read_file(label_path(number, city))
    if buildings.crs != crs:
        buildings = buildings.to_crs(crs)
    mask = make_mask(buildings, transform, image.sum(axis=0) > 0)
    picture = stretch_to_uint8(image).transpose(1, 2, 0)
    Image.fromarray(picture).save(PREPARED / city / f"{number}_image.png", compress_level=1)
    Image.fromarray(mask).save(PREPARED / city / f"{number}_mask.png")
    return (mask == 1).sum(), (mask == 0).sum(), (mask == 255).sum()


if __name__ == "__main__":
    for city in sys.argv[1:] or ("paris", "vegas"):
        start = time.perf_counter()
        (PREPARED / city).mkdir(parents=True, exist_ok=True)
        jobs = [(city, number) for number in tile_numbers(city)]
        with ProcessPoolExecutor(max_workers=8) as pool:
            counts = list(pool.map(prepare, jobs, chunksize=16))
        building, ground, empty = (sum(int(c[i]) for c in counts) for i in range(3))
        print(
            f"{city}: {len(jobs)} tiles, {building / (building + ground):.1%} building, "
            f"{empty / (building + ground + empty):.1%} no image, "
            f"{time.perf_counter() - start:.0f} s"
        )