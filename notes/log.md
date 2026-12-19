# Work log

Newest first.

## Write-up

- Did: report, model card, README, map page with a switch between two models.
- Learned: the second half of the label curve needs careful words. The rule says "flat", but only just.
- Next: publish. Then maybe colours and Shanghai together, planned before it is run.

## Final test

- Did: scored the first model, the winner and the 15 local models on the locked tiles, once.
- Result: F1 0.152 for the first model, 0.256 with Shanghai, then 0.412, 0.443 and 0.453 with 25, 50 and 100
  local tiles.
- Learned: 25 tiles bring the most. From 50 to 100 the gain is at most about 0.02.

## Label curve

- Did: 15 models from five random draws of pool tiles, 2 minutes each. A first look on DEV to test the scripts.
- Learned: five draws of 25 tiles differ by up to 0.04. Draws of 100 differ by 0.01, partly because they share
  many tiles.

## Three attempts without local training labels

- Did: colours, EfficientNet-B4 and Shanghai, one change each. DEV scores 0.137, 0.098 and 0.187, against 0.095.
- Learned: validation scores at home were almost equal (0.822 to 0.832) and said nothing about Khartoum.
  A third city helped most.
- Learned: Khartoum roofs are not harder to tell from the ground by brightness than roofs in Las Vegas.
  The ground itself is lighter.
- Problem: EfficientNet-B5 to B7 do not fit on the card with a batch of 16. B4 needs 11.5 GB.
- Not good: some of the random colour changes were too dark. Not changed, because three runs were planned.

## Khartoum, first score

- Did: scored the frozen model on all 1,012 tiles. F1 0.135. Cut the city into three zones before that.
- Checked: human masks through the same steps get 0.987, so the low score is not a bug in the steps.
- Learned: the model mostly stays silent. Where it draws, it is often only a bright part of a roof.

## First model

- Did: scorer, colour-only baseline, small U-Net, U-Net with ResNet-34, polygons, validation and test scores.
- Result: test F1 0.871 in Las Vegas and 0.695 in Paris. The baseline gets 0.322 and 0.133 on validation.
- Checked: the scorer against a second way of matching, on 120 real tiles. Both found 2,184 matches.
- Problem: two programs on the card at the same time used up the memory of Ubuntu. One at a time works.

## Masks, splits and more cities

- Did: GPU check, Las Vegas and Paris, splits by blocks, labels as pixel masks.

## Documentation

- Did: README, data notes, decisions, this log, full list of installed versions.
- Learned: 320 tiles have pixels with no image.
- Next: the model.

## Map works

- Did: tile 134 on a web map with 44 buildings, areas in UTM, 6 tests for `geo.py`.
- Learned: the dataset's own area column is about 8% too big, because it is in Web Mercator.
- Next: write the documentation.

## Images are readable

- Did: contrast stretch with 6 tests, and a viewer. Looked at tiles 134, 908, 5 and 1332.
- Learned: the raw image looks black because it uses under 3% of the 16-bit range.
- Next: put one tile on a map.

## Data is complete

- Did: downloaded Khartoum and checked 1,012 images against 1,012 label files.
- Next: look at the images.

## Setup

- Did: project structure, Python environment, fixed versions, environment check.
- Next: get the data.
