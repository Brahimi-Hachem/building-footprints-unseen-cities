"""Check that every library loads and that map conversions work."""

import sys

import footprints

import geopandas
import matplotlib
import numpy
import rasterio
import rasterio.features
from rasterio.crs import CRS

print("python    ", sys.version.split()[0])
for library in (footprints, numpy, matplotlib, rasterio, geopandas):
    print(f"{library.__name__:<11}{library.__version__}")
assert CRS.from_epsg(32636).is_projected
print("map check  OK")
