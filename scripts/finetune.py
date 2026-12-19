"""Go on training the winner on a few Khartoum tiles: every size, every draw.

Models that are already there are skipped, so the same command goes on after a stop.
"""

import argparse
import csv
import json
import time

from footprints.dataset import Tiles
from footprints.model import building_loss, make_model
from footprints.paths import OUTPUTS, ROOT

import torch
from torch.utils.data import DataLoader, RandomSampler

parser = argparse.ArgumentParser()
parser.add_argument("start", help="the run to start from")
parser.add_argument("--sizes", type=int, nargs="+", default=[25, 50, 100])
parser.add_argument("--draws", type=int, default=5)
parser.add_argument("--steps", type=int, default=500)
parser.add_argument("--batch", type=int, default=16)
parser.add_argument("--lr", type=float, default=1e-4)


def finetune(args, size, draw):
    folder = OUTPUTS / "runs" / f"local_{size:03d}_{draw}"
    if (folder / "run.json").exists():
        return
    folder.mkdir(parents=True, exist_ok=True)
    with open(ROOT / "splits" / "local_draws.csv", encoding="utf-8") as file:
        rows = [r for r in csv.DictReader(file) if int(r["draw"]) == draw]
    tiles = [("khartoum", int(r["number"])) for r in rows if int(r["place"]) < size]

    start = json.loads((OUTPUTS / "runs" / args.start / "run.json").read_text(encoding="utf-8"))
    model = make_model(start["model"])
    weights = torch.load(OUTPUTS / "runs" / args.start / "model.pt", weights_only=True)
    model.load_state_dict(weights)
    model.cuda().train()

    torch.manual_seed(draw)
    data = Tiles(tiles, augment=True, colours=start.get("colours", False))
    loader = DataLoader(
        data,
        batch_size=args.batch,
        sampler=RandomSampler(data, num_samples=args.steps * args.batch),
        num_workers=6,
        pin_memory=True,
    )
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr)
    schedule = torch.optim.lr_scheduler.OneCycleLR(
        optimizer, max_lr=args.lr, total_steps=args.steps
    )
    total, clock = 0.0, time.perf_counter()
    for images, masks in loader:
        images, masks = images.cuda(non_blocking=True), masks.cuda(non_blocking=True)
        with torch.autocast("cuda", dtype=torch.bfloat16):
            scores = model(images)
        loss = building_loss(scores.float(), masks)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        schedule.step()
        total += loss.item()
    minutes = (time.perf_counter() - clock) / 60
    torch.save(model.state_dict(), folder / "model.pt")
    facts = {"name": folder.name, "start": args.start, "model": start["model"]}
    facts |= {"tiles": len(tiles), "draw": draw, "steps": args.steps, "batch": args.batch}
    facts |= {"lr": args.lr, "mean_loss": round(total / args.steps, 4)}
    facts |= {"minutes": round(minutes, 1)}
    (folder / "run.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
    print(f"{folder.name}  mean loss {total / args.steps:.3f}  {minutes:.1f} min", flush=True)


def main():
    args = parser.parse_args()
    for draw in range(args.draws):
        for size in args.sizes:
            finetune(args, size, draw)


if __name__ == "__main__":
    main()
