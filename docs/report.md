# What are local labels worth?

One-page report. All numbers come from `results/`.

**Question.** A model learned to draw buildings from satellite images of Las Vegas and Paris.
How well does it work in Khartoum, and how much do 25, 50 or 100 labelled Khartoum tiles help?

![F1 in Khartoum for 0, 25, 50 and 100 local training tiles](label_curve.png)

## Method

- **Data.** SpaceNet 2: tiles of about 200 x 200 m, 0.3 m per pixel, with human building outlines.
- **Score.** F1 per building. A building is found if the two shapes overlap with IoU of at least 0.5.
- **First model.** U-Net with a ResNet-34 encoder, trained on Las Vegas and Paris. The best epoch, the
  threshold and the polygon settings were chosen on separate blocks of these two cities.
- **Zones.** Khartoum was cut into DEV (221 tiles, to choose), a pool (269 tiles, to train) and
  FINAL (421 tiles, locked). 101 border tiles are not used. This was fixed before any of the runs below.
- **Without local labels.** Three runs with one change each. The best one on DEV went on.
- **With local labels.** The winner was trained further on 25, 50 and 100 random pool tiles. Five draws
  per size, 500 steps each. All settings were fixed in advance and not tuned.
- **Final test.** All models were scored on FINAL once, together. The 95% intervals come from
  drawing the 45 blocks of FINAL, and the five models per size, 2,000 times.

## Results

The first model, before anything else: F1 0.871 (95% interval 0.856 to 0.886) on new blocks of Las Vegas,
0.695 (0.629 to 0.743) on new blocks of Paris, and 0.135 (0.119 to 0.155) on the whole of Khartoum.
Human masks sent through the same steps get 0.987 in Khartoum, so the low score is not a fault in the steps.

| Attempt without local labels | F1 on DEV | 95% interval |
|---|---|---|
| First model | 0.095 | 0.079 to 0.112 |
| Stronger colour and brightness changes | 0.137 | 0.117 to 0.165 |
| Another encoder, EfficientNet-B4 (more computing per pixel, fewer weights) | 0.098 | 0.082 to 0.120 |
| **Shanghai as a third training city** | **0.187** | 0.153 to 0.232 |

| On FINAL, 10,167 buildings | F1 | 95% interval | Precision | Recall | Change from the row above |
|---|---|---|---|---|---|
| First model | 0.152 | 0.122 to 0.185 | 0.27 | 0.11 | |
| With Shanghai, 0 local tiles | 0.256 | 0.217 to 0.298 | 0.37 | 0.20 | +0.104 (0.089 to 0.117) |
| 25 local tiles | 0.412 | 0.376 to 0.447 | 0.44 | 0.39 | +0.156 (0.123 to 0.189) |
| 50 local tiles | 0.443 | 0.410 to 0.474 | 0.50 | 0.40 | +0.031 (0.013 to 0.051) |
| 100 local tiles | 0.453 | 0.420 to 0.485 | 0.51 | 0.41 | +0.010 (0.000 to 0.019) |

## What the data supports

- The first 25 tiles, about 700 outlines, bring more than any change made without local labels.
- After 25 tiles the curve bends. The step to 50 tiles is small but clear.
- From 50 to 100 tiles the gain is at most about 0.02. The rule fixed in advance calls this "flat",
  but only just. With larger groups of tiles in the interval, the same step is "cannot tell", and on DEV it
  is a very small rise. So: nearly level for this recipe. Nothing is known beyond 100 tiles.
- The score at home said little about Khartoum. In validation the four models were within 0.01 pixel IoU
  of each other. On DEV the best one had twice the F1 of the first model.

## What it does not support

- **"Khartoum is solved."** With 100 tiles the model still misses 59% of the buildings. For comparison,
  the winner of the 2017 SpaceNet challenge reached F1 0.54 in Khartoum, with far more local
  training data and on other test tiles.
- **Why Shanghai helped.** It brought new streets, and also twice as many training steps.
- **That labels stop helping in general.** The level part may come from this recipe: 500 steps, one
  learning rate, one starting model.
- **Other cities.** One unseen city was tested.

## Weak points

- FINAL was inside the whole-Khartoum score of the first model (F1 0.135). Nothing was chosen with
  that score, but these tiles were not completely untouched.
- The pool had 220 usable tiles, so two draws of 100 share almost half of their tiles.
  The spread between them looks smaller than it would in a larger pool.
- The Las Vegas and Paris test blocks all touch training blocks, with no gap tiles between them, so their
  scores may be a little optimistic. Gap tiles were used in Khartoum only.
- Each of the larger trainings was run from one starting seed. That luck is not in the intervals.
- The winner was chosen with the 221 labelled DEV tiles. "0 local tiles" means 0 for training.
- Some labels go around a whole row of houses, which no model of single houses can match.

Images and labels: SpaceNet 2 by SpaceNet Partners, CC BY-SA 4.0.
