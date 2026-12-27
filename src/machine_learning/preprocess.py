
from pathlib import Path
import json

import pandas as pd


# Project directories
ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    ROOT / "sample_data"
    / "integrated_observed_features_2026_12_17.parquet"
)

OUTPUT_DIR = ROOT / "outputs"

TARGET = "lst_celsius"

# Candidate ML input features based on M3 schema
CANDIDATE_FEATURES = [
    "latitude",
    "longitude",
    "ndvi",
    "ndbi",
    "mndwi",
    "population",
    "park_distance_m",
    "building_density",
]


def load_data():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Dataset not found: {INPUT_FILE}"
        )

    return pd.read_parquet(INPUT_FILE)


def validate_data(df):

    required_columns = [
        "grid_id",
        "date",
        TARGET,
        "data_kind",
    ]

    missing = [
        col for col in required_columns
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required columns: {missing}"
        )

    if df["grid_id"].isna().any():
        raise ValueError("grid_id contains null values")

    return df


def preprocess_data(df):

    original_rows = len(df)

    # Check duplicate grid-date records
    duplicate_count = int(
        df.duplicated(["grid_id", "date"]).sum()
    )

    if duplicate_count > 0:
        raise ValueError(
            f"Found {duplicate_count} duplicate grid-date records"
        )

    # Remove rows without target values
    df = df.dropna(subset=[TARGET]).copy()

    target_valid_rows = len(df)

    # Identify candidate features available in dataset
    available_features = [
        col for col in CANDIDATE_FEATURES
        if col in df.columns
    ]

    # Remove features with 100% missing values
    all_missing_features = [
        col for col in available_features
        if df[col].isna().all()
    ]

    selected_features = [
        col for col in available_features
        if col not in all_missing_features
    ]

    # Keep identifiers, target and selected features
    output_columns = [
        "grid_id",
        "date",
        "data_kind",
        TARGET,
    ] + selected_features

    cleaned_df = df[output_columns].copy()

    # Missing values are intentionally preserved.
    # Median imputation will be fitted on training data
    # inside the ML pipeline to avoid data leakage.

    return (
        cleaned_df,
        selected_features,
        all_missing_features,
        original_rows,
        target_valid_rows,
        duplicate_count,
    )


def main():

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    print("Loading observed dataset...")

    df = load_data()
    df = validate_data(df)

    (
        cleaned_df,
        selected_features,
        all_missing_features,
        original_rows,
        target_valid_rows,
        duplicate_count,
    ) = preprocess_data(df)

    # Generate quality report
    report = {
        "dataset": INPUT_FILE.name,
        "data_kind": "observed",
        "original_rows": original_rows,
        "rows_with_valid_target": target_valid_rows,
        "rows_removed_missing_target": (
            original_rows - target_valid_rows
        ),
        "duplicate_grid_date": duplicate_count,
        "target": TARGET,
        "selected_features": selected_features,
        "excluded_all_missing_features": (
            all_missing_features
        ),
        "remaining_missing_values": {
            col: int(count)
            for col, count in
            cleaned_df.isna().sum().items()
        },
        "training_imputation": (
            "Median imputation to be fitted on training data only"
        ),
    }

    # Save processed dataset
    cleaned_df.to_parquet(
        OUTPUT_DIR / "cleaned_features.parquet",
        index=False
    )

    # Save quality report
    with open(
        OUTPUT_DIR / "data_quality_report.json",
        "w"
    ) as file:
        json.dump(report, file, indent=4)

    print("\nPREPROCESSING COMPLETED")
    print("-----------------------")
    print("Original rows:", original_rows)
    print("Valid target rows:", target_valid_rows)
    print(
        "Rows removed:",
        original_rows - target_valid_rows
    )
    print("Selected features:", selected_features)
    print("Excluded all-missing:", all_missing_features)
    print("\nRemaining missing values:")
    print(cleaned_df.isna().sum())
    print("\nOutput files saved in:", OUTPUT_DIR)


if __name__ == "__main__":
    main()
