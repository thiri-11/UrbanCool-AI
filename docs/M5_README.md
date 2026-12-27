# M5 - Heat Risk and Cooling Decision Engine

## Project
UrbanCool AI - Yangon Urban Heat Intelligence System

## Objective
Assess relative urban heat risk, recommend cooling
interventions, and prioritize grid cells for further
assessment using geospatial features and ML predictions.

## Technologies
- Python 3.11
- Pandas
- NumPy
- PyArrow
- Pytest
- GeoParquet

## Input Data
- M3: 4,977 geospatial grid cells
- M4: 842 baseline LST test predictions
- Observation date: 2026-12-17
- Spatial resolution: 500 meters
- CRS: EPSG:32647

## Methodology
1. Integrate M3 and M4 datasets.
2. Apply Min-Max normalization.
3. Calculate weighted relative heat risk scores.
4. Classify risk using observed quantile thresholds.
5. Generate rule-based cooling recommendations.
6. Rank intervention candidates by observed risk.
7. Validate and export results.

## Risk Model
R = 0.40H + 0.30E + 0.15B + 0.15C

H = Thermal Hazard
E = Population Exposure
B = Built Environment
C = Cooling Deficit

The weights are provisional and require scientific validation.

## Setup
pip install -r requirements-m5.txt

## Required Input Files
Place the following files in data/processed/:

- integrated_observed_features_2026_12_17.parquet
- baseline_predictions.parquet

## Execution
python -m src.data_integration.merge_datasets
python -m src.risk_engine.normalize
python -m src.risk_engine.calculate_risk
python -m src.risk_engine.classify_risk
python -m src.decision_engine.cooling_rules
python -m src.decision_engine.rank_interventions
python scripts/validate_m5.py
python -m pytest tests/test_m5.py -v
python -m scripts.export_m5

## Output Files
- outputs/m5/heat_risk.parquet
- outputs/m5/recommendations.parquet
- outputs/m5/m5_summary.json

## Current Status
Working prototype with successful dataset validation,
unit testing, and output export.

## Limitations
- Incomplete ML prediction coverage.
- Missing social vulnerability indicators.
- Provisional risk weights and cooling rules.
- Relative rather than clinical heat risk classification.
- Intervention cost and feasibility are not evaluated.
- HPC performance evaluation is pending.
