"""Read prepared tiles and saved predictions."""

from footprints.paths import OUTPUTS, PREPARED

import numpy as np
from PIL import Image


def read_tile(city, number):
    """Return the uint8 picture (rows, cols, 3) and the uint8 mask (rows, cols)."""
    folder = PREPARED / city
    picture = np.array(Image.open(folder / f"{number}_image.png"))
    mask = np.array(Image.open(folder / f"{number}_mask.png"))
    return picture, mask


def prediction_path(run, city, number):
    return OUTPUTS / "predictions" / run / city / f"{number}.png"


def save_prediction(chance, run, city, number):
    """Save building chances from 0 to 1 as a grey picture from 0 to 255."""
    path = prediction_path(run, city, number)
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.round(chance * 255).astype(np.uint8)).save(path)


def read_prediction(run, city, number):
    """Return the saved building chance of each pixel, from 0 to 1."""
    return np.array(Image.open(prediction_path(run, city, number))) / 255