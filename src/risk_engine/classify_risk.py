
from pathlib import Path
import json

import numpy as np
import pandas as pd

from src.data_integration.merge_datasets import save_geoparquet


INPUT_PATH = Path(
    "data/processed/m5_risk_scores.parquet"
)

OUTPUT_PATH = Path(
    "data/processed/m5_classified_risk.parquet"
)

THRESHOLDS_PATH = Path(
    "data/processed/m5_risk_thresholds.json"
)

CLASSIFICATION_VERSION = "quantile_v1"

RISK_LEVELS = [
    "Low",
    "Moderate",
    "High",
    "Very High"
]


def calculate_thresholds(series):

    valid = series.dropna()

    if valid.empty:
        raise ValueError("No valid observed risk scores")

    if not valid.between(0, 1).all():
        raise ValueError("Invalid risk score range")

    thresholds = valid.quantile(
        [0.25, 0.50, 0.75]
    ).tolist()

    if not (
        0 < thresholds[0]
        < thresholds[1]
        < thresholds[2] < 1
    ):
        raise ValueError("Invalid quantile thresholds")

    return [float(value) for value in thresholds]


def classify_scores(series, thresholds):

    valid = series.dropna()

    if not valid.between(0, 1).all():
        raise ValueError("Invalid risk score range")

    bins = [
        0.0,
        thresholds[0],
        thresholds[1],
        thresholds[2],
        1.0
    ]

    classified = pd.cut(
        series,
        bins=bins,
        labels=RISK_LEVELS,
        include_lowest=True,
        right=True
    )

    return (
        classified.astype("string")
        .fillna("Insufficient Data")
    )


def classify_risk(df):

    df = df.copy()

    required = [
        "observed_risk_score",
        "predicted_risk_score"
    ]

    for column in required:

        if column not in df.columns:
            raise ValueError(
                f"Missing column: {column}"
            )

    thresholds = calculate_thresholds(
        df["observed_risk_score"]
    )

    df["observed_risk_level"] = classify_scores(
        df["observed_risk_score"],
        thresholds
    )

    df["predicted_risk_level"] = classify_scores(
        df["predicted_risk_score"],
        thresholds
    )

    priority_mapping = {
        "Low": 1,
        "Moderate": 2,
        "High": 3,
        "Very High": 4
    }

    df["observed_risk_priority"] = (
        df["observed_risk_level"]
        .map(priority_mapping)
        .astype("Int64")
    )

    df["predicted_risk_priority"] = (
        df["predicted_risk_level"]
        .map(priority_mapping)
        .astype("Int64")
    )

    df["classification_version"] = (
        CLASSIFICATION_VERSION
    )

    metadata = {
        "classification_version": CLASSIFICATION_VERSION,
        "method": "observed_quantiles",
        "reference_column": "observed_risk_score",
        "q25": thresholds[0],
        "q50": thresholds[1],
        "q75": thresholds[2],
        "reference_rows": int(
            df["observed_risk_score"].notna().sum()
        ),
        "risk_levels": RISK_LEVELS,
        "missing_data_label": "Insufficient Data",
        "interval_rule": "right_closed",
        "scientifically_validated": False
    }

    return df, metadata


if __name__ == "__main__":

    df = pd.read_parquet(INPUT_PATH)

    result, metadata = classify_risk(df)

    save_geoparquet(
        result,
        INPUT_PATH,
        OUTPUT_PATH
    )

    with open(THRESHOLDS_PATH, "w") as file:
        json.dump(metadata, file, indent=4)

    print("\nRisk classification completed successfully")

    print("Total grids:", len(result))
    print("Total columns:", len(result.columns))

    print("\nClassification thresholds:")

    for key in ["q25", "q50", "q75"]:
        print(f"{key}: {metadata[key]:.6f}")

    levels = RISK_LEVELS + ["Insufficient Data"]

    print("\nObserved Risk Distribution:")

    print(
        result["observed_risk_level"]
        .value_counts()
        .reindex(levels, fill_value=0)
    )

    print("\nPredicted Risk Distribution:")

    print(
        result["predicted_risk_level"]
        .value_counts()
        .reindex(levels, fill_value=0)
    )

    print("\nOutput:", OUTPUT_PATH)
    print("Thresholds:", THRESHOLDS_PATH)

