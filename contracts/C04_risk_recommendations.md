# C04 - Risk and Recommendations Data Contract

## Version
m5_prototype_v1

## Status
Proposed contract pending team approval.

## Producer
M5 - Heat Risk and Cooling Decision Engine

## Consumers
- M1 - Data Infrastructure
- M6 - Dashboard

## Common Properties
- Format: GeoParquet
- CRS: EPSG:32647
- Geometry: WKB
- Composite key: grid_id, date
- Current records: 4,977 per dataset
- Duplicate keys: Not allowed

## Dataset 1: heat_risk.parquet

Current schema: 30 columns.

Key fields:
- grid_id: Grid identifier
- date: Observation date
- geometry: Grid geometry
- latitude: Latitude
- longitude: Longitude
- lst_celsius: Observed land surface temperature
- predicted_lst_celsius: Model-estimated LST
- observed_risk_score: Nullable score from 0 to 1
- predicted_risk_score: Nullable score from 0 to 1
- observed_risk_level: Relative risk category
- predicted_risk_level: Relative risk category
- observed_risk_available: Boolean
- predicted_risk_available: Boolean
- prediction_available: Boolean
- risk_model_version: Risk model identifier
- classification_version: Classification identifier

## Dataset 2: recommendations.parquet

Current schema: 18 columns.

Key fields:
- grid_id: Grid identifier
- date: Observation date
- geometry: Grid geometry
- latitude: Latitude
- longitude: Longitude
- observed_risk_score: Nullable score from 0 to 1
- observed_risk_level: Relative risk category
- cooling_recommendations: Recommendation text
- recommendation_reasons: Explanation text
- recommendation_count: Number of recommendations
- intervention_priority: Nullable integer from 1 to 4
- intervention_eligible: Boolean
- intervention_priority_score: Nullable risk score
- intervention_rank: Nullable integer rank
- intervention_priority_label: Priority category
- cooling_rule_version: Rule version
- ranking_version: Ranking version

Multiple recommendations and reasons are separated
by the delimiter " | ".

## Risk Categories
- Low
- Moderate
- High
- Very High
- Insufficient Data

## Missing Data Policy
Missing risk scores and ranks remain null.
Missing indicators must not be interpreted as zero risk.
Insufficient Data must be displayed separately.

## Integration
Join both datasets using grid_id and date.
The relationship is one-to-one.

## Restrictions
Predicted LST represents baseline test predictions,
not a future temperature forecast.

Recommendations are preliminary screening suggestions,
not scientifically validated intervention plans.
