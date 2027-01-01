# M3 Integrated Observed Feature Validation Report

## 1. Dataset Information

- File: integrated_observed_features_2026_12_17_with_township.parquet
- Observation date: 2026-12-17
- Records: 4,977
- Columns: 20
- CRS: EPSG:32647
- Geometry: MultiPolygon
- Data kind: observed

## 2. Validation Results

| Check | Result |
|---|---|
| Row count | 4,977 |
| Unique grid IDs | 4,977 |
| Duplicate grid IDs | 0 |
| CRS | EPSG:32647 |
| Geometry type | MultiPolygon |
| Valid geometries | 4,977 |
| Invalid geometries | 0 |
| Null geometries | 0 |

## 3. Township Integration

| Check | Result |
|---|---:|
| Total grid cells | 4,977 |
| Assigned township IDs | 4,245 |
| Assigned township names | 4,245 |
| Unresolved township IDs | 732 |
| Unresolved township names | 732 |

Unresolved township assignments remain null. No township values were fabricated.

## 4. Missing Value Summary (2026)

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
| township_id | 732 | 14.71% |
| township_name | 732 | 14.71% |

Unavailable values are preserved as null.

## 5. 2025 Dataset Limitation

The 2025 integrated dataset contains 4,977 records with date 2025-01-01 and data_kind observed.

However, LST, NDVI, NDBI, MNDWI and valid_pixel_ratio are entirely missing (100%).

Therefore, it is not yet suitable for a complete multi-date remote-sensing dataset. The 2025 observation source and missing satellite data require further verification with M2.

## 6. Silver Storage

- Bucket: urbancool-silver
- Dataset: geospatial/features/integrated_observed_features_2026_12_17_with_township.parquet
- Manifest: geospatial/metadata/integrated_observed_features_2026_12_17_manifest.json
- Local and remote file sizes were verified to match.

## 7. Known Limitations

- 732 grid cells have unresolved township assignments.
- Weather features are unavailable.
- Vegetation fraction and vulnerability index remain null.
- 2025 satellite-derived features require further integration.
- The extended 20-column dataset schema should be coordinated with the team.

## 8. Conclusion

The 2026 integrated dataset passed row-count, grid uniqueness, CRS and geometry validation.

Township ID and township name were integrated while preserving unresolved assignments as null.

The dataset and manifest were uploaded to Neon Silver storage and their remote file sizes were verified.

Multi-date remote-sensing completeness and unavailable feature integration remain outstanding.

## Status

M3 2026 integrated dataset: VALIDATED AND PUBLISHED

M3 Week 2: Remaining limitations documented; team coordination required.
