"""Every file location in one place."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
KHARTOUM = ROOT / "data" / "raw" / "AOI_5_Khartoum_Train"
WEB_DATA = ROOT / "web" / "data"


def image_path(number):
    return KHARTOUM / "RGB-PanSharpen" / f"RGB-PanSharpen_AOI_5_Khartoum_img{number}.tif"


def label_path(number):
    return KHARTOUM / "geojson" / "buildings" / f"buildings_AOI_5_Khartoum_img{number}.geojson"
