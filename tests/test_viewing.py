from footprints.viewing import stretch_to_uint8

import numpy as np


def make_image():
    ramp = np.arange(1, 10_001, dtype=np.uint16).reshape(100, 100)
    return np.stack([ramp, ramp * 2, ramp * 3])


def test_shape_and_type():
    result = stretch_to_uint8(make_image())
    assert result.shape == (3, 100, 100)
    assert result.dtype == np.uint8


def test_uses_the_full_range():
    result = stretch_to_uint8(make_image())
    assert result.min() == 0
    assert result.max() == 255


def test_each_band_is_stretched_alone():
    result = stretch_to_uint8(make_image())
    assert np.abs(result[0].astype(int) - result[2].astype(int)).max() <= 1


def test_black_border_does_not_change_the_rest():
    image = make_image()
    with_border = np.zeros((3, 100, 200), dtype=np.uint16)
    with_border[:, :, :100] = image
    result = stretch_to_uint8(with_border)
    assert np.array_equal(result[:, :, :100], stretch_to_uint8(image))
    assert result[:, :, 100:].max() == 0


def test_flat_and_empty_images_do_not_crash():
    assert stretch_to_uint8(np.full((3, 5, 5), 7, dtype=np.uint16)).shape == (3, 5, 5)
    assert stretch_to_uint8(np.zeros((3, 5, 5), dtype=np.uint16)).max() == 0


def test_input_is_not_changed():
    image = make_image()
    before = image.copy()
    stretch_to_uint8(image)
    assert np.array_equal(image, before)
