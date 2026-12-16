"""Building footprints from satellite images."""

import os

__version__ = "0.1.0"

# PostgreSQL/PostGIS can set these for the whole PC. They point to an older map
# database that confuses rasterio. Removing them here only affects this program.
for _name in ("PROJ_LIB", "PROJ_DATA", "GDAL_DATA"):
    os.environ.pop(_name, None)
