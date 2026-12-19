from footprints.splits import load_split
from footprints.zones import SHARES, deal_quarters, load_zone, open_gaps

import pytest


def test_every_quarter_gets_one_zone_and_shares_are_close():
    quarters = [f"q{i // 10}" for i in range(400)]  # 40 quarters of 10 tiles
    chosen = deal_quarters(quarters)
    assert set(chosen) == set(quarters)
    for zone, share in SHARES.items():
        assert sum(chosen[q] == zone for q in quarters) / 400 == pytest.approx(share, abs=0.03)
    assert deal_quarters(quarters[::-1]) == chosen


def test_tiles_that_touch_another_zone_become_gap():
    row = [(0, c) for c in range(6)]
    assert open_gaps(row, ["final"] * 2 + ["pool"] * 4) == ["final"] * 2 + ["gap"] + ["pool"] * 3
    assert open_gaps(row, ["dev"] * 3 + ["pool"] * 3) == ["dev"] * 3 + ["gap"] + ["pool"] * 2
    assert open_gaps([(0, 0), (1, 1)], ["final", "dev"]) == ["final", "gap"]  # only a corner


def test_the_three_zones_share_no_tile_and_final_is_locked():
    with pytest.raises(PermissionError):
        load_zone("final")
    zones = [load_zone("dev"), load_zone("pool"), load_zone("final", open_the_final_zone=True)]
    numbers = [number for zone in zones for _, number, _ in zone]
    assert len(numbers) == len(set(numbers))
    khartoum = {n for _, n, _ in load_split("unseen", open_the_unseen_city=True)}
    assert set(numbers) < khartoum
