"""The label curve: which local tiles to use, and how sure we are of each point."""

from footprints.scoring import f1_score

import numpy as np


def draw_tiles(numbers, draws=5, most=100, seed=0):
    """Return one list of `most` tiles per draw.

    The first 25 of a list are the 25-tile set, the first 50 the 50-tile set, and so on.
    """
    rng = np.random.default_rng(seed)
    numbers = np.sort(np.asarray(numbers))
    return [rng.permutation(numbers)[:most].tolist() for _ in range(draws)]


def resample_points(points, blocks, times=2000, seed=0):
    """Draw blocks, and draws of local tiles, again and again. F1 of every point each time.

    `points` is {name: counts}, with counts of shape (draws, tiles, 3): matches, drawn, real.
    All points use the same blocks and the same draws each time, so they can be compared.
    Returns {name: array of `times` scores}.
    """
    names, position = np.unique(blocks, return_inverse=True)
    per_block = {}
    for name, counts in points.items():
        counts = np.asarray(counts, dtype=float)
        per_block[name] = np.zeros((len(counts), len(names), 3))
        for draw, table in enumerate(counts):
            np.add.at(per_block[name][draw], position, table)
    most_draws = max(len(table) for table in per_block.values())
    rng = np.random.default_rng(seed)
    scores = {name: np.zeros(times) for name in points}
    for i in range(times):
        some_blocks = rng.integers(0, len(names), len(names))
        some_draws = rng.integers(0, most_draws, most_draws)
        for name, table in per_block.items():
            used = some_draws if len(table) > 1 else [0]
            totals = table[:, some_blocks].sum(axis=1)
            scores[name][i] = np.mean([f1_score(*totals[draw])[2] for draw in used])
    return scores


def verdict(low, high, tiny=0.02):
    """Say what the 95% interval of a difference allows us to say."""
    if low > 0:
        return "rising"
    if high < 0:
        return "falling"
    if low >= -tiny and high <= tiny:
        return "flat"
    return "cannot tell"
