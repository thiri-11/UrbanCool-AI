
from pathlib import Path

import pandas as pd

from src.data_integration.merge_datasets import save_geoparquet


INPUT_PATH = Path(
    "data/processed/m5_cooling_recommendations.parquet"
)

OUTPUT_PATH = Path(
    "data/processed/m5_ranked_interventions.parquet"
)

TOP_PRIORITY_PATH = Path(
    "data/processed/m5_top_priority_grids.csv"
)

RANKING_VERSION = "risk_ranking_v1"


def rank_interventions(df):

    df = df.copy()

    required = [
        "grid_id",
        "date",
        "observed_risk_score",
        "observed_risk_level",
        "observed_risk_priority",
        "observed_risk_available",
        "cooling_recommendations"
    ]

    for column in required:

        if column not in df.columns:
            raise ValueError(f"Missing column: {column}")

    if df.duplicated(["grid_id", "date"]).any():
        raise ValueError("Duplicate grid keys")

    eligible_levels = [
        "Moderate",
        "High",
        "Very High"
    ]

    df["intervention_eligible"] = (
        df["observed_risk_available"]
        & df["observed_risk_level"].isin(eligible_levels)
    )

    df["intervention_priority_score"] = (
        df["observed_risk_score"]
        .where(df["intervention_eligible"])
    )

    eligible = df.loc[
        df["intervention_eligible"]
    ].copy()

    eligible = eligible.sort_values(
        by=[
            "intervention_priority_score",
            "grid_id",
            "date"
        ],
        ascending=[False, True, True]
    )

    df["intervention_rank"] = pd.Series(
        pd.NA,
        index=df.index,
        dtype="Int64"
    )

    df.loc[
        eligible.index,
        "intervention_rank"
    ] = list(range(1, len(eligible) + 1))

    priority_labels = {
        "Very High": "Highest Priority",
        "High": "High Priority",
        "Moderate": "Medium Priority",
        "Low": "Monitoring",
        "Insufficient Data": "Data Collection"
    }

    df["intervention_priority_label"] = (
        df["observed_risk_level"]
        .map(priority_labels)
    )

    df["ranking_version"] = RANKING_VERSION

    ranked = df.loc[
        df["intervention_eligible"]
    ].sort_values("intervention_rank")

    if ranked["intervention_rank"].duplicated().any():
        raise ValueError("Duplicate intervention ranks")

    if not ranked[
        "intervention_priority_score"
    ].is_monotonic_decreasing:
        raise ValueError("Invalid ranking order")

    return df


if __name__ == "__main__":

    df = pd.read_parquet(INPUT_PATH)

    result = rank_interventions(df)

    save_geoparquet(
        result,
        INPUT_PATH,
        OUTPUT_PATH
    )

    ranked = result.loc[
        result["intervention_eligible"]
    ].sort_values("intervention_rank")

    export_columns = [
        "intervention_rank",
        "grid_id",
        "date",
        "latitude",
        "longitude",
        "observed_risk_score",
        "observed_risk_level",
        "intervention_priority_label",
        "cooling_recommendations",
        "recommendation_reasons"
    ]

    top_priority = ranked.head(100)

    top_priority[export_columns].to_csv(
        TOP_PRIORITY_PATH,
        index=False
    )

    print("\nIntervention ranking completed successfully")

    print("Ranking version:", RANKING_VERSION)
    print("Total grids:", len(result))
    print("Total columns:", len(result.columns))

    print(
        "Ranked grids:",
        result["intervention_eligible"].sum()
    )

    print(
        "Unranked grids:",
        (~result["intervention_eligible"]).sum()
    )

    print("\nPriority distribution:")

    print(
        result["intervention_priority_label"]
        .value_counts()
    )

    print("\nTop 10 priority grids:")

    print(
        ranked[
            [
                "intervention_rank",
                "grid_id",
                "observed_risk_score",
                "observed_risk_level",
                "cooling_recommendations"
            ]
        ].head(10).to_string(index=False)
    )

    print("\nOutput:", OUTPUT_PATH)
    print("Top 100 CSV:", TOP_PRIORITY_PATH)

