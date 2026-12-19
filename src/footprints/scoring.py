"""Give marks to predictions: per pixel and per building."""

from footprints.masks import IGNORE

import numpy as np
import shapely


def match_buildings(predicted, real, min_iou=0.5):
    """Pair predicted and real shapes, best overlap first, each used at most once.

    Returns [(predicted index, real index, iou), ...].
    """
    predicted, real = np.asarray(predicted, dtype=object), np.asarray(real, dtype=object)
    if len(predicted) == 0 or len(real) == 0:
        return []
    p, r = shapely.STRtree(real).query(predicted, predicate="intersects")
    shared = shapely.area(shapely.intersection(predicted[p], real[r]))
    covered = shapely.area(predicted[p]) + shapely.area(real[r]) - shared
    iou = shared / covered

    pairs, used_p, used_r = [], set(), set()
    for k in np.argsort(-iou):
        if iou[k] < min_iou:
            break
        if p[k] in used_p or r[k] in used_r:
            continue
        pairs.append((int(p[k]), int(r[k]), float(iou[k])))
        used_p.add(p[k])
        used_r.add(r[k])
    return pairs


def f1_score(matches, drawn, real):
    """Return precision, recall and F1 from three counts. 0 when there is nothing to divide."""
    precision = matches / drawn if drawn else 0.0
    recall = matches / real if real else 0.0
    f1 = 2 * precision * recall / (precision + recall) if matches else 0.0
    return precision, recall, f1


def pixel_counts(predicted, mask):
    """Count shared, drawn and real building pixels. Pixels without image do not count."""
    judged = mask != IGNORE
    predicted, real = predicted[judged].astype(bool), mask[judged] == 1
    return np.array([(predicted & real).sum(), predicted.sum(), real.sum()])


def pixel_iou(counts):
    """Return the IoU of building pixels from the three counts of `pixel_counts`."""
    shared, drawn, real = counts
    covered = drawn + real - shared
    return float(shared / covered) if covered else 1.0
