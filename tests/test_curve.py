from footprints.curve import draw_tiles, resample_points, verdict

import numpy as np
import pytest


def test_draws_are_repeatable_differ_and_have_no_double():
    draws = draw_tiles(range(200), draws=3, most=100)
    assert draws == draw_tiles(list(range(200))[::-1], draws=3, most=100)
    assert all(len(d) == len(set(d)) == 100 for d in draws)
    assert draws[0] != draws[1]


def test_equal_blocks_and_equal_draws_leave_no_doubt():
    counts = np.tile([6, 8, 10], (5, 12, 1))
    scores = resample_points({"a": counts}, [f"b{i // 2}" for i in range(12)], times=50)
    assert scores["a"] == pytest.approx(np.full(50, 2 / 3))


def test_draws_that_disagree_widen_the_interval():
    same = np.tile([5, 10, 10], (4, 10, 1))
    apart = same.copy()
    apart[:2, :, 0], apart[2:, :, 0] = 2, 8  # the same mean
    scores = resample_points({"same": same, "apart": apart}, list(range(10)), times=500)
    assert np.ptp(scores["same"]) == 0
    assert np.ptp(scores["apart"]) > 0.3
    assert scores["apart"].mean() == pytest.approx(0.5, abs=0.03)


def test_points_are_compared_on_the_same_blocks():
    # blocks differ a lot, but the second model is always exactly one building better
    first = np.array([[[m, 10, 10] for m in range(1, 9)]])
    second = first + np.array([1, 0, 0])
    scores = resample_points({"first": first, "second": second}, list(range(8)), times=200)
    assert np.ptp(scores["first"]) > 0.2
    assert scores["second"] - scores["first"] == pytest.approx(np.full(200, 0.1))


def test_verdict():
    assert verdict(0.01, 0.05) == "rising"
    assert verdict(-0.05, -0.01) == "falling"
    assert verdict(-0.01, 0.015) == "flat"
    assert verdict(-0.01, 0.06) == "cannot tell"
