# Data notes: SpaceNet 2, Khartoum

## Source

- Page: https://spacenet.ai/spacenet-buildings-dataset-v2/
- Licence: CC BY-SA 4.0. Credit: SpaceNet Partners.
- Image date: 13 April 2015. It does not show the city today.
- File: SN2_buildings_train_AOI_5_Khartoum.tar.gz, 5,071,429,867 bytes.
- Used: RGB-PanSharpen images and building labels.

## Download and extract

From the project folder, in PowerShell. Have 10 GB free.

```powershell
mkdir data\raw -Force
$url = "https://spacenet-dataset.s3.amazonaws.com/spacenet/SN2_buildings/tarballs/SN2_buildings_train_AOI_5_Khartoum.tar.gz"
curl.exe -L -C - --retry 5 -o data\raw\khartoum.tar.gz $url
(Get-Item data\raw\khartoum.tar.gz).Length

$part = "AOI_5_Khartoum_Train"
tar.exe -xzf data\raw\khartoum.tar.gz -C data\raw "$part/RGB-PanSharpen" "$part/geojson" "$part/summaryData"
python scripts/check_data.py
```

The last line must be `data check OK`. The archive can then be deleted.

## What is inside

| Fact | Value |
|---|---|
| Images, each with a label file | 1,012 |
| Image shape | 3 bands, 650 x 650 pixels, uint16 |
| Coordinates | Degrees (EPSG:4326) |
| Pixel size | 0.0000027 degrees, about 0.3 m |
| Building shapes | 25,133 |
| Shapes cut by a tile edge | 7,245 |

## Known problems

- `Shape_Area` is in Web Mercator. On whole buildings of tile 134 it is about 8% too big.
  This project measures its own areas in UTM.
- For cut buildings `Shape_Area` can be very wrong: up to 35 times the visible part in tile 134.
- Buildings at the tile edge are cut (`partialBuilding` = 1). Their area is not the real size.
- 320 tiles have pixels with no image (0 in all three bands). The contrast stretch ignores them.
- 88 tiles have no buildings.
- The files do not say which band is red. Pixel (517, 211) of tile 134, on a red roof,
  reads 691, 547, 378, which fits the order red, green, blue.
