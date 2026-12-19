"""The networks, the loss, and how to predict a whole tile."""

from footprints.masks import IGNORE

import torch
import torch.nn.functional as F
from torch import nn


def two_convs(inside, outside):
    """Two 3 x 3 convolutions. Rows and columns stay the same, the number of channels changes."""
    return nn.Sequential(
        nn.Conv2d(inside, outside, 3, padding=1, bias=False),
        nn.BatchNorm2d(outside),
        nn.ReLU(),
        nn.Conv2d(outside, outside, 3, padding=1, bias=False),
        nn.BatchNorm2d(outside),
        nn.ReLU(),
    )


class SmallUNet(nn.Module):
    """Down four times, up four times, with a bridge at each level."""

    def __init__(self, width=32):
        super().__init__()
        sizes = [width, width * 2, width * 4, width * 8, width * 8]
        self.down = nn.ModuleList(
            two_convs(a, b) for a, b in zip([3] + sizes[:-1], sizes, strict=True)
        )
        self.up = nn.ModuleList(
            two_convs(sizes[i] + sizes[i - 1], sizes[i - 1]) for i in range(4, 0, -1)
        )
        self.last = nn.Conv2d(width, 1, 1)

    def forward(self, x):
        bridges = []
        for i, block in enumerate(self.down):
            x = block(x if i == 0 else F.max_pool2d(x, 2))
            bridges.append(x)
        bridges.pop()  # the deepest one is x itself
        for block in self.up:
            x = F.interpolate(x, scale_factor=2, mode="nearest")
            x = block(torch.cat([x, bridges.pop()], dim=1))
        return self.last(x)


def make_model(name):
    """Return a network: "small", "pretrained" (ResNet-34) or "efficientnet-b0" to "-b7"."""
    if name == "small":
        return SmallUNet()
    if name == "pretrained" or name.startswith("efficientnet-b"):
        import segmentation_models_pytorch as smp

        encoder = "resnet34" if name == "pretrained" else name
        return smp.Unet(encoder, encoder_weights="imagenet", in_channels=3, classes=1)
    raise ValueError(f"Unknown model: {name}")


def building_loss(scores, mask):
    """Cross-entropy plus Dice, on the pixels that have an image.

    `scores` is (batch, 1, rows, cols), before the sigmoid. `mask` is (batch, rows, cols).
    """
    judged = mask != IGNORE
    score, target = scores[:, 0][judged], (mask[judged] == 1).float()
    if target.numel() == 0:
        return scores.sum() * 0
    entropy = F.binary_cross_entropy_with_logits(score, target)
    chance = torch.sigmoid(score)
    shared = (chance * target).sum()
    dice = 1 - (2 * shared + 1) / (chance.sum() + target.sum() + 1)
    return entropy + dice


@torch.no_grad()
def predict(model, images):
    """Return the building probability of each pixel, for images of any size."""
    rows, cols = images.shape[-2:]
    down, right = -rows % 32, -cols % 32  # five halvings need a multiple of 32
    padded = F.pad(images, (0, right, 0, down), mode="reflect")
    with torch.autocast(images.device.type, dtype=torch.bfloat16):
        scores = model(padded)
    return torch.sigmoid(scores.float())[:, 0, :rows, :cols]
