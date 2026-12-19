"""Score one run on one split with the frozen recipe, and write the numbers to results/."""

import argparse
import csv
import json
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from functools import partial

from footprints.evaluation import add_tile_options, choose_tiles, score_tile
from footprints.intervals import f1_interval
from footprints.paths import RESULTS
from footprints.scoring import f1_score

import numpy as np
import shapely

SIZES = {"under 50 m2": (0, 50), "50 to 200 m2": (50, 200), "over 200 m2": (200, 1e9)}

parser = argparse.ArgumentParser()
parser.add_argument("run")
add_tile_options(parser)


def facts(run, recipe, tile):
    """Everything we count on one tile."""
    city, number, block = tile
    predicted, real, pairs = score_tile(run, city, number, recipe)
    found = {r for _, r, _ in pairs}
    row = {
        "city": city,
        "number": number,
        "block": block,
        "matches": len(pairs),
        "drawn": len(predicted),
        "real": len(real),
        "drawn_m2": round(predicted.area.sum()),
        "real_m2": round(real.area.sum()),
    }
    for name, (low, high) in SIZES.items():
        inside = [i for i, area in enumerate(real.area) if low <= area < high]
        row["real " + name] = len(inside)
        row["found " + name] = len(found.intersection(inside))
    # a real building is "merged" when one shape holds most of it and most of another one
    swallowed = defaultdict(list)
    shapes, houses = predicted.geometry.values, real.geometry.values
    if len(shapes) and len(houses):
        r, p = shapely.STRtree(shapes).query(houses, predicate="intersects")
        share = shapely.area(shapely.intersection(houses[r], shapes[p])) / shapely.area(houses[r])
        for house, shape in zip(r[share > 0.5], p[share > 0.5], strict=True):
            swallowed[shape].append(house)
    row["merged"] = sum(len(h) for h in swallowed.values() if len(h) > 1)
    return row


def summary(rows):
    total = {k: sum(r[k] for r in rows) for k in rows[0] if k not in ("city", "number", "block")}
    precision, recall, f1 = f1_score(total["matches"], total["drawn"], total["real"])
    counts = np.array([[r["matches"], r["drawn"], r["real"]] for r in rows])
    low, high = f1_interval(counts, [r["block"] for r in rows])
    return {
        "tiles": len(rows),
        "blocks": len({r["block"] for r in rows}),
        "real_buildings": total["real"],
        "drawn_buildings": total["drawn"],
        "precision": round(precision, 3),
        "recall": round(recall, 3),
        "f1": round(f1, 3),
        "f1_interval_95": [round(float(low), 3), round(float(high), 3)],
        "area_ratio": round(total["drawn_m2"] / total["real_m2"], 2),
        "merged_share": round(total["merged"] / total["real"], 3),
        "recall_by_size": {
            name: round(total["found " + name] / max(1, total["real " + name]), 3) for name in SIZES
        },
    }


def main():
    args = parser.parse_args()
    out = RESULTS / f"{args.run}_{args.city + '_' if args.city else ''}{args.split}.json"
    if args.split == "unseen" and out.exists():
        raise SystemExit(f"{out.name} exists. Khartoum gets one honest run, and it is done.")
    if args.split == "final":
        raise SystemExit("FINAL is scored by scripts/score_curve.py, all models at the same time.")
    tiles = choose_tiles(args)
    recipe = json.loads((RESULTS / f"recipe_{args.run}.json").read_text(encoding="utf-8"))
    with ProcessPoolExecutor(max_workers=8) as pool:
        rows = list(pool.map(partial(facts, args.run, recipe), tiles, chunksize=8))

    cities = sorted({r["city"] for r in rows})
    result = {"run": args.run, "split": args.split, "recipe": recipe}
    result["cities"] = {c: summary([r for r in rows if r["city"] == c]) for c in cities}
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    with open(out.with_suffix(".csv"), "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    for city, s in result["cities"].items():
        low, high = s["f1_interval_95"]
        print(
            f"{city}: F1 {s['f1']:.3f} (95% interval {low:.3f} to {high:.3f}), "
            f"precision {s['precision']:.3f}, recall {s['recall']:.3f}"
        )
        print(
            f"  {s['real_buildings']} real, {s['drawn_buildings']} drawn, area ratio "
            f"{s['area_ratio']}, merged {s['merged_share']:.1%}"
        )
        print("  recall by size:", s["recall_by_size"])
    print("saved", out.name)


if __name__ == "__main__":
    main()
