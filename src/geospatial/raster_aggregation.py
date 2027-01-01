
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.mask import mask
from shapely.geometry import box


ROOT = Path(__file__).resolve().parents[2]

GRID_PATH = ROOT / "data/processed/ycdc_grid_500m.gpkg"
OUTPUT_DIR = ROOT / "data/processed/raster_aggregations"

EXPECTED_CRS = "EPSG:32647"


def aggregate_raster(
    raster_path,
    output_name,
    band=1,
    statistic="mean",
):
    """
    Calculate raster zonal statistics for each Yangon grid cell.

    Supported statistics:
        mean: Average raster value (e.g. Landsat LST, NDVI).
        sum: Total raster value (e.g. WorldPop population).

    Both methods also calculate pixel_count.
    NoData and non-finite pixels are excluded.
    Pixel inclusion uses the default center-based rule
    (all_touched=False).
    Output geometry retains the original grid CRS.
    """

    if statistic not in ("mean", "sum"):
        raise ValueError(
            "statistic must be 'mean' or 'sum'."
        )

    raster_path = Path(raster_path)

    if not raster_path.is_absolute():
        raster_path = ROOT / raster_path

    if not raster_path.exists():
        raise FileNotFoundError(
            f"Raster not found: {raster_path}"
        )

    if not GRID_PATH.exists():
        raise FileNotFoundError(
            f"Grid dataset not found: {GRID_PATH}"
        )

    if not isinstance(band, int) or band < 1:
        raise ValueError("Band must be a positive integer.")

    if not output_name or Path(output_name).name != output_name:
        raise ValueError("output_name must be a simple file name.")

    grids = gpd.read_file(GRID_PATH)

    if grids.empty:
        raise ValueError("Grid dataset is empty.")

    if grids.crs is None:
        raise ValueError("Grid dataset has no CRS.")

    required_columns = {
        "grid_id",
        "township_id",
        "township_name",
        "geometry"
    }

    missing_columns = required_columns - set(grids.columns)

    if missing_columns:
        raise ValueError(
            f"Grid is missing columns: {sorted(missing_columns)}"
        )

    if grids["grid_id"].isna().any():
        raise ValueError("Grid contains missing grid IDs.")

    if grids["grid_id"].duplicated().any():
        raise ValueError("Grid contains duplicate grid IDs.")

    if grids.geometry.isna().any() or grids.geometry.is_empty.any():
        raise ValueError("Grid contains missing or empty geometries.")

    results = []

    value_column = f"{statistic}_raster_value"

    with rasterio.open(raster_path) as src:

        if src.crs is None:
            raise ValueError("Raster has no CRS.")

        if band > src.count:
            raise ValueError(
                f"Invalid raster band: {band}. "
                f"Raster contains {src.count} band(s)."
            )

        raster_crs = src.crs
        raster_extent = box(*src.bounds)

        working_grids = grids.to_crs(raster_crs)

        for _, grid in working_grids.iterrows():

            geometry = grid.geometry

            if not geometry.intersects(raster_extent):
                pixel_count = 0
                aggregate_value = None

            else:
                try:
                    clipped, _ = mask(
                        src,
                        [geometry],
                        crop=True,
                        indexes=band,
                        filled=False
                    )

                except ValueError as exc:
                    if "do not overlap" in str(exc).lower():
                        pixel_count = 0
                        aggregate_value = None
                    else:
                        raise

                else:
                    values = np.ma.asarray(clipped)
                    valid_values = values.compressed()

                    valid_values = valid_values[
                        np.isfinite(valid_values)
                    ]

                    pixel_count = int(len(valid_values))

                    if pixel_count == 0:
                        aggregate_value = None
                    elif statistic == "mean":
                        aggregate_value = float(valid_values.mean())
                    else:
                        aggregate_value = float(valid_values.sum())

            results.append({
                "grid_id": grid["grid_id"],
                "pixel_count": pixel_count,
                value_column: aggregate_value
            })

        raster_crs_text = str(raster_crs)

    stats = gpd.GeoDataFrame(results)

    output = grids[
        ["grid_id", "township_id", "township_name", "geometry"]
    ].merge(
        stats,
        on="grid_id",
        how="left",
        validate="one_to_one"
    )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    output_path = OUTPUT_DIR / f"{output_name}.parquet"

    output.to_parquet(output_path, index=False)

    cells_with_pixels = int(
        (output["pixel_count"] > 0).sum()
    )

    cells_without_pixels = int(
        (output["pixel_count"] == 0).sum()
    )

    print("\nRaster aggregation completed")
    print("Statistic:", statistic)
    print("Value column:", value_column)
    print("Grid cells:", len(output))
    print("Cells with valid pixels:", cells_with_pixels)
    print("Cells without valid pixels:", cells_without_pixels)
    print("Total valid pixels:", int(output["pixel_count"].sum()))
    print("Raster CRS:", raster_crs_text)
    print("Output grid CRS:", output.crs)
    print("Output:", output_path)

    return output


if __name__ == "__main__":
    print("UrbanCool AI raster aggregation module")
    print("Import aggregate_raster() to process a raster.")
