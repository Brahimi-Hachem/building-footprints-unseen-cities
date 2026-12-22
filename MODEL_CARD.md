# Model card: building footprints

## What it does

Input: a 650 x 650 pixel RGB satellite image, about 0.3 m per pixel, stretched to 8 bits per band.
Output: the chance of "building" for each pixel, then building shapes with an area in m².

## The models

| Name | Trained on | Use in this project |
|---|---|---|
| `unet` | 3,470 tiles of Las Vegas and Paris | The first model |
| `shanghai` | The same and 3,213 tiles of Shanghai | Best of three attempts without Khartoum training labels |
| `local_025_0` to `local_100_4` | `shanghai`, then 25, 50 or 100 tiles of Khartoum | 15 models for the label curve |

All are U-Nets with a ResNet-34 encoder that started from ImageNet photos, 24.4 million weights.
Images: SpaceNet 2, taken in 2015 and 2016. The best epoch, the threshold, the smallest area and the smoothing
were chosen on separate validation blocks of Las Vegas and Paris. The local models keep the settings of `shanghai`.
Training on one RTX 5060 Ti took 24 minutes (`unet`), 39 minutes (`shanghai`) and 2 minutes (each local model).
The weights are not in the repository.

## Results

F1 per building. A match needs an IoU of at least 0.5. Intervals: 95%, bootstrap over blocks of tiles.
The Las Vegas and Paris test blocks touch training blocks (no gap), so their scores may be a little optimistic.

| Model | Test | Tiles | F1 | 95% interval |
|---|---|---|---|---|
| `unet` | Las Vegas, blocks never used | 587 | 0.871 | 0.856 to 0.886 |
| `unet` | Paris, blocks never used | 188 | 0.695 | 0.629 to 0.743 |
| `unet` | Khartoum, whole city, never seen | 1,012 | 0.135 | 0.119 to 0.155 |
| `unet` | Khartoum, final test | 421 | 0.152 | 0.122 to 0.185 |
| `shanghai` | Khartoum, final test | 421 | 0.256 | 0.217 to 0.298 |
| `shanghai` | Shanghai, blocks never used | 685 | 0.522 | 0.500 to 0.545 |
| 25 local tiles, average of 5 | Khartoum, final test | 421 | 0.412 | 0.376 to 0.447 |
| 50 local tiles, average of 5 | Khartoum, final test | 421 | 0.443 | 0.410 to 0.474 |
| 100 local tiles, average of 5 | Khartoum, final test | 421 | 0.453 | 0.420 to 0.485 |

Validation, for comparison: a model that only sees the colour of one pixel gets F1 0.133 in Paris and
0.322 in Las Vegas. The first model gets 0.685 and 0.867 there.
Human masks sent through the same polygon step get 0.98 to 0.99 in all three cities, so most errors come from
the network.

## Where it fails

- In a city it did not train on. There the first model mostly draws nothing: in Khartoum it finds 9% of the
  buildings.
- On small buildings. Under 50 m² the first model finds about 3 of 10, even in its training cities.
- On houses that stand wall to wall. In Paris 15% of the buildings share one drawn shape with a neighbour.
- In Khartoum, on flat roofs with walls and yards around them. The shapes it draws there are often only a
  bright part of a roof.
- With 100 local tiles it still misses 59% of the buildings in Khartoum, and half of its shapes have no match.

## Use

For learning and research. Not for emergency response, property, legal or military decisions.
It was tested in four cities. It says nothing about other cities, other satellites or other years.
The Khartoum images are from April 2015, before the war that began in 2023.
Maps of homes can harm people. Look at what a map shows before you share it.

## Licence and credit

Training data: SpaceNet 2 by SpaceNet Partners, CC BY-SA 4.0. If weights are shared, use the same licence.
