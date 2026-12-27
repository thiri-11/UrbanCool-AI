
from pathlib import Path
import json

import numpy as np
import pandas as pd

from src.data_integration.merge_datasets import save_geoparquet


INPUT_PATH = Path(
    "data/processed/m5_integrated_features.parquet"
)

OUTPUT_PATH = Path(
    "data/processed/m5_normalized_features.parquet"
)

PARAMETERS_PATH = Path(
    "data/processed/m5_normalization_parameters.json"
)


FEATURES = {
    "lst_celsius": "lst_norm",
    "predicted_lst_celsius": "predicted_lst_norm",
    "population": "population_norm",
    "ndvi": "ndvi_norm",
    "ndbi": "ndbi_norm",
    "mndwi": "mndwi_norm",
    "park_distance_m": "park_distance_norm",
    "building_density": "building_density_norm"
}


def min_max_normalize(series, minimum, maximum):

    values = pd.to_numeric(series, errors="raise")

    if maximum == minimum:
        return values.where(values.isna(), 0.0)

    return (values - minimum) / (maximum - minimum)


def normalize_features(df):

    df = df.copy()
    parameters = {}

    for source, target in FEATURES.items():

        if source not in df.columns:
            raise ValueError(f"Missing feature: {source}")

        values = pd.to_numeric(
            df[source],
            errors="raise"
        )

        if np.isinf(values.dropna()).any():
            raise ValueError(f"Infinite values: {source}")

        reference = values

        if source == "predicted_lst_celsius":
            reference = df["lst_celsius"]

        if reference.dropna().empty:
            df[target] = np.nan
            parameters[source] = None
            continue

        minimum = float(reference.min())
        maximum = float(reference.max())

        normalized = min_max_normalize(
            values,
            minimum,
            maximum
        )

        outside_range = int(
            ((normalized < 0) | (normalized > 1)).sum()
        )

        df[target] = normalized.clip(0, 1)

        parameters[source] = {
            "minimum": minimum,
            "maximum": maximum,
            "normalized_column": target,
            "reference_feature": (
                "lst_celsius"
                if source == "predicted_lst_celsius"
                else source
            ),
            "missing_values": int(values.isna().sum()),
            "clipped_values": outside_range
        }

    return df, parameters


if __name__ == "__main__":

    df = pd.read_parquet(INPUT_PATH)

    normalized_df, parameters = normalize_features(df)

    save_geoparquet(
        normalized_df,
        INPUT_PATH,
        OUTPUT_PATH
    )

    with open(PARAMETERS_PATH, "w") as file:
        json.dump(parameters, file, indent=4)

    print("\nNormalization completed successfully")
    print("Total records:", len(normalized_df))
    print("Total columns:", len(normalized_df.columns))

    print("\nNormalized Features:")

    for column in FEATURES.values():

        print(
            f"{column}: "
            f"min={normalized_df[column].min():.4f}, "
            f"max={normalized_df[column].max():.4f}, "
            f"missing={normalized_df[column].isna().sum()}"
        )

    print("\nOutput:", OUTPUT_PATH)
    print("Parameters:", PARAMETERS_PATH)

