"""Check that the Khartoum images and labels are complete."""

from footprints.paths import KHARTOUM, image_path, label_path

images = list((KHARTOUM / "RGB-PanSharpen").glob("*.tif"))
labels = list((KHARTOUM / "geojson" / "buildings").glob("*.geojson"))
print("images:", len(images))
print("labels:", len(labels))

numbers = [path.stem.split("img")[-1] for path in images]
missing = [n for n in numbers if not label_path(n).exists()]
print("images without a label file:", len(missing))
size_mb = sum(path.stat().st_size for path in images) / 1e6
print(f"image size: {size_mb:.0f} MB")
assert len(images) == len(labels) == 1012 and not missing, "Extract the archive again (A2, step 5)"
assert image_path(134).exists()
print("data check OK")
