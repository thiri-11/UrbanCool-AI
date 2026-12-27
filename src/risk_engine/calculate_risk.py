
from pathlib import Path

import numpy as np
import pandas as pd

from src.data_integration.merge_datasets import save_geoparquet


INPUT_PATH = Path(
    "data/processed/m5_normalized_features.parquet"
)

OUTPUT_PATH = Path(
    "data/processed/m5_risk_scores.parquet"
)


WEIGHTS = {
    "thermal_hazard": 0.40,
    "population_exposure": 0.30,
    "built_environment": 0.15,
    "cooling_deficit": 0.15
}

MODEL_VERSION = "prototype_v1"


def calculate_risk(df):

    df = df.copy()

    if not np.isclose(sum(WEIGHTS.values()), 1.0):
        raise ValueError("Risk weights must sum to 1")

    required = [
        "lst_norm",
        "predicted_lst_norm",
        "population_norm",
        "ndvi_norm",
        "ndbi_norm",
        "building_density_norm",
        "park_distance_norm"
    ]

    for column in required:

        if column not in df.columns:
            raise ValueError(f"Missing column: {column}")

        values = df[column].dropna()

        if not values.between(0, 1).all():
            raise ValueError(
                f"Invalid normalized values: {column}"
            )

    # Thermal hazard
    df["thermal_hazard_observed"] = df["lst_norm"]

    df["thermal_hazard_predicted"] = (
        df["predicted_lst_norm"]
    )

    # Population exposure
    df["population_exposure"] = df["population_norm"]

    # Built environment
    df["built_environment"] = (
        df["ndbi_norm"]
        + df["building_density_norm"]
    ) / 2

    # Cooling deficit
    df["cooling_deficit"] = (
        (1 - df["ndvi_norm"])
        + df["park_distance_norm"]
    ) / 2

    # Observed-based heat risk
    df["observed_risk_score"] = (
        WEIGHTS["thermal_hazard"]
        * df["thermal_hazard_observed"]

        + WEIGHTS["population_exposure"]
        * df["population_exposure"]

        + WEIGHTS["built_environment"]
        * df["built_environment"]

        + WEIGHTS["cooling_deficit"]
        * df["cooling_deficit"]
    )

    # Prediction-based heat risk
    df["predicted_risk_score"] = (
        WEIGHTS["thermal_hazard"]
        * df["thermal_hazard_predicted"]

        + WEIGHTS["population_exposure"]
        * df["population_exposure"]

        + WEIGHTS["built_environment"]
        * df["built_environment"]

        + WEIGHTS["cooling_deficit"]
        * df["cooling_deficit"]
    )

    # Risk availability
    df["observed_risk_available"] = (
        df["observed_risk_score"].notna()
    )

    df["predicted_risk_available"] = (
        df["predicted_risk_score"].notna()
    )

    # Risk model version
    df["risk_model_version"] = MODEL_VERSION

    # Validate risk score range
    for column in [
        "observed_risk_score",
        "predicted_risk_score"
    ]:

        values = df[column].dropna()

        if not values.between(0, 1).all():
            raise ValueError(
                f"Risk score outside valid range: {column}"
            )

    return df


if __name__ == "__main__":

    df = pd.read_parquet(INPUT_PATH)

    result = calculate_risk(df)

    save_geoparquet(
        result,
        INPUT_PATH,
        OUTPUT_PATH
    )

    print("\nHeat risk calculation completed successfully")

    print("Risk model:", MODEL_VERSION)
    print("Total grids:", len(result))
    print("Total columns:", len(result.columns))

    print("\nObserved-based Risk:")

    print(
        "Available:",
        result["observed_risk_available"].sum()
    )

    print(
        "Unavailable:",
        (~result["observed_risk_available"]).sum()
    )

    print(
        "Coverage:",
        round(
            result["observed_risk_available"].mean() * 100,
            2
        ),
        "%"
    )

    print(
        result["observed_risk_score"].describe()
    )

    print("\nPrediction-based Risk:")

    print(
        "Available:",
        result["predicted_risk_available"].sum()
    )

    print(
        "Unavailable:",
        (~result["predicted_risk_available"]).sum()
    )

    print(
        "Coverage:",
        round(
            result["predicted_risk_available"].mean() * 100,
            2
        ),
        "%"
    )

    print(
        result["predicted_risk_score"].describe()
    )

    print("\nOutput:", OUTPUT_PATH)

