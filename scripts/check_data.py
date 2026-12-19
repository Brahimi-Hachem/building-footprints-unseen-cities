"""Check that the images and labels of one city are complete."""

import sys

from footprints.paths import image_path, label_path, tile_numbers

EXPECTED = {"khartoum": 1012, "paris": 1148, "vegas": 3851, "shanghai": 4582}

city = sys.argv[1] if len(sys.argv) > 1 else "khartoum"
numbers = tile_numbers(city)
missing = [n for n in numbers if not label_path(n, city).exists()]
size_mb = sum(image_path(n, city).stat().st_size for n in numbers) / 1e6
print("city:", city)
print("images:", len(numbers))
print("images without a label file:", len(missing))
print(f"image size: {size_mb:.0f} MB")
assert len(numbers) == EXPECTED[city] and not missing, "Extract the archive again"
print("data check OK")