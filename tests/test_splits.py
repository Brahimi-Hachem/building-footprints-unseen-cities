from footprints.splits import block_names, load_split, split_blocks

import pytest

SIZE = 650 * 0.0000027


def test_neighbours_share_a_block_and_far_tiles_do_not():
    left = [0, SIZE, 4 * SIZE, 5 * SIZE, 0]
    top = [0, 0, 0, 0, -5 * SIZE]
    names = block_names("x", left, top)
    assert names[0] == names[1] == names[2]
    assert names[3] != names[0]
    assert names[4] != names[0]


def test_every_block_gets_exactly_one_split():
    blocks = [f"b{i}" for i in range(100)]
    chosen = split_blocks(blocks * 3)
    assert set(chosen) == set(blocks)
    assert sorted(chosen.values()).count("val") == 15
    assert sorted(chosen.values()).count("test") == 15


def test_the_same_seed_gives_the_same_split():
    blocks = [f"b{i}" for i in range(20)]
    assert split_blocks(blocks) == split_blocks(blocks[::-1])
    assert split_blocks(blocks) != split_blocks(blocks, seed=1)


def test_no_block_is_in_two_splits_and_khartoum_never_teaches():
    seen = {}
    for split in ("train", "val", "test"):
        for city, _, block in load_split(split):
            assert city != "khartoum"
            assert seen.setdefault(block, split) == split


def test_khartoum_is_locked():
    with pytest.raises(PermissionError):
        load_split("unseen")
    assert len(load_split("unseen", open_the_unseen_city=True)) == 1012