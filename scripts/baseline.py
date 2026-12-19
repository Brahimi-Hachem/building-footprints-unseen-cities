"""Cheap baseline: guess 'building' from the colour of one pixel alone."""

import time

from footprints.scoring import pixel_counts, pixel_iou
from footprints.splits import load_split
from footprints.tiles import read_tile, save_prediction

import numpy as np
from sklearn.linear_model import LogisticRegression

start = time.perf_counter()
rng = np.random.default_rng(0)
colours, answers = [], []
for city, number, _ in load_split("train"):
    picture, mask = read_tile(city, number)
    real = np.flatnonzero(mask != 255)  # positions of the pixels that have an image
    if len(real) == 0:
        continue
    chosen = rng.choice(real, 200)
    colours.append(picture.reshape(-1, 3)[chosen] / 255)
    answers.append(mask.ravel()[chosen])
x, y = np.concatenate(colours), np.concatenate(answers)

model = LogisticRegression(class_weight="balanced").fit(x, y)
print("pixels:", len(y), "| building share:", round(y.mean(), 3))
print("weights red, green, blue:", model.coef_[0].round(2), "| bias:", model.intercept_.round(2))

for city in ("paris", "vegas"):
    counts, everything = 0, 0
    for _, number, _ in load_split("val", city):
        picture, mask = read_tile(city, number)
        chance = model.predict_proba(picture.reshape(-1, 3) / 255)[:, 1].reshape(mask.shape)
        counts = counts + pixel_counts(chance > 0.5, mask)
        everything = everything + pixel_counts(np.ones_like(chance), mask)
        save_prediction(chance, "baseline", city, number)
    print(
        f"{city}: pixel IoU {pixel_iou(counts):.3f}, "
        f"calling everything a building gives {pixel_iou(everything):.3f}"
    )
print(f"{time.perf_counter() - start:.0f} s")
