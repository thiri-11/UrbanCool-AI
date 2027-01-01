# M3 Integrated Observed Feature Validation Report

## Dataset Information
- File: integrated_observed_features_2026_12_17.parquet
- Observation date: 2026-12-17
- Records: 4,977
- CRS: EPSG:32647
- Geometry: MultiPolygon
- Data kind: observed

## Validation Results

| Check | Result |
|---|---|
| Required columns | PASS |
| Unexpected columns | None |
| CRS validation | PASS |
| Valid geometries | 4,977 |
| Missing geometries | 0 |
| Empty geometries | 0 |
| Invalid geometries | 0 |
| Duplicate grid IDs | 0 |
| Missing grid IDs | 0 |
| JSON Schema errors | 0 |
| Data kind validation | PASS |
| Overall validation | PASS |

## Missing Value Summary

| Feature | Missing | Percentage |
|---|---:|---:|
| lst_celsius | 770 | 15.47% |
| ndvi | 770 | 15.47% |
| ndbi | 770 | 15.47% |
| mndwi | 770 | 15.47% |
| population | 1,500 | 30.14% |
| air_temperature | 4,977 | 100% |
| humidity | 4,977 | 100% |
| vegetation_fraction | 4,977 | 100% |
| vulnerability_index | 4,977 | 100% |
| valid_pixel_ratio | 18 | 0.36% |

## Conclusion

The integrated observed feature dataset passed structural
and JSON Schema validation.

All grid IDs are unique and present.
All geometries are valid MultiPolygons.
The valid_pixel_ratio feature contains 4,959 non-null values
and 18 null values. All available ratios are within the valid range of 0 to 1.
The dataset uses the expected CRS (EPSG:32647).

Some feature values remain unavailable and are represented
as null. These fields require further data integration
before they can be used as populated model inputs.

## Status
M3 integrated observed dataset validation: PASS
