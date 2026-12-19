"""Say how sure we are of a score."""

from footprints.scoring import f1_score

import numpy as np


def f1_interval(counts, blocks, draws=2000, seed=0):
    """Return the 95% interval of F1, by drawing whole blocks again and again.

    `counts` has one row per tile: matches, drawn, real.
    """
    names, position = np.unique(blocks, return_inverse=True)
    per_block = np.zeros((len(names), 3))
    np.add.at(per_block, position, np.asarray(counts))
    rng = np.random.default_rng(seed)
    scores = []
    for _ in range(draws):
        drawn = rng.integers(0, len(names), len(names))
        scores.append(f1_score(*per_block[drawn].sum(axis=0))[2])
    return np.percentile(scores, [2.5, 97.5])
