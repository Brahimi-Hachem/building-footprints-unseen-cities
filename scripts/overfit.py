"""Learn 4 tiles by heart on purpose. It tests the pipeline. It is not a result."""

import sys
import time

from footprints.dataset import Tiles
from footprints.model import building_loss, make_model, predict
from footprints.paths import OUTPUTS
from footprints.scoring import pixel_counts, pixel_iou
from footprints.splits import load_split
from footprints.tiles import read_tile

import matplotlib.pyplot as plt
import torch

torch.manual_seed(0)
name = sys.argv[1] if len(sys.argv) > 1 else "small"
data = Tiles(load_split("train"))
full = []  # the first 4 tiles with more than 20% buildings
for i in range(len(data)):
    if (data[i][1] == 1).float().mean() > 0.2:
        full.append(i)
    if len(full) == 4:
        break
images = torch.stack([data[i][0] for i in full])[:, :, :512, :512].cuda()
masks = torch.stack([data[i][1] for i in full])[:, :512, :512].cuda()
print("tiles:", [data.tiles[i][:2] for i in full])

model = make_model(name).cuda()
optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3)
start = time.perf_counter()
for step in range(1, 401):
    loss = building_loss(model(images), masks)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
    if step in (1, 10, 50, 100, 200, 400):
        print(f"step {step:3d}  loss {loss.item():.3f}")
print(f"{time.perf_counter() - start:.0f} s, {torch.cuda.max_memory_allocated() / 1024**3:.1f} GB")

model.eval()
chance = predict(model, images).cpu().numpy()
print(
    "IoU on the same 4 tiles:", round(pixel_iou(pixel_counts(chance > 0.5, masks.cpu().numpy())), 3)
)

fig, axes = plt.subplots(3, 4, figsize=(14, 10.5))
for column, index in enumerate(full):
    axes[0, column].imshow(read_tile(*data.tiles[index][:2])[0][:512, :512])
    axes[1, column].imshow(masks[column].cpu() == 1, cmap="gray")
    axes[2, column].imshow(chance[column], cmap="gray", vmin=0, vmax=1)
for ax, title in zip(axes[:, 0], ["image", "label", "prediction"], strict=True):
    ax.set_title(title, loc="left")
for ax in axes.flat:
    ax.set_axis_off()
fig.savefig(OUTPUTS / "overfit.png", dpi=80, bbox_inches="tight")
print("saved outputs/overfit.png")
