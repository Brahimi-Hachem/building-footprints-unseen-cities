"""Score the first model and every point of the label curve on one Khartoum zone.

On FINAL this works once. All models are scored in the same run, whatever comes out.
"""

import argparse
import csv
import json
from concurrent.futures import ProcessPoolExecutor
from functools import partial

from footprints.curve import resample_points, verdict
from footprints.evaluation import score_tile
from footprints.paths import OUTPUTS, RESULTS
from footprints.scoring import f1_score
from footprints.zones import load_zone

import numpy as np

SIZES = (25, 50, 100)
STEPS = [("part_b", "0"), ("0", "25"), ("25", "50"), ("50", "100"), ("0", "100")]

parser = argparse.ArgumentParser()
parser.add_argument("winner", help="the run the local models started from")
parser.add_argument("zone", choices=["dev", "final"])
parser.add_argument("--draws", type=int, default=5)
parser.add_argument("--open-the-final-zone", action="store_true")


def count(run, recipe, tile):
    predicted, real, pairs = score_tile(run, *tile[:2], recipe)
    return len(pairs), len(predicted), len(real)


def read_recipe(run):
    return json.loads((RESULTS / f"recipe_{run}.json").read_text(encoding="utf-8"))


def interval(scores):
    return [round(float(v), 3) for v in np.percentile(scores, [2.5, 97.5])]


def main():
    args = parser.parse_args()
    out = RESULTS / f"curve_{args.zone}.json"
    if args.zone == "final" and out.exists():
        raise SystemExit(f"{out.name} exists. FINAL gets one run, and it is done.")
    tiles = load_zone(args.zone, open_the_final_zone=args.open_the_final_zone)

    runs = {"part_b": ["unet"], "0": [args.winner]}
    for size in SIZES:
        runs[str(size)] = [f"local_{size:03d}_{draw}" for draw in range(args.draws)]
    for run in sum(runs.values(), []):  # nothing may be missing before FINAL is opened
        folder = OUTPUTS / "predictions" / run / "khartoum"
        missing = [n for _, n, _ in tiles if not (folder / f"{n}.png").exists()]
        if missing:
            raise SystemExit(f"{run}: {len(missing)} predictions are missing")

    points, rows = {}, []
    with ProcessPoolExecutor(max_workers=8) as pool:
        for point, names in runs.items():
            recipe = read_recipe("unet" if point == "part_b" else args.winner)
            points[point] = []
            for run in names:
                counts = list(pool.map(partial(count, run, recipe), tiles, chunksize=8))
                points[point].append(counts)
                rows += [(run, n, b, *c) for (_, n, b), c in zip(tiles, counts, strict=True)]
                print(f"{run:<14} F1 {f1_score(*np.sum(counts, axis=0))[2]:.3f}", flush=True)

    scores = resample_points(points, [block for *_, block in tiles])
    result = {"zone": args.zone, "winner": args.winner, "tiles": len(tiles)}
    result |= {"blocks": len({b for *_, b in tiles}), "points": {}, "differences": {}}
    for point, counts in points.items():
        each = np.array([f1_score(*np.sum(c, axis=0)) for c in counts])  # precision, recall, F1
        precision, recall, f1 = each.mean(axis=0).round(3).tolist()
        facts = {"f1": f1, "interval_95": interval(scores[point])}
        facts |= {"precision": precision, "recall": recall}
        result["points"][point] = facts | {"f1_per_draw": each[:, 2].round(3).tolist()}
        print(f"{point:>7} tiles  F1 {f1:.3f}  95% interval {facts['interval_95']}")
    for first, second in STEPS:
        difference = scores[second] - scores[first]
        low, high = np.percentile(difference, [2.5, 97.5])
        change = result["points"][second]["f1"] - result["points"][first]["f1"]
        facts = {"change": round(change, 3), "interval_95": interval(difference)}
        facts["verdict"] = verdict(low, high)
        result["differences"][f"{first} to {second}"] = facts
        print(f"{first} to {second}: {change:+.3f} {facts['interval_95']} {facts['verdict']}")

    out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    with open(out.with_suffix(".csv"), "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["run", "number", "block", "matches", "drawn", "real"])
        writer.writerows(rows)
    print("saved", out.name)


if __name__ == "__main__":
    main()
