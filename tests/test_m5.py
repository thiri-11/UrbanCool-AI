
import numpy as np
import pandas as pd
import pytest

from src.risk_engine.normalize import min_max_normalize

from src.risk_engine.calculate_risk import (
    calculate_risk,
    WEIGHTS
)

from src.risk_engine.classify_risk import (
    calculate_thresholds,
    classify_scores
)

from src.decision_engine.cooling_rules import (
    recommend_interventions
)

from src.decision_engine.rank_interventions import (
    rank_interventions
)


# Normalization Tests

def test_normalization_range():

    values = pd.Series([10.0, 20.0, 30.0])

    result = min_max_normalize(
        values, 10.0, 30.0
    )

    assert result.tolist() == [0.0, 0.5, 1.0]


def test_normalization_missing_values():

    values = pd.Series([10.0, np.nan, 30.0])

    result = min_max_normalize(
        values, 10.0, 30.0
    )

    assert pd.isna(result.iloc[1])


def test_normalization_constant_values():

    values = pd.Series([5.0, 5.0, np.nan])

    result = min_max_normalize(
        values, 5.0, 5.0
    )

    assert result.iloc[0] == 0.0
    assert result.iloc[1] == 0.0
    assert pd.isna(result.iloc[2])


# Risk Calculation Tests

@pytest.fixture
def risk_data():

    return pd.DataFrame({
        "lst_norm": [0.8],
        "predicted_lst_norm": [0.7],
        "population_norm": [0.6],
        "ndvi_norm": [0.2],
        "ndbi_norm": [0.8],
        "building_density_norm": [0.6],
        "park_distance_norm": [0.4]
    })


def test_risk_weights():

    assert sum(WEIGHTS.values()) == pytest.approx(1.0)


def test_observed_risk_calculation(risk_data):

    result = calculate_risk(risk_data)

    assert result["observed_risk_score"].iloc[0] == (
        pytest.approx(0.695)
    )


def test_predicted_risk_calculation(risk_data):

    result = calculate_risk(risk_data)

    assert result["predicted_risk_score"].iloc[0] == (
        pytest.approx(0.655)
    )


def test_missing_risk_indicator(risk_data):

    risk_data.loc[0, "population_norm"] = np.nan

    result = calculate_risk(risk_data)

    assert pd.isna(
        result["observed_risk_score"].iloc[0]
    )

    assert pd.isna(
        result["predicted_risk_score"].iloc[0]
    )


def test_invalid_normalized_value(risk_data):

    risk_data.loc[0, "lst_norm"] = 1.5

    with pytest.raises(ValueError):
        calculate_risk(risk_data)


# Classification Tests

def test_quantile_thresholds():

    values = pd.Series([
        0.0, 0.25, 0.5, 0.75, 1.0
    ])

    result = calculate_thresholds(values)

    assert result == pytest.approx([
        0.25, 0.5, 0.75
    ])


def test_risk_classification():

    values = pd.Series([
        0.1, 0.4, 0.6, 0.9
    ])

    result = classify_scores(
        values,
        [0.25, 0.5, 0.75]
    )

    assert result.tolist() == [
        "Low",
        "Moderate",
        "High",
        "Very High"
    ]


def test_classification_boundaries():

    values = pd.Series([
        0.0, 0.25, 0.5, 0.75, 1.0
    ])

    result = classify_scores(
        values,
        [0.25, 0.5, 0.75]
    )

    assert result.tolist() == [
        "Low",
        "Low",
        "Moderate",
        "High",
        "Very High"
    ]


def test_missing_risk_classification():

    values = pd.Series([np.nan])

    result = classify_scores(
        values,
        [0.25, 0.5, 0.75]
    )

    assert result.iloc[0] == "Insufficient Data"


# Cooling Decision Tests

@pytest.fixture
def cooling_thresholds():

    return {
        "low_ndvi": 0.3,
        "high_building_density": 0.7,
        "long_park_distance": 0.7,
        "high_population": 0.7,
        "high_thermal_hazard": 0.7
    }


def test_low_risk_monitoring(cooling_thresholds):

    row = pd.Series({
        "observed_risk_level": "Low"
    })

    recommendations, reasons = (
        recommend_interventions(
            row, cooling_thresholds
        )
    )

    assert recommendations == ["Monitoring"]


def test_missing_data_recommendation(
    cooling_thresholds
):

    row = pd.Series({
        "observed_risk_level": "Insufficient Data"
    })

    recommendations, reasons = (
        recommend_interventions(
            row, cooling_thresholds
        )
    )

    assert recommendations == ["Data Collection"]


def test_multiple_cooling_recommendations(
    cooling_thresholds
):

    row = pd.Series({
        "observed_risk_level": "Very High",
        "ndvi_norm": 0.1,
        "building_density_norm": 0.9,
        "park_distance_norm": 0.8,
        "population_norm": 0.9,
        "lst_norm": 0.9
    })

    recommendations, reasons = (
        recommend_interventions(
            row, cooling_thresholds
        )
    )

    assert set(recommendations) == {
        "Urban Greening",
        "Cool Roofs",
        "Park Development",
        "Cooling Shelters"
    }

    assert len(recommendations) == len(reasons)


def test_site_assessment(cooling_thresholds):

    row = pd.Series({
        "observed_risk_level": "Moderate",
        "ndvi_norm": 0.5,
        "building_density_norm": 0.4,
        "park_distance_norm": 0.4,
        "population_norm": 0.4,
        "lst_norm": 0.4
    })

    recommendations, reasons = (
        recommend_interventions(
            row, cooling_thresholds
        )
    )

    assert recommendations == ["Site Assessment"]


# Intervention Ranking Tests

@pytest.fixture
def ranking_data():

    return pd.DataFrame({
        "grid_id": ["A", "B", "C", "D", "E"],
        "date": ["2026-12-17"] * 5,
        "observed_risk_score": [
            0.4, 0.8, 0.6, 0.1, np.nan
        ],
        "observed_risk_level": [
            "Moderate",
            "Very High",
            "High",
            "Low",
            "Insufficient Data"
        ],
        "observed_risk_priority": pd.Series(
            [2, 4, 3, 1, pd.NA],
            dtype="Int64"
        ),
        "observed_risk_available": [
            True, True, True, True, False
        ],
        "cooling_recommendations": [
            "Urban Greening",
            "Cool Roofs",
            "Cooling Shelters",
            "Monitoring",
            "Data Collection"
        ]
    })


def test_intervention_ranking(ranking_data):

    result = rank_interventions(ranking_data)

    ranked = result.loc[
        result["intervention_eligible"]
    ].sort_values("intervention_rank")

    assert ranked["grid_id"].tolist() == [
        "B", "C", "A"
    ]

    assert ranked["intervention_rank"].tolist() == [
        1, 2, 3
    ]


def test_unranked_grids(ranking_data):

    result = rank_interventions(ranking_data)

    unranked = result.loc[
        ~result["intervention_eligible"]
    ]

    assert len(unranked) == 2

    assert unranked[
        "intervention_rank"
    ].isna().all()


def test_duplicate_grid_rejection(ranking_data):

    duplicate = pd.concat(
        [ranking_data, ranking_data.iloc[[0]]],
        ignore_index=True
    )

    with pytest.raises(ValueError):
        rank_interventions(duplicate)

