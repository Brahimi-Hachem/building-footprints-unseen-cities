# Decisions

## Measure areas in UTM, not Web Mercator

- Options: Web Mercator, UTM, an equal-area projection.
- Chose: UTM, with the zone computed from the data. Khartoum is zone 36N (EPSG:32636).
- Why: the tile is small and inside one zone, and the error is under 0.1%.
- Would change if: the data crosses several zones or covers a whole country.

## Stretch contrast between the 2% and 98% values

- Options: minimum and maximum, percentiles.
- Chose: the 2% and 98% percentiles, for each band alone, without the empty pixels.
- Why: one shiny roof can take the whole range when the maximum is used.
- Cost: the darkest 2% and the brightest 2% lose their detail. Colours are not exact.
- Would change if: the picture is for measuring. This stretch is only for looking.

## Use rasterio 1.4.3, not the newest version

- Options: 1.5.2, 1.4.3.
- Chose: 1.4.3.
- Why: Windows Smart App Control blocks 1.5.2 on this PC, and the protection stays on.
- Would change if: a newer version is allowed, or the work moves to Linux.

## Keep Khartoum for testing

- Options: train on Khartoum too, or keep it away from training.
- Chose: train on Las Vegas and Paris, and test on Khartoum.
- Why: the question is how a model works in a city it never saw.
- Would change if: the question changes. The label curve uses some Khartoum tiles,
  kept apart from the test tiles (see the zones below).

## Keep raw images out of Git

- Options: commit the images, or write down how to get them.
- Chose: ignore `data/raw/`. Commit only the small web files of one tile.
- Why: the images of the four cities take about 26 GB, and the download is public.
- Would change if: the source goes offline.

## Split tiles by blocks, not one by one

- Options: shuffle single tiles, or whole blocks of 5 x 5 neighbouring tiles.
- Chose: blocks. 70% train, 15% validation, 15% test, for Las Vegas and Paris.
- Why: neighbouring tiles show the same streets. Mixed over the split, the score would be too good.
- Would change if: the tiles were far apart from each other.

## Freeze the model and the recipe before Khartoum is scored

- The recipe is the threshold, the smallest area and the smoothing of the outlines.
- It is chosen on the validation blocks of Las Vegas and Paris only.
- Khartoum is scored once with the first model. Nothing in that model changes after it.
- A trial run of the same code on 16 December 2026 had already scored all of Khartoum (F1 0.135).
  So a low score was expected here. The code was not changed because of it.

## Cut Khartoum into three zones

- Written on 19 December 2026, before any of the trainings below: `splits/khartoum_zones.csv`.
- DEV (221 tiles) chooses between models. The pool (269 tiles) gives the local training tiles.
  FINAL (421 tiles) is locked until every choice is made.
- The city is cut into quarters of 10 x 10 tiles. A fixed seed deals them to the zones.
  Only positions were used, no picture, no label, no score.
- Tiles that touch another zone are left out (101 gap tiles), so no building is in two zones.
- Error pictures and maps show DEV tiles only.
- Weak point: FINAL was inside the all-Khartoum score of the first model. Nothing was tuned on that score,
  but FINAL is not completely unseen by us.

## Three attempts without local training labels, fixed in advance

- Each run changes one thing compared with the first model. All other settings stay.
  1. `colour`: stronger random changes of colour, contrast and brightness.
  2. `efficientnet`: the largest EfficientNet encoder (B0 to B7) that trains on a 16 GB card
     with the same batch of 16 crops of 512 pixels.
  3. `shanghai`: Shanghai as a third training city.
- The best epoch and the recipe come from the validation blocks of Las Vegas and Paris, as before.
- The winner is the run with the highest F1 on DEV. Every run is reported.
- Not tried: a model pretrained on satellite images.

## The label curve, fixed in advance

- Start: the winner of the three runs. Sizes: 0, 25, 50 and 100 Khartoum tiles from the pool.
- Five random draws per size. Inside one draw the 25 tiles are part of the 50, and the 50 of the 100,
  so a bigger size really means "the same tiles and more".
- Only tiles with an image on at least half of their area can be drawn. Labels play no role in it.
- Every model gets the same training: 500 steps of 16 crops, learning rate 0.0001, last weights kept,
  the threshold and the polygon recipe of the winner unchanged.
- FINAL is scored once, for all points, the first model and the winner.
- "Still rising" is said only if the 95% interval of the difference is above 0. "Flat" is said only
  if that interval stays within 0.02 of 0. Everything else is "cannot tell".

## What came out of these rules

Written after the results.

- Largest EfficientNet that fits: B4 with 11.5 GB. B5, B6 and B7 need more than the 14.5 GB that are free
  next to the screen. B4 has fewer weights than the ResNet-34 U-Net (20.2 against 24.4 million) but does more work per pixel.
- Winner on DEV: `shanghai`. Its model and recipe were not changed afterwards.
- `shanghai` has 6,683 training tiles instead of 3,470 and the same 20 epochs, so it also had about twice as
  many training steps. The run cannot tell which of the two helped.
- The label curve was looked at on DEV before FINAL was scored, to test the scripts. Nothing was changed.
- The step from 50 to 100 tiles has the interval -0.000 to +0.019, so the rule says "flat". A check afterwards with
  larger groups of tiles gave -0.000 to +0.020, just over the limit, which is "cannot tell". Both are reported.
- These files were committed after all runs, so the Git history does not prove the order.
