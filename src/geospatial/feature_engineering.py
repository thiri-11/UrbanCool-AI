
from pathlib import Path

import geopandas as gpd
import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
GRID_PATH = ROOT / "data/processed/ycdc_grid_500m.gpkg"

FEATURE_COLUMNS = [
    "grid_id",
    "date",
    "geometry",
    "latitude",
    "longitude",
    "lst_celsius",
    "ndvi",
    "ndbi",
    "mndwi",
    "population",
    "air_temperature",
    "humidity",
    "park_distance_m",
    "vegetation_fraction",
    "building_density",
    "vulnerability_index",
    "valid_pixel_ratio",
    "data_kind",
]

NUMERIC_COLUMNS = [
    "lst_celsius",
    "ndvi",
    "ndbi",
    "mndwi",
    "population",
    "air_temperature",
    "humidity",
    "park_distance_m",
    "vegetation_fraction",
    "building_density",
    "vulnerability_index",
    "valid_pixel_ratio",
]


def build_features(
    date,
    data_kind="synthetic",
    feature_tables=None,
    output_path=None,
):
    """
    Build a feature dataset using the Yangon 500m grid.

    Each input table must contain grid_id and mapped source columns.
    Missing features remain null.
    Synthetic and observed datasets must not be mixed.
    """

    if data_kind not in ("synthetic", "observed"):
        raise ValueError(
            "data_kind must be 'synthetic' or 'observed'"
        )

    date = str(pd.to_datetime(date).date())
    feature_tables = feature_tables or {}

    gdf = gpd.read_file(GRID_PATH)

    if gdf.empty:
        raise ValueError("Yangon grid is empty.")

    if gdf.crs is None:
        raise ValueError("Yangon grid has no CRS.")

    if "grid_id" not in gdf.columns:
        raise ValueError("Base grid is missing grid_id.")

    if gdf["grid_id"].isna().any():
        raise ValueError("Base grid contains missing grid IDs.")

    if gdf["grid_id"].duplicated().any():
        raise ValueError("Duplicate grid IDs in base grid.")

    # Calculate geographic centroid coordinates.
    centroids = gdf.geometry.centroid

    geographic_centroids = gpd.GeoSeries(
        centroids,
        crs=gdf.crs,
    ).to_crs("EPSG:4326")

    features = gdf[["grid_id", "geometry"]].copy()

    features["latitude"] = geographic_centroids.y
    features["longitude"] = geographic_centroids.x

    # Initialize feature fields as missing.
    for column in NUMERIC_COLUMNS:
        features[column] = float("nan")

    features["date"] = date
    features["data_kind"] = data_kind

    # Merge external feature tables using grid_id.
    for input_path, column_mapping in feature_tables.items():

        input_path = Path(input_path)

        if not input_path.is_absolute():
            input_path = ROOT / input_path

        if not input_path.exists():
            raise FileNotFoundError(
                f"Feature input not found: {input_path}"
            )

        if not isinstance(column_mapping, dict) or not column_mapping:
            raise ValueError(
                f"Invalid column mapping for {input_path}"
            )

        table = pd.read_parquet(input_path)

        if "grid_id" not in table.columns:
            raise ValueError(
                f"Missing grid_id in {input_path}"
            )

        if table["grid_id"].isna().any():
            raise ValueError(
                f"Missing grid IDs in {input_path}"
            )

        if table["grid_id"].duplicated().any():
            raise ValueError(
                f"Duplicate grid IDs in {input_path}"
            )

        # Prevent mixing synthetic and observed records.
        if "data_kind" in table.columns:
            input_kinds = set(table["data_kind"].dropna().unique())

            if input_kinds and input_kinds != {data_kind}:
                raise ValueError(
                    f"Data kind mismatch in {input_path}: "
                    f"expected {data_kind}, got {input_kinds}"
                )

        source_columns = list(column_mapping.keys())

        for column in source_columns:
            if column not in table.columns:
                raise ValueError(
                    f"Missing column '{column}' in {input_path}"
                )

        selected = table[
            ["grid_id"] + source_columns
        ].copy()

        # Reject grid IDs that do not exist in the Yangon base grid.
        unknown_ids = (
            set(selected["grid_id"]) - set(features["grid_id"])
        )

        if unknown_ids:
            raise ValueError(
                f"Unknown grid IDs in {input_path}: "
                f"{len(unknown_ids)}"
            )

        selected = selected.rename(
            columns=column_mapping
        )

        target_columns = list(column_mapping.values())

        if len(target_columns) != len(set(target_columns)):
            raise ValueError(
                f"Multiple source columns map to the same feature "
                f"in {input_path}"
            )

        for column in target_columns:
            if column not in NUMERIC_COLUMNS:
                raise ValueError(
                    f"Unsupported feature column: {column}"
                )

            if features[column].notna().any():
                raise ValueError(
                    f"Feature already populated: {column}"
                )

            features = features.drop(columns=column)

        features = features.merge(
            selected,
            on="grid_id",
            how="left",
            validate="one_to_one",
        )

    # Convert date and numeric feature fields.
    features["date"] = pd.to_datetime(
        features["date"]
    ).dt.date

    for column in NUMERIC_COLUMNS:
        features[column] = pd.to_numeric(
            features[column],
            errors="raise",
        ).astype("float64")

    features = gpd.GeoDataFrame(
        features[FEATURE_COLUMNS],
        geometry="geometry",
        crs=gdf.crs,
    )

    if output_path is not None:
        output_path = Path(output_path)

        if not output_path.is_absolute():
            output_path = ROOT / output_path

        output_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        features.to_parquet(
            output_path,
            index=False,
        )

        print("Feature dataset saved:", output_path)

    print("\nFeature engineering completed")
    print("Records:", len(features))
    print("Fields:", len(features.columns))
    print("CRS:", features.crs)
    print("Data kind:", data_kind)
    print("Unique grid IDs:", features.grid_id.nunique())

    return features


if __name__ == "__main__":
    print("UrbanCool AI feature engineering module")
    print("Import build_features() to create a dataset.")
