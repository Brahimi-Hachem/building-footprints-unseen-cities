"""Train one network on the training blocks and keep the best epoch.

Every epoch is also written to last.pt. Run the same command again after a stop,
and training goes on from the last finished epoch.
"""

import argparse
import csv
import json
import time

from footprints.dataset import Tiles
from footprints.model import building_loss, make_model, predict
from footprints.paths import OUTPUTS
from footprints.scoring import pixel_counts, pixel_iou
from footprints.splits import load_split

import torch
from torch.utils.data import DataLoader

parser = argparse.ArgumentParser()
parser.add_argument("name", help="name of this run, for example small or unet")
parser.add_argument("--model", default="pretrained", help="small, pretrained, efficientnet-b5...")
parser.add_argument("--epochs", type=int, default=20)
parser.add_argument("--batch", type=int, default=16)
parser.add_argument("--lr", type=float, default=3e-4)
parser.add_argument("--colours", action="store_true", help="strong random colour changes")
parser.add_argument("--also-train-on", help="one more training city, for example shanghai")


def check(model, loader):
    """Pixel IoU on the validation tiles."""
    model.eval()
    counts = 0
    for images, masks in loader:
        chance = predict(model, images.cuda(non_blocking=True)).cpu()
        counts = counts + pixel_counts((chance > 0.5).numpy(), masks.numpy())
    return pixel_iou(counts)


def main():
    args = parser.parse_args()
    torch.manual_seed(0)
    folder = OUTPUTS / "runs" / args.name
    folder.mkdir(parents=True, exist_ok=True)

    train, val = load_split("train"), load_split("val")  # Paris and Las Vegas
    if args.also_train_on:
        train += load_split("train", args.also_train_on)
    loader = DataLoader(
        Tiles(train, augment=True, colours=args.colours),
        batch_size=args.batch,
        shuffle=True,
        drop_last=True,
        num_workers=6,
        pin_memory=True,
        persistent_workers=True,
    )
    val_loader = DataLoader(Tiles(val), batch_size=8, num_workers=3, persistent_workers=True)

    model = make_model(args.model).cuda()
    print(
        f"{sum(p.numel() for p in model.parameters()) / 1e6:.1f} million weights,"
        f" {len(train)} training tiles, {len(val)} validation tiles"
    )
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr)
    schedule = torch.optim.lr_scheduler.OneCycleLR(
        optimizer, max_lr=args.lr, total_steps=args.epochs * len(loader)
    )

    best, log, before = 0.0, [], 0.0
    checkpoint = folder / "last.pt"
    if checkpoint.exists():
        state = torch.load(checkpoint, weights_only=True)
        model.load_state_dict(state["model"])
        optimizer.load_state_dict(state["optimizer"])
        schedule.load_state_dict(state["schedule"])
        best, log, before = state["best"], state["log"], state["minutes"]
        torch.manual_seed(len(log))  # new crops, not the ones of epoch 1 again
        print(f"going on after epoch {len(log)}")

    start = time.perf_counter()
    for epoch in range(len(log) + 1, args.epochs + 1):
        model.train()
        total = 0.0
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
        iou = check(model, val_loader)
        log.append(
            {"epoch": epoch, "loss": round(total / len(loader), 4), "val_iou": round(iou, 4)}
        )
        note = ""
        if iou > best:
            best, note = iou, "  saved"
            torch.save(model.state_dict(), folder / "model.pt")
        minutes = before + (time.perf_counter() - start) / 60
        state = {"model": model.state_dict(), "optimizer": optimizer.state_dict()}
        state |= {"schedule": schedule.state_dict(), "best": best, "log": log, "minutes": minutes}
        torch.save(state, folder / "last.tmp")
        (folder / "last.tmp").replace(checkpoint)  # never a half-written file
        print(
            f"epoch {epoch:3d}  loss {total / len(loader):.3f}  val IoU {iou:.3f}"
            f"  {minutes:5.1f} min{note}",
            flush=True,
        )

    with open(folder / "log.csv", "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, log[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(log)
    facts = vars(args) | {
        "best_val_iou": round(best, 4),
        "minutes": round(before + (time.perf_counter() - start) / 60, 1),
        "gpu_memory_gb": round(torch.cuda.max_memory_allocated() / 1024**3, 1),
    }
    (folder / "run.json").write_text(json.dumps(facts, indent=2), encoding="utf-8")
    print(json.dumps(facts))


if __name__ == "__main__":
    main()
