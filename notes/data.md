# Data notes: SpaceNet 2

Four cities from one dataset. Khartoum came first, so its part has the most detail.

# Khartoum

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

# Las Vegas, Paris and Shanghai

Las Vegas and Paris are the training cities. Shanghai was added for one of the three attempts without local training labels.

| | Las Vegas | Paris | Shanghai | Khartoum |
|---|---|---|---|---|
| Archive, `SN2_buildings_train_AOI_...` | `2_Vegas` | `3_Paris` | `4_Shanghai` | `5_Khartoum` |
| Archive size in bytes | 25,640,007,327 | 5,726,224,966 | 25,106,554,851 | 5,071,429,867 |
| Image date | 22 October 2015 | 29 February 2016 | 6 June 2015 | 13 April 2015 |
| Images, each with a label file | 3,851 | 1,148 | 4,582 | 1,012 |
| Building shapes | 108,943 | 16,478 | 68,762 | 25,133 |
| Tiles without buildings | 235 | 515 | 1,229 | 88 |
| Building share of the pixels with an image | 19.4% | 7.6% | 12.8% | 19.9% |
| Pixels with no image | 2.7% | 8.7% | 5.5% | 18.0% |

Image dates: table 1 of the SpaceNet paper (https://arxiv.org/abs/1807.01232). All other numbers are
measured on the files.

Download and extract, for example Shanghai. Only two folders per city are needed, so the archives
can be deleted afterwards. For all four cities that leaves about 26 GB in `data/raw` and 9 GB in `data/prepared`.

```powershell
$url = "https://spacenet-dataset.s3.amazonaws.com/spacenet/SN2_buildings/tarballs/SN2_buildings_train_AOI_4_Shanghai.tar.gz"
curl.exe -L -C - --retry 5 -o data\raw\shanghai.tar.gz $url
$part = "AOI_4_Shanghai_Train"
tar.exe -xzf data\raw\shanghai.tar.gz -C data\raw "$part/RGB-PanSharpen" "$part/geojson"
python scripts/check_data.py shanghai
python scripts/prepare_tiles.py shanghai
```

# Split files

| File | Content |
|---|---|
| `splits/tiles.csv` | Every tile with its block and its split: train, val, test, or unseen for Khartoum |
| `splits/khartoum_zones.csv` | Khartoum only: dev, pool, final or gap |
| `splits/local_draws.csv` | The pool tiles of each random draw, in order |

Blocks are 5 x 5 tiles, a bit less than 1 km wide. Khartoum zones are made of quarters of 10 x 10 tiles.

# Known problems of the labels

- In some Khartoum tiles one label goes around a whole row of houses (tile 1512). A model that draws
  single houses gets no match there.
- Colours after the contrast stretch are not real colours. Each tile is stretched alone.
