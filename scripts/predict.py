"""Save the building probability of every tile of one split."""

import argparse
import json
import time

from footprints.dataset import Tiles
from footprints.evaluation import add_tile_options, choose_tiles
from footprints.masks import IGNORE
from footprints.model import make_model, predict
from footprints.paths import OUTPUTS
from footprints.tiles import save_prediction

import torch
from torch.utils.data import DataLoader

parser = argparse.ArgumentParser()
parser.add_argument("run")
add_tile_options(parser)


def main():
    args = parser.parse_args()
    tiles = choose_tiles(args)
    folder = OUTPUTS / "runs" / args.run
    model = make_model(json.loads((folder / "run.json").read_text(encoding="utf-8"))["model"])
    model.load_state_dict(torch.load(folder / "model.pt", weights_only=True))
    model.cuda().eval()

    start, done = time.perf_counter(), 0
    for images, masks in DataLoader(Tiles(tiles), batch_size=8, num_workers=6):
        chances = predict(model, images.cuda()).cpu()
        chances[masks == IGNORE] = 0  # no image, no building
        for chance in chances.numpy():
            save_prediction(chance, args.run, *tiles[done][:2])
            done += 1
    print(f"saved {done} predictions in {time.perf_counter() - start:.0f} s")


if __name__ == "__main__":
    main()
