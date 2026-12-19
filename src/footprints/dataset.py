"""Feed prepared tiles to the model."""

from footprints.tiles import read_tile

import numpy as np
import torch
from torch.utils.data import Dataset

MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)  # of the ImageNet photos
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)


def to_tensor(picture):
    """(rows, cols, 3) with 0-255 becomes (3, rows, cols) centred around 0."""
    scaled = (picture.astype(np.float32) / 255 - MEAN) / STD
    return torch.from_numpy(scaled.transpose(2, 0, 1).copy())


def between(low, high, size=1):
    """Random numbers between low and high. torch's numbers differ in every worker."""
    return (low + (high - low) * torch.rand(size)).numpy()


def change_colours(picture):
    """Return the picture as another camera, light or ground could have shown it.

    (rows, cols, 3) uint8 in, the same out. Pixels without image stay black.
    """
    has_data = picture.any(axis=2, keepdims=True)
    x = picture.astype(np.float32) / 255
    x = x * between(0.7, 1.3, 3)  # each colour alone: a tint
    grey = x.mean(axis=2, keepdims=True)
    x = grey + (x - grey) * between(0.0, 1.5)  # from grey to very colourful
    middle = x.mean()
    x = middle + (x - middle) * between(0.4, 1.4)  # less or more contrast
    x = np.clip(x + between(-0.2, 0.2), 0, 1)  # darker or brighter
    x = x ** between(0.6, 1.6)  # moves the middle tones, keeps black and white
    return np.round(x * 255 * has_data).astype(np.uint8)


class Tiles(Dataset):
    """Random crops, flipped and turned, when `augment` is on. Whole tiles when it is off.

    `colours` adds strong random colour changes to the crops.
    """

    def __init__(self, tiles, crop=512, augment=False, colours=False):
        self.tiles, self.crop, self.augment, self.colours = tiles, crop, augment, colours

    def __len__(self):
        return len(self.tiles)

    def __getitem__(self, index):
        city, number = self.tiles[index][:2]
        picture, mask = read_tile(city, number)
        if self.augment:
            # torch's random numbers differ in every worker and every epoch
            top, left = torch.randint(0, 650 - self.crop + 1, (2,)).tolist()
            window = slice(top, top + self.crop), slice(left, left + self.crop)
            turns, flip = torch.randint(0, 4, (1,)).item(), torch.rand(1).item() < 0.5
            picture, mask = np.rot90(picture[window], turns), np.rot90(mask[window], turns)
            if flip:
                picture, mask = picture[:, ::-1], mask[:, ::-1]
            if self.colours:
                picture = change_colours(picture)
        return to_tensor(picture), torch.from_numpy(mask.copy()).long()
