"""Find the largest EfficientNet that trains on this card with the settings of train.py."""

from footprints.model import building_loss, make_model

import torch

ROOM_GB = 14.5  # the screen and Windows need the rest of the 16 GB
card = torch.cuda.get_device_properties(0).total_memory / 1024**3
torch.cuda.set_per_process_memory_fraction(ROOM_GB / card)

for size in range(7, -1, -1):
    name = f"efficientnet-b{size}"
    torch.cuda.empty_cache()
    torch.cuda.reset_peak_memory_stats()
    model = make_model(name).cuda()
    optimizer = torch.optim.AdamW(model.parameters(), lr=3e-4)
    try:
        for _ in range(4):  # the optimizer takes its memory in the first step
            images = torch.rand(16, 3, 512, 512, device="cuda")
            masks = torch.randint(0, 2, (16, 512, 512), device="cuda")
            with torch.autocast("cuda", dtype=torch.bfloat16):
                scores = model(images)
            loss = building_loss(scores.float(), masks)
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
    except torch.cuda.OutOfMemoryError:
        print(f"{name}: needs more than {ROOM_GB} GB")
        del model, optimizer
        images = masks = scores = loss = None
        continue
    print(f"{name}: fits, {torch.cuda.max_memory_reserved() / 1024**3:.1f} GB")
    break
