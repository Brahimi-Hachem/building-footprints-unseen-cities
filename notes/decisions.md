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
- Chose: train on Las Vegas and Paris, and test on Khartoum. This is planned, not done yet.
- Why: the question is how a model works in a city it never saw.
- Would change if: the question changes. The local-labels experiment will use
  some Khartoum tiles, kept apart from the test tiles.

## Keep raw images out of Git

- Options: commit the images, or write down how to get them.
- Chose: ignore `data/raw/`. Commit only the small web files of one tile.
- Why: the images take 2.6 GB, and the download is public.
- Would change if: the source goes offline.
