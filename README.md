# Building footprints in cities the model never saw

How well does a building-detection model work in a city it never saw,
and how much do a few local labels help?

![Map of one Khartoum tile](docs/map.png)

## Status

Part A done: data checks and a web map of human-drawn labels.
No model yet. No accuracy results yet.

## What works today

- Checks that all 1,012 Khartoum images have their label file.
- Turns dark 16-bit satellite images into readable pictures.
- Measures each building in square metres, in the right UTM zone.
- Shows one tile on a web map. Click a building to read its area.

Tile 134 has 44 buildings. 12 are cut by the tile edge.
The other 32 have a median area of 263.9 m² (from 11.7 to 526.4 m²).

## Data

SpaceNet 2 (Khartoum, images from 2015), CC BY-SA 4.0.
Source, download and known problems: [notes/data.md](notes/data.md)

## Run it

Tested on Windows 11 with Python 3.12, in PowerShell.

```powershell
git clone https://github.com/Brahimi-Hachem/building-footprints-unseen-cities.git
cd building-footprints-unseen-cities
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install --no-deps -e .
python -m pytest -q
```

The map of tile 134 is already in the repository, so you can open it without the 5 GB download:

```powershell
python -m http.server 8123 --bind 127.0.0.1 --directory web
```

Then open http://127.0.0.1:8123.

To build the map for another tile, download the images first (notes/data.md), then:

```powershell
python scripts/check_data.py
python scripts/make_web_data.py 908
```

## How it is organised

| Path | Content |
|---|---|
| `src/footprints/viewing.py` | Contrast stretch |
| `src/footprints/geo.py` | UTM zone, areas, shapes for the web |
| `src/footprints/paths.py` | File locations |
| `scripts/` | Checks, tile viewer, web data |
| `tests/` | 12 tests on small examples with known answers |
| `web/` | The map page and its data |
| `notes/` | Data notes, decisions, work log |

## Limits

- Shapes on the map are human labels, not predictions.
- One tile only. Research and education use.
- The images are from April 2015. They do not show Khartoum today.

## Planned

- Model trained on Las Vegas and Paris, tested on Khartoum.
- Effect of 0, 25, 50 and 100 local training tiles.

## Credits and licence

Images and building labels: SpaceNet 2 by SpaceNet Partners, CC BY-SA 4.0
(https://creativecommons.org/licenses/by-sa/4.0/).
Changes: contrast stretched, labels reformatted, areas added.
Street map: OpenStreetMap contributors.
