# Geospatial Grid Validation Report

## 1. Overview

Generated a 500 m grid covering the YCDC study area for the UrbanCool AI geospatial processing pipeline.

- Grid generation script: `src/geospatial/generate_grid.py`
- Output: `data/processed/ycdc_grid_500m.gpkg`
- Coordinate Reference System: EPSG:32647
- Grid resolution: 500 m × 500 m
- Grid alignment origin: (0, 0)

## 2. Grid Generation Results

| Metric | Result |
|---|---:|
| Total grid cells | 4,977 |
| Assigned cells | 4,245 |
| Unresolved cells | 732 |
| Unique grid IDs | 4,977 |

Township assignment uses the maximum intersection area with the reviewed township boundaries.

## 3. Geometry Validation

| Validation | Result |
|---|---:|
| Full 500 m cells | 4,097 |
| Clipped boundary cells | 880 |
| Minimum cell area | 4.47 m² |
| Maximum cell area | 250,000 m² |
| Empty geometries | 0 |
| Invalid geometries | 0 |

Boundary-clipped cells are retained because they intersect the study area. Their areas may be smaller than a complete 500 m × 500 m cell.

## 4. Township Assignment

| Assignment status | Count |
|---|---:|
| Assigned | 4,245 |
| Unresolved | 732 |

The largest assignment counts were:

| Township | Grid cells |
|---|---:|
| Dala | 987 |
| Mingaladon | 479 |
| Dagon Myothit (South) | 393 |
| Dagon Myothit (East) | 387 |
| Dagon Myothit (Seikkan) | 380 |
| Shwepyithar | 303 |
| Hlaingtharya (West) | 163 |
| Hlaingtharya (East) | 157 |
| Insein | 122 |
| North Okkalapa | 119 |

## 5. Unresolved Boundary Investigation

All 732 unresolved cells intersect the suspected anomalous boundary feature identified during source-boundary review.

The feature is associated with a Botahtaung township record (objectid 293). It was excluded from the reviewed township assignment layer because its location and geometry appear inconsistent with the other Botahtaung records.

The original source boundary remains preserved. This anomaly has not been officially confirmed by YCDC, so the exclusion is provisional.

The unresolved cells are retained in the grid output with null township assignments. They must not be silently discarded or assigned to another township.

## 6. Validation Summary

- All 4,977 grid IDs are unique.
- All grid geometries are valid and non-empty.
- Full cells have an area of 250,000 m².
- Boundary-clipped cells are retained.
- Unresolved assignments are explicitly identified.
- The grid uses EPSG:32647 and a fixed 500 m grid alignment.

## 7. Limitations and Next Steps

1. Confirm the suspected Botahtaung boundary anomaly with an authoritative source.
2. Review the 732 unresolved cells before final township-level analysis.
3. Continue improving observed feature coverage, particularly missing Landsat, population, and other environmental feature values.
4. Integrate additional validated features, including population density, when the shared feature schema and team requirements are agreed.
5. Continue validating distributed geospatial processing and document performance evidence for Apache Sedona.

**Status:** Grid generation, geometry validation, township assignment investigation, real Landsat raster aggregation, WorldPop population aggregation, population density preparation, and OSM feature engineering have been completed for the documented datasets. An integrated observed feature dataset containing 4,977 grid records was generated and passed structural and JSON Schema validation. Apache Sedona real-data spatial join results were compared with the GeoPandas reference implementation. The suspected Botahtaung township boundary anomaly remains provisional, and 732 grid cells retain unresolved township assignments.