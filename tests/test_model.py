from footprints.dataset import change_colours, to_tensor
from footprints.model import SmallUNet, building_loss, predict

import numpy as np
import pytest
import torch


def scores_like(mask, strength):
    """Confident, correct scores: +strength on buildings, -strength on ground."""
    return torch.where(mask == 1, strength, -strength).float()[:, None]


def square_mask():
    mask = torch.zeros(1, 8, 8, dtype=torch.long)
    mask[0, 2:6, 2:6] = 1
    return mask


def test_loss_is_small_when_right_and_big_when_wrong():
    mask = square_mask()
    right = building_loss(scores_like(mask, 10.0), mask)
    unsure = building_loss(torch.zeros(1, 1, 8, 8), mask)
    wrong = building_loss(scores_like(mask, -10.0), mask)
    assert right < 0.01 < unsure < wrong


def test_loss_of_an_unsure_model_by_hand():
    # every chance is 0.5: cross-entropy = ln 2, Dice = 1 - (2 x 8 + 1) / (32 + 16 + 1)
    expected = np.log(2) + 1 - 17 / 49
    assert building_loss(torch.zeros(1, 1, 8, 8), square_mask()).item() == pytest.approx(expected)


def test_pixels_without_image_do_not_change_the_loss():
    mask = square_mask()
    scores = torch.randn(1, 1, 8, 8)
    mask[0, :, 0] = 255
    before = building_loss(scores, mask)
    scores[0, 0, :, 0] = 50.0
    assert building_loss(scores, mask) == before


def test_a_crop_without_any_image_gives_zero():
    mask = torch.full((1, 8, 8), 255)
    assert building_loss(torch.randn(1, 1, 8, 8), mask).item() == 0


def test_network_gives_one_score_per_pixel():
    assert SmallUNet(width=4)(torch.zeros(2, 3, 64, 64)).shape == (2, 1, 64, 64)


def test_predict_accepts_a_tile_of_650_pixels():
    chance = predict(SmallUNet(width=4).eval(), torch.zeros(1, 3, 650, 650))
    assert chance.shape == (1, 650, 650)
    assert 0 <= chance.min() and chance.max() <= 1


def test_to_tensor_puts_colours_first_and_does_not_wrap_around():
    picture = np.zeros((4, 6, 3), dtype=np.uint8)
    result = to_tensor(picture)
    assert result.shape == (3, 4, 6)
    assert result.max() < 0  # black is below the average of any photo


def test_new_colours_keep_shape_type_and_empty_pixels():
    picture = np.full((8, 8, 3), 120, dtype=np.uint8)
    picture[:, 4:] = [200, 150, 90]
    picture[0] = 0  # no image here
    torch.manual_seed(0)
    changed = [change_colours(picture) for _ in range(20)]
    assert all(c.shape == picture.shape and c.dtype == np.uint8 for c in changed)
    assert all((c[0] == 0).all() for c in changed)
    assert len({c.tobytes() for c in changed}) == 20
    assert picture[1, 0].tolist() == [120, 120, 120]  # the input stays as it was
