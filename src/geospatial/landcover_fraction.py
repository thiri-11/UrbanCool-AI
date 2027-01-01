
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from rasterio.mask import mask


ROOT = Path(__file__).resolve().parents[2]

GRID_PATH = ROOT / "data/processed/ycdc_grid_500m.gpkg"
RASTER_DIR = ROOT / "data/raw/landsat/rasters"

OUTPUT_PATH = (
    ROOT
    / "data/processed/raster_aggregations/"
    / "landsat_landcover_fractions_2026_12_17.parquet"
)

# Provisional thresholds. These require validation.
NDVI_VEGETATION_THRESHOLD = 0.2
NDBI_BUILTUP_THRESHOLD = 0.0
NDVI_BUILTUP_MAX = 0.2
MNDWI_WATER_THRESHOLD = 0.0


def calculate_fraction(values, valid_mask, condition):
    valid = valid_mask & np.isfinite(values)

    if not valid.any():
        return np.nan, 0

    selected = condition(values) & valid

    return float(selected.sum() / valid.sum()), int(valid.sum())


def main():
    grid = gpd.read_file(GRID_PATH)

    if grid.empty or grid.crs is None:
        raise ValueError("Grid is empty or CRS is missing.")

    if grid["grid_id"].isna().any():
        raise ValueError("Grid contains missing grid IDs.")

    if grid["grid_id"].duplicated().any():
        raise ValueError("Duplicate grid IDs found.")

    raster_paths = {
        "ndvi": RASTER_DIR / "ndvi.tif",
        "ndbi": RASTER_DIR / "ndbi.tif",
        "mndwi": RASTER_DIR / "mndwi.tif",
        "valid_mask": RASTER_DIR / "valid_mask.tif",
    }

    for name, path in raster_paths.items():
        if not path.exists():
            raise FileNotFoundError(f"Missing {name}: {path}")

    records = []

    with (
        rasterio.open(raster_paths["ndvi"]) as ndvi_src,
        rasterio.open(raster_paths["ndbi"]) as ndbi_src,
        rasterio.open(raster_paths["mndwi"]) as mndwi_src,
        rasterio.open(raster_paths["valid_mask"]) as mask_src,
    ):
        if not (
            ndvi_src.crs == ndbi_src.crs
            == mndwi_src.crs == mask_src.crs == grid.crs
        ):
            raise ValueError("Grid and raster CRS do not match.")

        for _, cell in grid.iterrows():
            geom = [cell.geometry.__geo_interface__]

            try:
                ndvi, _ = mask(
                    ndvi_src, geom, crop=True, filled=True,
                    nodata=np.nan, all_touched=False
                )
                ndbi, _ = mask(
                    ndbi_src, geom, crop=True, filled=True,
                    nodata=np.nan, all_touched=False
                )
                mndwi, _ = mask(
                    mndwi_src, geom, crop=True, filled=True,
                    nodata=np.nan, all_touched=False
                )
                valid, _ = mask(
                    mask_src, geom, crop=True, filled=True,
                    nodata=255, all_touched=False
                )

                ndvi = ndvi[0]
                ndbi = ndbi[0]
                mndwi = mndwi[0]
                valid = valid[0] == 1

                common = (
                    valid
                    & np.isfinite(ndvi)
                    & np.isfinite(ndbi)
                    & np.isfinite(mndwi)
                )

                vegetation_fraction, count = calculate_fraction(
                    ndvi,
                    common,
                    lambda x: x > NDVI_VEGETATION_THRESHOLD,
                )

                built_up_fraction, _ = calculate_fraction(
                    ndbi,
                    common,
                    lambda x: (
                        (x > NDBI_BUILTUP_THRESHOLD)
                        & (ndvi <= NDVI_BUILTUP_MAX)
                    ),
                )

                water_fraction, _ = calculate_fraction(
                    mndwi,
                    common,
                    lambda x: x > MNDWI_WATER_THRESHOLD,
                )

                records.append({
                    "grid_id": cell["grid_id"],
                    "date": "2026-12-17",
                    "vegetation_fraction": vegetation_fraction,
                    "built_up_candidate_fraction": built_up_fraction,
                    "water_fraction": water_fraction,
                    "valid_pixel_count": count,
                })

            except ValueError:
                records.append({
                    "grid_id": cell["grid_id"],
                    "date": "2026-12-17",
                    "vegetation_fraction": np.nan,
                    "built_up_candidate_fraction": np.nan,
                    "water_fraction": np.nan,
                    "valid_pixel_count": 0,
                })

    result = pd.DataFrame(records)

    if len(result) != len(grid):
        raise ValueError("Output row count does not match grid.")

    if result["grid_id"].duplicated().any():
        raise ValueError("Duplicate grid IDs in output.")

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    result.to_parquet(OUTPUT_PATH, index=False)

    print("Land-cover fraction calculation completed.")
    print("Output:", OUTPUT_PATH)
    print("Rows:", len(result))
    print("\nMissing values:")
    print(result.isna().sum())
    print("\nSummary:")
    print(result.describe())


if __name__ == "__main__":
    main()
