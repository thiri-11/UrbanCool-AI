
from pathlib import Path
import json

import pandas as pd
import pyarrow.parquet as pq

from src.data_integration.merge_datasets import save_geoparquet


INPUT_PATH = Path(
    "data/processed/m5_ranked_interventions.parquet"
)

OUTPUT_DIR = Path("outputs/m5")

HEAT_RISK_PATH = OUTPUT_DIR / "heat_risk.parquet"

RECOMMENDATIONS_PATH = (
    OUTPUT_DIR / "recommendations.parquet"
)

SUMMARY_PATH = OUTPUT_DIR / "m5_summary.json"

EXPORT_VERSION = "m5_prototype_v1"


HEAT_RISK_COLUMNS = [
    "grid_id",
    "date",
    "geometry",
    "latitude",
    "longitude",
    "data_kind",
    "lst_celsius",
    "predicted_lst_celsius",
    "population",
    "ndvi",
    "ndbi",
    "building_density",
    "park_distance_m",
    "thermal_hazard_observed",
    "thermal_hazard_predicted",
    "population_exposure",
    "built_environment",
    "cooling_deficit",
    "observed_risk_score",
    "predicted_risk_score",
    "observed_risk_level",
    "predicted_risk_level",
    "observed_risk_priority",
    "predicted_risk_priority",
    "observed_risk_available",
    "predicted_risk_available",
    "prediction_available",
    "model_version",
    "risk_model_version",
    "classification_version"
]


RECOMMENDATION_COLUMNS = [
    "grid_id",
    "date",
    "geometry",
    "latitude",
    "longitude",
    "observed_risk_score",
    "observed_risk_level",
    "observed_risk_available",
    "cooling_recommendations",
    "recommendation_reasons",
    "recommendation_count",
    "intervention_priority",
    "intervention_eligible",
    "intervention_priority_score",
    "intervention_rank",
    "intervention_priority_label",
    "cooling_rule_version",
    "ranking_version"
]


def validate_export(source, output_path, columns):

    exported = pd.read_parquet(output_path)

    keys = ["grid_id", "date"]

    if len(exported) != len(source):
        raise ValueError("Export grid count mismatch")

    if exported.columns.tolist() != columns:
        raise ValueError("Export schema mismatch")

    if exported[keys].isna().any().any():
        raise ValueError("Missing export grid keys")

    if exported.duplicated(keys).any():
        raise ValueError("Duplicate export grid keys")

    pd.testing.assert_frame_equal(
        source[columns].reset_index(drop=True),
        exported.reset_index(drop=True),
        check_dtype=False
    )

    source_meta = (
        pq.read_metadata(INPUT_PATH).metadata or {}
    )

    output_meta = (
        pq.read_metadata(output_path).metadata or {}
    )

    if (
        b"geo" not in source_meta
        or b"geo" not in output_meta
        or source_meta[b"geo"] != output_meta[b"geo"]
    ):
        raise ValueError("GeoParquet metadata mismatch")

    print(f"[PASS] {output_path.name}")


def main():

    df = pd.read_parquet(INPUT_PATH)

    OUTPUT_DIR.mkdir(
        parents=True,
        exist_ok=True
    )

    required = set(
        HEAT_RISK_COLUMNS + RECOMMENDATION_COLUMNS
    )

    missing = required - set(df.columns)

    if missing:
        raise ValueError(
            f"Missing export columns: {missing}"
        )

    heat_risk = df[HEAT_RISK_COLUMNS].copy()

    recommendations = (
        df[RECOMMENDATION_COLUMNS].copy()
    )

    save_geoparquet(
        heat_risk,
        INPUT_PATH,
        HEAT_RISK_PATH
    )

    save_geoparquet(
        recommendations,
        INPUT_PATH,
        RECOMMENDATIONS_PATH
    )

    print("\nValidating exported datasets:")

    validate_export(
        df,
        HEAT_RISK_PATH,
        HEAT_RISK_COLUMNS
    )

    validate_export(
        df,
        RECOMMENDATIONS_PATH,
        RECOMMENDATION_COLUMNS
    )

    recommendation_distribution = (
        df["cooling_recommendations"]
        .str.split(" | ", regex=False)
        .explode()
        .value_counts()
    )

    summary = {
        "export_version": EXPORT_VERSION,
        "status": "prototype",
        "scientifically_validated": False,
        "total_grids": int(len(df)),
        "heat_risk_columns": len(HEAT_RISK_COLUMNS),
        "recommendation_columns": len(
            RECOMMENDATION_COLUMNS
        ),
        "observation_dates": sorted(
            df["date"].astype(str).unique().tolist()
        ),
        "prediction_available_grids": int(
            df["prediction_available"].sum()
        ),
        "observed_risk_grids": int(
            df["observed_risk_available"].sum()
        ),
        "predicted_risk_grids": int(
            df["predicted_risk_available"].sum()
        ),
        "ranked_grids": int(
            df["intervention_eligible"].sum()
        ),
        "observed_risk_distribution": {
            str(key): int(value)
            for key, value in
            df["observed_risk_level"]
            .value_counts().items()
        },
        "recommendation_distribution": {
            str(key): int(value)
            for key, value in
            recommendation_distribution.items()
        },
        "limitations": [
            "Provisional risk weights",
            "Relative quantile-based risk classification",
            "Incomplete ML prediction coverage",
            "Missing social vulnerability indicators",
            "Cooling intervention feasibility not evaluated"
        ]
    }

    with open(SUMMARY_PATH, "w") as file:
        json.dump(summary, file, indent=4)

    print("\nM5 final output export completed successfully")

    print("Total grids:", len(df))

    print("\nHeat Risk Dataset:")
    print("Rows:", len(heat_risk))
    print("Columns:", len(heat_risk.columns))

    print("\nRecommendations Dataset:")
    print("Rows:", len(recommendations))
    print("Columns:", len(recommendations.columns))

    print("\nOutput files:")

    for path in [
        HEAT_RISK_PATH,
        RECOMMENDATIONS_PATH,
        SUMMARY_PATH
    ]:
        print(path)


if __name__ == "__main__":
    main()

