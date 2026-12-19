from footprints.intervals import f1_interval

import numpy as np


def test_identical_blocks_leave_no_doubt():
    low, high = f1_interval([[6, 8, 10]] * 20, [f"b{i}" for i in range(20)])
    assert low == high
    assert round(low, 3) == 0.667


def test_tiles_of_one_block_stay_together():
    counts = [[10, 10, 10], [0, 10, 10]] * 10
    many_blocks = f1_interval(counts, [f"b{i}" for i in range(20)])
    few_blocks = f1_interval(counts, [f"b{i // 5}" for i in range(20)])
    one_block = f1_interval(counts, ["same"] * 20)
    assert many_blocks[0] < 0.5 < many_blocks[1]
    assert one_block[0] == one_block[1] == 0.5
    assert np.ptp(few_blocks) < np.ptp(many_blocks) * 1.5
