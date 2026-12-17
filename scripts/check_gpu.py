"""Check that PyTorch can use the graphics card, and measure how much faster it is."""

import time

import torch
import torch.nn.functional as F

assert torch.cuda.is_available(), "PyTorch cannot see the graphics card"
card = torch.cuda.get_device_properties(0)
print("torch   ", torch.__version__)
print("card    ", card.name)
print(f"memory   {card.total_memory / 1024**3:.1f} GB")


def seconds(device):
    """Time 20 convolutions of 8 crops with 64 filters, on one device."""
    images = torch.rand(8, 64, 256, 256, device=device)
    filters = torch.rand(64, 64, 3, 3, device=device)
    F.conv2d(images, filters, padding=1).sum().item()  # warm-up, not counted
    start = time.perf_counter()
    for _ in range(20):
        answer = F.conv2d(images, filters, padding=1)
    answer.sum().item()  # forces the program to wait for the real result
    return time.perf_counter() - start


cpu, gpu = seconds("cpu"), seconds("cuda")
print(f"CPU      {cpu:.2f} s")
print(f"GPU      {gpu:.3f} s, {cpu / gpu:.0f} times faster")
print("gpu check OK")