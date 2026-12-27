
from pathlib import Path

import pandas as pd
import pyarrow.parquet as pq


SOURCE_PATH = Path(
    "data/processed/integrated_observed_features_2026_12_17.parquet"
)

FINAL_PATH = Path(
    "data/processed/m5_ranked_interventions.parquet"
)

TOP100_PATH = Path(
    "data/processed/m5_top_priority_grids.csv"
)


def main():

    source = pd.read_parquet(SOURCE_PATH)
    final = pd.read_parquet(FINAL_PATH)
    top100 = pd.read_csv(TOP100_PATH)

    keys = ["grid_id", "date"]

    source["date"] = pd.to_datetime(
        source["date"]
    ).astype("datetime64[ns]")

    final["date"] = pd.to_datetime(
        final["date"]
    ).astype("datetime64[ns]")

    source_meta = (
        pq.read_metadata(SOURCE_PATH).metadata or {}
    )

    final_meta = (
        pq.read_metadata(FINAL_PATH).metadata or {}
    )

    source_indexed = (
        source.set_index(keys).sort_index()
    )

    final_indexed = (
        final.set_index(keys).sort_index()
    )

    ranked = final.loc[
        final["intervention_eligible"]
    ].sort_values("intervention_rank")

    unranked = final.loc[
        ~final["intervention_eligible"]
    ]

    valid_observed = (
        final["observed_risk_score"].dropna()
    )

    valid_predicted = (
        final["predicted_risk_score"].dropna()
    )

    expected_eligible = (
        final["observed_risk_score"].notna()
        & final["observed_risk_level"].isin(
            ["Moderate", "High", "Very High"]
        )
    )

    expected_top100 = ranked.head(100)

    checks = {
        "Grid count preserved":
            len(source) == len(final),

        "No missing grid keys":
            not final[keys].isna().any().any(),

        "No duplicate grid keys":
            not final.duplicated(keys).any(),

        "Grid keys unchanged":
            source_indexed.index.equals(
                final_indexed.index
            ),

        "Original geometry unchanged":
            source_indexed["geometry"].equals(
                final_indexed["geometry"]
            ),

        "No missing geometry":
            final["geometry"].notna().all(),

        "GeoParquet metadata preserved":
            b"geo" in source_meta
            and b"geo" in final_meta
            and source_meta[b"geo"] == final_meta[b"geo"],

        "Observed risk scores valid":
            not valid_observed.empty
            and valid_observed.between(0, 1).all(),

        "Predicted risk scores valid":
            not valid_predicted.empty
            and valid_predicted.between(0, 1).all(),

        "Observed availability consistent":
            (
                final["observed_risk_available"]
                == final["observed_risk_score"].notna()
            ).all(),

        "Predicted availability consistent":
            (
                final["predicted_risk_available"]
                == final["predicted_risk_score"].notna()
            ).all(),

        "Missing observed risk correctly classified":
            final.loc[
                final["observed_risk_score"].isna(),
                "observed_risk_level"
            ].eq("Insufficient Data").all(),

        "Missing predicted risk correctly classified":
            final.loc[
                final["predicted_risk_score"].isna(),
                "predicted_risk_level"
            ].eq("Insufficient Data").all(),

        "No missing recommendations":
            final["cooling_recommendations"].notna().all()
            and final["cooling_recommendations"]
            .str.strip().ne("").all(),

        "Ranking eligibility correct":
            (
                final["intervention_eligible"]
                == expected_eligible
            ).all(),

        "No duplicate ranks":
            not ranked["intervention_rank"].duplicated().any(),

        "Ranks are sequential":
            ranked["intervention_rank"].tolist()
            == list(range(1, len(ranked) + 1)),

        "Ranking order correct":
            ranked["observed_risk_score"]
            .is_monotonic_decreasing,

        "Unranked grids have null rank":
            unranked["intervention_rank"].isna().all(),

        "Top 100 CSV count correct":
            len(top100) == min(100, len(ranked)),

        "Top 100 CSV grid order correct":
            top100["grid_id"].tolist()
            == expected_top100["grid_id"].tolist(),

        "Top 100 CSV ranks correct":
            top100["intervention_rank"].tolist()
            == expected_top100["intervention_rank"].tolist()
    }

    print("\nM5 FINAL DATASET VALIDATION")
    print("=" * 55)

    passed = 0

    for name, status in checks.items():

        if status:
            print(f"[PASS] {name}")
            passed += 1
        else:
            print(f"[FAIL] {name}")

    print("=" * 55)

    print("Total checks:", len(checks))
    print("Passed:", passed)
    print("Failed:", len(checks) - passed)

    print("\nFinal Dataset Summary")
    print("Total grids:", len(final))
    print("Total columns:", len(final.columns))
    print("Observed risk grids:", len(valid_observed))
    print("Predicted risk grids:", len(valid_predicted))
    print("Ranked grids:", len(ranked))
    print("Unranked grids:", len(unranked))
    print("Top priority CSV rows:", len(top100))

    if passed != len(checks):
        raise SystemExit("\nValidation failed")

    print("\nAll M5 dataset validation checks passed")


if __name__ == "__main__":
    main()

