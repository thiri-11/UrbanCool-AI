
# C03 – Machine Learning Prediction Contract

## 1. Producer
Member 4 – Machine Learning & Explainable AI

## 2. Consumers
- Member 1 – Database Integration
- Member 5 – Risk Decision
- Member 6 – Dashboard

## 3. Input
File: sample_data/features.parquet
Source: Member 3 – Geospatial
Schema Version: 0.1.0

## 4. Prediction Target
lst_celsius

Unit: Degrees Celsius

## 5. Candidate Input Features
- latitude
- longitude
- ndvi
- ndbi
- mndwi
- population
- air_temperature
- humidity
- park_distance_m
- vegetation_fraction
- building_density
- valid_pixel_ratio

vulnerability_index requires leakage review
before inclusion.

## 6. Excluded Columns
- grid_id (identifier)
- date (identifier / temporal field)
- geometry (spatial geometry)
- data_kind (provenance)

## 7. Output
File: predictions.parquet

## 8. Output Fields
- grid_id: String
- date: Date (ISO 8601)
- model_version: String
- predicted_lst_celsius: Float32
- observed_lst_celsius: Nullable Float32
- prediction_error: Nullable Float32
- data_kind: String

## 9. Prediction Error
prediction_error =
predicted_lst_celsius - observed_lst_celsius

If observed_lst_celsius is null,
prediction_error must also be null.

## 10. Metadata
File: metrics.json

- schema_version
- model_version
- model_type
- target
- data_kind
- mae
- rmse
- r2
- training_rows
- testing_rows
- validation_method
- random_seed

## 11. Data Provenance
Allowed values:
- observed
- synthetic

Synthetic and observed results must
be reported separately.

## 12. Validation Rules
- grid_id must not be null.
- date must be a valid date.
- predicted_lst_celsius must be numeric.
- Temperature unit must be Celsius.
- No duplicate prediction keys.
- Missing target rows must not be used for training.
