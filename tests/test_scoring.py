from footprints.scoring import f1_score, match_buildings, pixel_counts, pixel_iou

import numpy as np
import pytest
from shapely.geometry import box


def test_a_shift_of_2_is_found_and_a_shift_of_5_is_not():
    real = [box(0, 0, 10, 10)]
    assert match_buildings([box(2, 0, 12, 10)], real) == [(0, 0, pytest.approx(80 / 120))]
    assert match_buildings([box(5, 0, 15, 10)], real) == []


def test_one_real_building_is_found_only_once():
    twice = [box(0, 0, 10, 10), box(0, 0, 10, 10)]
    assert len(match_buildings(twice, [box(0, 0, 10, 10)])) == 1


def test_one_big_shape_over_two_houses_finds_at_most_one():
    houses = [box(0, 0, 10, 10), box(11, 0, 21, 10)]
    assert match_buildings([box(0, 0, 21, 10)], houses) == []


def test_the_best_overlap_wins():
    pairs = match_buildings([box(3, 0, 13, 10), box(1, 0, 11, 10)], [box(0, 0, 10, 10)])
    assert [(p, r) for p, r, _ in pairs] == [(1, 0)]


def test_empty_tiles_do_not_crash():
    assert match_buildings([], []) == []
    assert match_buildings([box(0, 0, 1, 1)], []) == []
    assert f1_score(0, 0, 0) == (0.0, 0.0, 0.0)


def test_f1_by_hand():
    assert f1_score(6, 8, 10) == pytest.approx((0.75, 0.60, 0.6667), abs=1e-4)


def test_agrees_with_a_second_method_on_random_boxes():
    networkx = pytest.importorskip("networkx")  # comes with PyTorch, not on Windows
    rng = np.random.default_rng(0)
    for _ in range(50):
        real = [box(x, y, x + 8, y + 8) for x, y in rng.uniform(0, 40, (12, 2))]
        predicted = [box(x, y, x + 8, y + 8) for x, y in rng.uniform(0, 40, (12, 2))]
        graph = networkx.Graph()
        for i, a in enumerate(predicted):
            for j, b in enumerate(real):
                if a.intersection(b).area / a.union(b).area >= 0.5:
                    graph.add_edge(("p", i), ("r", j))
        best = len(networkx.max_weight_matching(graph, maxcardinality=True))
        found = len(match_buildings(predicted, real))
        assert best - 1 <= found <= best


def test_pixels_without_image_do_not_count():
    mask = np.array([[1, 1, 0, 255]], dtype=np.uint8)
    predicted = np.array([[1, 0, 1, 1]])
    assert pixel_counts(predicted, mask).tolist() == [1, 2, 2]
    assert pixel_iou([1, 2, 2]) == pytest.approx(1 / 3)
