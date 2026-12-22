# Building footprints in cities the model never saw

How well does a building-detection model work in a city it never saw,
and how much do a few local labels help?

![F1 in Khartoum for 0, 25, 50 and 100 local training tiles](docs/label_curve.png)

## Result in short

1. A model trained on Las Vegas and Paris finds buildings well on new streets of Las Vegas (F1 0.87)
   and fairly well in Paris (0.70). In Khartoum, which it never saw, it fails: F1 0.14.
2. Without any Khartoum training label, the best of three attempts was a third training city, Shanghai.
   It raised F1 on the final Khartoum test from 0.15 to 0.26.
3. 25 labelled Khartoum tiles, about 700 outlines, raised it to 0.41. With 50 tiles it was 0.44,
   with 100 tiles 0.45. From 50 to 100 the gain is at most about 0.02.

Even the best model here misses more than half of the buildings in Khartoum.

One page with method, limits and all numbers: [docs/report.md](docs/report.md).
What the model can and cannot be used for: [MODEL_CARD.md](MODEL_CARD.md).

### The first model, trained on Las Vegas and Paris

| City | Role | Tiles | F1 per building | 95% interval |
|---|---|---|---|---|
| Las Vegas | training city, blocks never used | 587 | 0.871 | 0.856 to 0.886 |
| Paris | training city, blocks never used | 188 | 0.695 | 0.629 to 0.743 |
| **Khartoum** | **never seen in training or tuning** | 1,012 | 0.135 | 0.119 to 0.155 |

### Khartoum, final test on 421 tiles that had no part in any choice

| Model | Khartoum training tiles | F1 per building | 95% interval |
|---|---|---|---|
| First model | 0 | 0.152 | 0.122 to 0.185 |
| With Shanghai as a third training city | 0 | 0.256 | 0.217 to 0.298 |
| The same, then 25 local tiles | 25 | 0.412 | 0.376 to 0.447 |
| The same, then 50 local tiles | 50 | 0.443 | 0.410 to 0.474 |
| The same, then 100 local tiles | 100 | 0.453 | 0.420 to 0.485 |

The rows with local tiles are averages of five models, each trained on another random choice of tiles.

F1 is one number for two questions: how many buildings were found, and how many drawn shapes are right.
1 is perfect. A building counts as found if the drawn shape and the human shape overlap
by at least half of their joint area (IoU 0.5).

## See it

![Map of one Khartoum block with the shapes of the model](docs/model_map.png)

The page `web/model.html` shows one Khartoum block before and after local training.
Green shapes match a human label, orange ones do not. Click a shape to read its area.
A second page, `web/index.html`, shows the human labels of one tile.

## How it works

```text
satellite image -> contrast stretch -> U-Net -> chance per pixel -> shapes in metres -> score or map
```

- The network is a U-Net. Its encoder, a ResNet-34, started from ordinary photos (ImageNet).
- In Las Vegas and Paris, tiles are split by blocks of neighbouring tiles, so a tile and most of its neighbours
  are on the same side. The blocks themselves touch: every test block is next to a training block.
- The threshold and the polygon settings are chosen on Las Vegas and Paris only.
- Khartoum is cut into three zones: one to choose between models, one that gives training tiles,
  and one locked for the final test. Tiles on the border between zones are not used.
- Intervals come from drawing blocks of tiles, and the five models per size, again and again (bootstrap).

## Run it

### Tests and the map pages, on any computer

Tested on Windows 11 with Python 3.12, in PowerShell. No image download needed.

```powershell
git clone https://github.com/Brahimi-Hachem/building-footprints-unseen-cities.git
cd building-footprints-unseen-cities
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip install --no-deps -e .
python -m pytest -q
python -m http.server 8123 --bind 127.0.0.1 --directory web
```

Then open http://127.0.0.1:8123/model.html (the model) or http://127.0.0.1:8123 (human labels of one tile).
The tests of the network are skipped when PyTorch is not installed.

### The whole project

Training was done in Ubuntu 24.04 (WSL2) with one RTX 5060 Ti (16 GB).
`requirements-train.txt` has the versions. The download of the four cities is described in
[notes/data.md](notes/data.md). Then, in this order:

```bash
# data: splits and masks (splits/ is already in the repository)
python scripts/prepare_tiles.py paris vegas khartoum shanghai

# first model: train on Las Vegas and Paris, tune on their validation blocks, score
python scripts/baseline.py
python scripts/train.py unet
python scripts/predict.py unet val
python scripts/tune_recipe.py unet
python scripts/predict.py unet test
python scripts/evaluate.py unet test
python scripts/predict.py unet unseen --open-the-unseen-city
python scripts/evaluate.py unet unseen --open-the-unseen-city

# three attempts without local training labels: for each one train, predict val and dev, tune, evaluate dev
python scripts/train.py colour --colours
python scripts/train.py shanghai --also-train-on shanghai
python scripts/train.py efficientnet --model efficientnet-b4

# label curve: 15 models, then one score on the locked zone
python scripts/finetune.py shanghai
python scripts/predict.py RUN final --open-the-final-zone  # shanghai and the 15 local runs; unet is already predicted above
python scripts/score_curve.py shanghai final --open-the-final-zone
python scripts/plot_curve.py
python scripts/make_model_map.py
```

`train.py` goes on after the last finished epoch if it is stopped. Trained weights are not in the repository.

`results/unet_unseen.json` and `results/curve_final.json` are in the repository, and the scoring scripts
refuse to overwrite them. That is on purpose: the locked tiles are scored once. To repeat the work
for yourself, move these two files away first.

## How it is organised

| Path | Content |
|---|---|
| `src/footprints/` | The library: reading tiles, masks, splits, zones, network, polygons, scorer, intervals, label curve |
| `scripts/` | One small program per step |
| `splits/` | Which tile belongs where. Written before the training that uses it |
| `results/` | Scores as JSON, counts per tile as CSV, the frozen recipes |
| `docs/` | The figure and the one-page report |
| `notes/` | Data notes, decisions, work log |
| `tests/` | Small examples with known answers |
| `web/` | The two map pages and their data |

## Limits

- One unseen city and one kind of image. Other cities can be easier or harder.
- The final test tiles were part of the first whole-city score of the first model.
  Nothing was chosen with that score, but they were not completely untouched.
- The Las Vegas and Paris test blocks touch training blocks, with no gap between them. Streets and roofs
  continue across that border, so those two scores may be a little optimistic. Only Khartoum has gap tiles.
- Each of the larger trainings was run once, from one starting seed. The intervals do not include that luck.
- The images are from 2015 and 2016. They do not show Khartoum today.
- For research and learning. Not for emergency, property, legal or military decisions.

## Credits and licence

Images and building labels: SpaceNet 2 by SpaceNet Partners, CC BY-SA 4.0
(https://creativecommons.org/licenses/by-sa/4.0/).
Changes: contrast stretched, labels reformatted, areas added, model shapes added.
Paper: Van Etten, Lindenbaum and Bacastow, "SpaceNet: A Remote Sensing Dataset and Challenge Series",
https://arxiv.org/abs/1807.01232.
Network code: [segmentation-models-pytorch](https://github.com/qubvel-org/segmentation_models.pytorch) and PyTorch.
Street map: OpenStreetMap contributors.

Built with the help of AI tools.
