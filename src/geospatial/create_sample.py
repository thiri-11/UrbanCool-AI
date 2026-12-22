from pathlib import Path

import geopandas as gpd
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]

GRID_PATH = ROOT / "data/processed/ycdc_grid_500m.gpkg"
OUTPUT_PATH = ROOT / "sample_data/features.parquet"

DATE = "2025-04-15"

SAMPLE_VALUES = [
    {
        "lst_celsius": 39.5,
        "ndvi": 0.21,
        "population": 12500,
    },
    {
        "lst_celsius": 35.2,
        "ndvi": 0.65,
        "population": 4500,
    },
    {
        "lst_celsius": 41.3,
        "ndvi": 0.15,
        "population": 21000,
    },
]


def main():
    if not GRID_PATH.exists():
        raise FileNotFoundError(
            f"Grid dataset not found: {GRID_PATH}"
        )

    grid = gpd.read_file(GRID_PATH)

    if grid.empty or len(grid) < len(SAMPLE_VALUES):
        raise ValueError(
            "Grid must contain at least three cells."
        )

    if grid.crs is None:
        raise ValueError("Grid dataset has no CRS.")

    if "grid_id" not in grid.columns:
        raise ValueError("Grid is missing grid_id.")

    if grid["grid_id"].isna().any():
        raise ValueError("Grid contains missing IDs.")

    if grid["grid_id"].duplicated().any():
        raise ValueError("Grid contains duplicate IDs.")

    # Use actual Yangon grid cells.
    selected = grid.head(len(SAMPLE_VALUES)).copy()

    # Calculate centroid coordinates.
    centroids = selected.geometry.centroid.to_crs(
        "EPSG:4326"
    )

    records = []

    for index, (_, cell) in enumerate(selected.iterrows()):
        values = SAMPLE_VALUES[index]

        records.append({
            "grid_id": cell["grid_id"],
            "date": DATE,
            "geometry": cell.geometry,
            "latitude": float(centroids.iloc[index].y),
            "longitude": float(centroids.iloc[index].x),
            "lst_celsius": values["lst_celsius"],
            "ndvi": values["ndvi"],
            "ndbi": None,
            "mndwi": None,
            "population": values["population"],
            "air_temperature": None,
            "humidity": None,
            "park_distance_m": None,
            "vegetation_fraction": None,
            "building_density": None,
            "vulnerability_index": None,
            "valid_pixel_ratio": 1.0,
            "data_kind": "synthetic",
        })

    gdf = gpd.GeoDataFrame(
        records,
        geometry="geometry",
        crs=selected.crs,
    )

    columns = [
        "grid_id", "date", "geometry", "latitude",
        "longitude", "lst_celsius", "ndvi", "ndbi",
        "mndwi", "population", "air_temperature",
        "humidity", "park_distance_m",
        "vegetation_fraction", "building_density",
        "vulnerability_index", "valid_pixel_ratio",
        "data_kind",
    ]

    gdf = gdf[columns]

    gdf["date"] = pd.to_datetime(
        gdf["date"]
    ).dt.date

    numeric_columns = [
        column for column in columns
        if column not in {
            "grid_id", "date", "geometry", "data_kind"
        }
    ]

    for column in numeric_columns:
        gdf[column] = gdf[column].astype("float64")

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    gdf.to_parquet(
        OUTPUT_PATH,
        index=False,
    )

    print("Synthetic sample created")
    print("Records:", len(gdf))
    print("Fields:", len(gdf.columns))
    print("CRS:", gdf.crs)
    print("Data kind:", gdf["data_kind"].unique().tolist())
    print("Grid IDs:", gdf["grid_id"].tolist())
    print("Output:", OUTPUT_PATH)


if __name__ == "__main__":
    main()