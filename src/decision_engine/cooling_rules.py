
from pathlib import Path
import json

import pandas as pd

from src.data_integration.merge_datasets import save_geoparquet


INPUT_PATH = Path(
    "data/processed/m5_classified_risk.parquet"
)

OUTPUT_PATH = Path(
    "data/processed/m5_cooling_recommendations.parquet"
)

RULES_PATH = Path(
    "data/processed/m5_cooling_rules.json"
)

RULE_VERSION = "cooling_rules_v1"


def calculate_rule_thresholds(df):

    reference = df.loc[
        df["observed_risk_available"]
    ]

    if reference.empty:
        raise ValueError("No valid reference grids")

    thresholds = {
        "low_ndvi": float(
            reference["ndvi_norm"].quantile(0.25)
        ),
        "high_building_density": float(
            reference["building_density_norm"].quantile(0.75)
        ),
        "long_park_distance": float(
            reference["park_distance_norm"].quantile(0.75)
        ),
        "high_population": float(
            reference["population_norm"].quantile(0.75)
        ),
        "high_thermal_hazard": float(
            reference["lst_norm"].quantile(0.75)
        )
    }

    return thresholds


def recommend_interventions(row, thresholds):

    risk_level = row["observed_risk_level"]

    recommendations = []
    reasons = []

    if risk_level == "Insufficient Data":

        return (
            ["Data Collection"],
            ["Required heat risk indicators are missing"]
        )

    if risk_level == "Low":

        return (
            ["Monitoring"],
            ["Relatively low observed heat risk"]
        )

    if row["ndvi_norm"] <= thresholds["low_ndvi"]:

        recommendations.append("Urban Greening")

        reasons.append(
            "Relatively low vegetation index"
        )

    if (
        row["building_density_norm"]
        >= thresholds["high_building_density"]
    ):

        recommendations.append("Cool Roofs")

        reasons.append(
            "Relatively high building density"
        )

    if (
        row["park_distance_norm"]
        >= thresholds["long_park_distance"]
    ):

        recommendations.append("Park Development")

        reasons.append(
            "Relatively long distance to parks"
        )

    if (
        row["population_norm"]
        >= thresholds["high_population"]
        and row["lst_norm"]
        >= thresholds["high_thermal_hazard"]
    ):

        recommendations.append("Cooling Shelters")

        reasons.append(
            "High population exposure and thermal hazard"
        )

    if not recommendations:

        recommendations.append("Site Assessment")

        reasons.append(
            "Further assessment required to select intervention"
        )

    return recommendations, reasons


def generate_recommendations(df):

    df = df.copy()

    required = [
        "observed_risk_available",
        "observed_risk_level",
        "observed_risk_priority",
        "ndvi_norm",
        "building_density_norm",
        "park_distance_norm",
        "population_norm",
        "lst_norm"
    ]

    for column in required:

        if column not in df.columns:
            raise ValueError(f"Missing column: {column}")

    thresholds = calculate_rule_thresholds(df)

    results = df.apply(
        lambda row: recommend_interventions(
            row,
            thresholds
        ),
        axis=1
    )

    df["cooling_recommendations"] = results.map(
        lambda item: " | ".join(item[0])
    )

    df["recommendation_reasons"] = results.map(
        lambda item: " | ".join(item[1])
    )

    df["recommendation_count"] = results.map(
        lambda item: len(item[0])
    )

    df["intervention_priority"] = (
        df["observed_risk_priority"]
    )

    df["cooling_rule_version"] = RULE_VERSION

    metadata = {
        "rule_version": RULE_VERSION,
        "risk_source": "observed_risk_level",
        "threshold_method": "reference_quantiles",
        "thresholds": thresholds,
        "scientifically_validated": False
    }

    return df, metadata


if __name__ == "__main__":

    df = pd.read_parquet(INPUT_PATH)

    result, metadata = generate_recommendations(df)

    save_geoparquet(
        result,
        INPUT_PATH,
        OUTPUT_PATH
    )

    with open(RULES_PATH, "w") as file:
        json.dump(metadata, file, indent=4)

    print("\nCooling decision engine completed successfully")

    print("Rule version:", RULE_VERSION)
    print("Total grids:", len(result))
    print("Total columns:", len(result.columns))

    print("\nCooling rule thresholds:")

    for key, value in metadata["thresholds"].items():
        print(f"{key}: {value:.6f}")

    print("\nRecommendation distribution:")

    distribution = (
        result["cooling_recommendations"]
        .str.split(" | ", regex=False)
        .explode()
        .value_counts()
    )

    print(distribution)

    print("\nMultiple recommendations:")

    print(
        "Grids:",
        (result["recommendation_count"] > 1).sum()
    )

    print("\nMissing recommendations:")

    print(
        result["cooling_recommendations"].isna().sum()
    )

    print("\nOutput:", OUTPUT_PATH)
    print("Rules:", RULES_PATH)

