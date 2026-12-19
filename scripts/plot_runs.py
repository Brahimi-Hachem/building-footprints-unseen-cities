"""Draw loss and validation IoU of one or more runs."""

import csv
import sys

from footprints.paths import OUTPUTS

import matplotlib.pyplot as plt

fig, (left, right) = plt.subplots(1, 2, figsize=(12, 4))
for name in sys.argv[1:]:
    with open(OUTPUTS / "runs" / name / "log.csv", encoding="utf-8") as file:
        rows = list(csv.DictReader(file))
    epochs = [int(r["epoch"]) for r in rows]
    left.plot(epochs, [float(r["loss"]) for r in rows], label=name)
    right.plot(epochs, [float(r["val_iou"]) for r in rows], label=name)
left.set_title("training loss")
right.set_title("pixel IoU on validation")
for ax in (left, right):
    ax.set_xlabel("epoch")
    ax.legend()
fig.savefig(OUTPUTS / "training.png", dpi=80, bbox_inches="tight")
print("saved outputs/training.png")
