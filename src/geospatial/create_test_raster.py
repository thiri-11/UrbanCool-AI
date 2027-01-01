
from pathlib import Path
import math

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.transform import from_origin


ROOT = Path(__file__).resolve().parents[2]

GRID_PATH = ROOT / "data/processed/ycdc_grid_500m.gpkg"
OUTPUT_PATH = ROOT / "data/processed/synthetic_yangon_test.tif"

CRS = "EPSG:32647"
RESOLUTION = 500


def main():
    if not GRID_PATH.exists():
        raise FileNotFoundError(
            f"Grid dataset not found: {GRID_PATH}"
        )

    grid = gpd.read_file(GRID_PATH)

    if grid.empty:
        raise ValueError("Grid dataset is empty.")

    if grid.crs is None:
        raise ValueError("Grid dataset has no CRS.")

    grid = grid.to_crs(CRS)

    minx, miny, maxx, maxy = grid.total_bounds

    left = math.floor(minx / RESOLUTION) * RESOLUTION
    bottom = math.floor(miny / RESOLUTION) * RESOLUTION

    right = math.ceil(maxx / RESOLUTION) * RESOLUTION
    top = math.ceil(maxy / RESOLUTION) * RESOLUTION

    width = int((right - left) / RESOLUTION)
    height = int((top - bottom) / RESOLUTION)

    if width <= 0 or height <= 0:
        raise ValueError("Invalid raster dimensions.")

    data = np.arange(
        height * width,
        dtype="float32"
    ).reshape(height, width)

    transform = from_origin(
        left,
        top,
        RESOLUTION,
        RESOLUTION
    )

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with rasterio.open(
        OUTPUT_PATH,
        "w",
        driver="GTiff",
        height=height,
        width=width,
        count=1,
        dtype="float32",
        crs=CRS,
        transform=transform,
        nodata=-9999
    ) as dst:
        dst.write(data, 1)

    print("Synthetic Yangon raster created")
    print("Dimensions:", width, "x", height)
    print("CRS:", CRS)
    print("Resolution:", RESOLUTION, "m")
    print("Bounds:", (left, bottom, right, top))
    print("NoData:", -9999)
    print("Output:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
