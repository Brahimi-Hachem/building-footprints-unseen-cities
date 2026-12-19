"""Choose threshold, smallest area and smoothing on the validation tiles. Never elsewhere."""

import json
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from itertools import product

from footprints.evaluation import score_tile
from footprints.paths import RESULTS
from footprints.scoring import f1_score
from footprints.splits import load_split

THRESHOLDS = (0.3, 0.4, 0.5, 0.6, 0.7)
SMALLEST = (0, 5, 10, 20, 40)
SMOOTHING = (0, 0.3, 0.6, 1.0)


def count(run, recipe, tile):
    predicted, real, pairs = score_tile(run, *tile[:2], recipe)
    return len(pairs), len(predicted), len(real)


def mean_f1(pool, run, recipe, tiles):
    """Average the F1 of the two cities, so big Las Vegas does not decide alone."""
    scores = {}
    for city, city_tiles in tiles.items():
        rows = pool.map(partial(count, run, recipe), city_tiles, chunksize=8)
        scores[city] = f1_score(*map(sum, zip(*rows, strict=True)))[2]
    return sum(scores.values()) / len(scores), scores


def main():
    run = sys.argv[1]
    tiles = {city: load_split("val", city) for city in ("paris", "vegas")}
    best, best_score = {"threshold": 0.5, "min_area_m2": 0, "simplify_m": 0}, -1
    with ProcessPoolExecutor(max_workers=8) as pool:
        for threshold, smallest in product(THRESHOLDS, SMALLEST):
            recipe = {"threshold": threshold, "min_area_m2": smallest, "simplify_m": 0}
            score, _ = mean_f1(pool, run, recipe, tiles)
            print(f"threshold {threshold}  smallest {smallest:2d} m2  mean F1 {score:.3f}")
            if score > best_score:
                best, best_score = recipe, score
        for smoothing in SMOOTHING:
            recipe = best | {"simplify_m": smoothing}
            score, scores = mean_f1(pool, run, recipe, tiles)
            print(f"smoothing {smoothing} m  mean F1 {score:.3f}")
            if score >= best_score - 0.001:  # smoother for free: take it
                best = recipe
        score, scores = mean_f1(pool, run, best, tiles)
    print("recipe:", best, "| F1", {city: round(f1, 3) for city, f1 in scores.items()})
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / f"recipe_{run}.json").write_text(json.dumps(best, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
