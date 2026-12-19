"""Every file location in one place."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data" / "raw"
PREPARED = ROOT / "data" / "prepared"
OUTPUTS = ROOT / "outputs"
RESULTS = ROOT / "results"
WEB_DATA = ROOT / "web" / "data"

CITIES = {
    "vegas": "AOI_2_Vegas",
    "paris": "AOI_3_Paris",
    "khartoum": "AOI_5_Khartoum",
    "shanghai": "AOI_4_Shanghai",
}


def city_folder(city):
    return RAW / f"{CITIES[city]}_Train"


def image_path(number, city="khartoum"):
    return city_folder(city) / "RGB-PanSharpen" / f"RGB-PanSharpen_{CITIES[city]}_img{number}.tif"


def label_path(number, city="khartoum"):
    folder = city_folder(city) / "geojson" / "buildings"
    return folder / f"buildings_{CITIES[city]}_img{number}.geojson"


def tile_numbers(city):
    """Return the numbers of all images of one city, sorted."""
    files = (city_folder(city) / "RGB-PanSharpen").glob("*.tif")
    return sorted(int(path.stem.split("img")[-1]) for path in files)