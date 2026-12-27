
from pathlib import Path

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq


M3_PATH = Path(
    "data/processed/integrated_observed_features_2026_12_17.parquet"
)

M4_PATH = Path(
    "data/processed/baseline_predictions.parquet"
)

OUTPUT_PATH = Path(
    "data/processed/m5_integrated_features.parquet"
)


def merge_datasets(m3_path, m4_path):

    m3 = pd.read_parquet(m3_path)
    m4 = pd.read_parquet(m4_path)

    keys = ["grid_id", "date"]

    m3["date"] = pd.to_datetime(m3["date"])
    m4["date"] = pd.to_datetime(m4["date"])

    for name, df in [("M3", m3), ("M4", m4)]:

        if df[keys].isna().any().any():
            raise ValueError(f"{name}: Missing join keys")

        if df.duplicated(keys).any():
            raise ValueError(f"{name}: Duplicate keys")

    matched = m4[keys].merge(
        m3[keys],
        on=keys,
        how="left",
        indicator=True
    )

    if matched["_merge"].ne("both").any():
        raise ValueError("Unmatched M4 grid keys")

    merged = m3.merge(
        m4,
        on=keys,
        how="left",
        validate="one_to_one",
        suffixes=("", "_m4")
    )

    merged["prediction_available"] = (
        merged["predicted_lst_celsius"].notna()
    )

    if len(merged) != len(m3):
        raise ValueError("Grid count changed after integration")

    original_geometry = (
        m3.set_index(keys)["geometry"].sort_index()
    )

    merged_geometry = (
        merged.set_index(keys)["geometry"].sort_index()
    )

    if not original_geometry.equals(merged_geometry):
        raise ValueError("Geometry changed after integration")

    return merged


def save_geoparquet(df, source_path, output_path):

    source_metadata = (
        pq.read_metadata(source_path).metadata or {}
    )

    if b"geo" not in source_metadata:
        raise ValueError("Missing source GeoParquet metadata")

    table = pa.Table.from_pandas(
        df,
        preserve_index=False
    )

    metadata = dict(table.schema.metadata or {})
    metadata[b"geo"] = source_metadata[b"geo"]

    table = table.replace_schema_metadata(metadata)

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    pq.write_table(table, output_path)

    print("GeoParquet metadata restored")


if __name__ == "__main__":

    df = merge_datasets(M3_PATH, M4_PATH)

    save_geoparquet(df, M3_PATH, OUTPUT_PATH)

    print("Integration completed successfully")

    print("Total grid cells:", len(df))
    print("Total columns:", len(df.columns))

    print(
        "Predictions available:",
        df["prediction_available"].sum()
    )

    print(
        "Predictions unavailable:",
        (~df["prediction_available"]).sum()
    )

    print(
        "Prediction coverage:",
        round(df["prediction_available"].mean() * 100, 2),
        "%"
    )

    print("Output:", OUTPUT_PATH)

