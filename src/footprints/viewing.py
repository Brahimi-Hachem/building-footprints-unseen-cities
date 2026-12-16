"""Make satellite images readable on a screen."""

from matplotlib import image
import numpy as np


def stretch_to_uint8(image, low=2, high=98):
    """Turn a (bands, rows, cols) image into 0-255 values that a screen can show.

    Each band is stretched alone. Pixels that are 0 in every band mean
    "no image here" and stay 0.
    """
    result = np.zeros(image.shape, dtype=np.uint8)
    has_data = image.sum(axis=0) > 0
    if not has_data.any():
        return result
    for i, band in enumerate(image):
        darkest, brightest = np.percentile(band[has_data], (low, high))
        if brightest <= darkest:
            continue
        scaled = (band.astype(np.float32) - darkest) / (brightest - darkest)
        result[i] = np.round(np.clip(scaled, 0, 1) * 255).astype(np.uint8)

        result[i][~has_data] = 0

    
    return result