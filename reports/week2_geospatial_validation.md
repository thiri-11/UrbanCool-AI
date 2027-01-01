# M3 Week 2 Geospatial Validation Report

## 1. Overview

This report documents the Week 2 geospatial validation and population feature preparation performed by Member 3.

The work covers Landsat raster validation, valid-pixel mask verification, WorldPop population aggregation, population density calculation, and township boundary coverage investigation.

## 2. Landsat Raster Validation

### Source Information

- CRS: EPSG:32647
- Resolution: 30m
- Raster dimensions: 4068 x 5623
- Features: LST, NDVI, NDBI, MNDWI
- Validity mask: valid_mask.tif

### Validity Mask Results

| Check | Result |
|---|---:|
| Valid mask pixels (1) | 8,786,581 |
| Invalid mask pixels (0) | 14,087,783 |
| NoData mask pixels (255) | 0 |
| LST finite pixels | 8,786,581 |
| NDVI finite pixels | 8,786,417 |
| NDBI finite pixels | 8,786,373 |
| MNDWI finite pixels | 8,786,265 |

All finite Landsat raster pixels were located under valid mask pixels. A small number of index pixels were missing even where the common validity mask was valid.

### Grid-Level Aggregation

| Check | Result |
|---|---:|
| Total grid cells | 4,977 |
| Cells with valid pixels | 4,207 |
| Cells with zero valid pixels | 770 |
| Mask and LST zero-pixel counts matched | PASS |

The four Landsat aggregation outputs were checked against the integrated observed dataset. All 4,977 values matched their corresponding aggregation results.

## 3. Township Boundary Coverage Investigation

### Boundary Information

- Township boundary dataset: ycdc_townships_reviewed.gpkg
- Study area dataset: ycdc_study_area.gpkg
- CRS: EPSG:32647
- Township features: 33
- Grid cells: 4,977

### Coverage Results

| Check | Result |
|---|---:|
| Grid cells assigned to townships | 4,245 |
| Unassigned grid cells | 732 |
| Unassigned cells intersecting study area | 732 |
| Unassigned cells intersecting township polygons | 0 |
| Study area | 1,146.837 km² |
| Township polygon union | 971.234 km² |
| Area outside township polygons | 175.602 km² |

The 732 unassigned cells are located in the area covered by the study-area boundary but not by the reviewed township polygons.

Their township IDs and names remain null. No township assignments were invented or manually forced.

## 4. WorldPop Population Validation

### Source Information

- Dataset: WorldPop Global2 R2025A
- Observation year: 2025
- Source file: yangon_population_2025_100m.tif
- Resolution: approximately 100m
- CRS: EPSG:4326
- Units: people per cell
- NoData value: -99999
- Licence: CC BY 4.0
- DOI: 10.5258/SOTON/WP00839

### Population Aggregation Results

Source raster valid pixels: 70,871.

| Check | Result |
|---|---:|
| Total grid cells | 4,977 |
| Cells with valid population pixels | 3,477 |
| Cells overlapping raster but with zero valid pixels | 1,500 |
| Cells with no raster overlap | 0 |
| Aggregated population total | 6,157,321.85 |
| Duplicate grid IDs | 0 |

The 1,500 cells with zero valid pixels contain no valid population observations. They are not confirmed zero-population areas. Their population values remain null rather than being replaced with zero.

The aggregated population total is consistent with the source raster total, allowing for minor floating-point precision differences.

## 5. Population Density Preparation

A separate population density dataset was created:

`data/processed/features/population_density_2025.parquet`

Population density was calculated using:

Population density = Population / Actual grid cell area (km²)

The actual geometry area was used because some grid cells are clipped by the study-area boundary and are smaller than a full 500m x 500m cell.

### Final Validation Results

| Check | Result |
|---|---:|
| Total records | 4,977 |
| Unique grid IDs | 4,977 |
| Invalid geometries | 0 |
| Missing geometries | 0 |
| Negative population values | 0 |
| Negative density values | 0 |
| Density calculation consistency | PASS |
| Valid density values | 3,477 |
| Null density values | 1,500 |
| CRS | EPSG:32647 |

### Population Density Statistics

| Statistic | Result |
|---|---:|
| Mean density | 7,149.09 people/km² |
| Median density | 2,306 people/km² |
| Maximum density | 64,119.43 people/km² |

The mean and median are calculated across grid cells with valid population density values.

## 6. Current Limitations and Notes

- The 732 township-unassigned cells remain unresolved pending authoritative boundary review and team agreement.
- Population values remain null for cells without valid WorldPop pixels. These cells should not be interpreted as confirmed zero-population areas.
- Population density is available in a separate GeoParquet dataset and has not yet been incorporated into the shared feature schema or integrated observed dataset.
- The integrated observed feature dataset has been generated with 4,977 grid records and passed structural and JSON Schema validation. However, several environmental features remain unavailable and are represented as null.
- Real-data spatial join processing with Apache Sedona was executed and compared against the GeoPandas reference implementation.
- No vulnerability index values were generated because an agreed and defensible methodology has not yet been established.
- The valid-pixel-ratio source dataset remains available separately. Its feature has also been integrated into the observed dataset, with 4,959 defined values and 18 null values.
## 7. Conclusion

The Landsat aggregation results were verified against the integrated observed dataset, and the common validity mask was checked against the source rasters.

WorldPop population aggregation was validated against the source raster. A separate population density dataset was successfully created using actual grid geometry areas and passed geometry, uniqueness, and calculation checks.

Township boundary gaps were investigated, and unresolved township assignments were preserved as null.

## Status

M3 Week 2 geospatial validation and population density preparation: COMPLETED for the checks documented above.

### Grid-Level Valid Pixel Ratio

A separate valid-pixel-ratio dataset was generated from the Landsat validity mask (`valid_mask.tif`) for the 2026-12-17 observation.

The ratio was calculated using:

`valid_pixel_ratio = valid_pixel_count / total_pixel_count`

Pixel inclusion follows the center-based rule (`all_touched=False`). Cells with zero denominator retain null ratios because the ratio is undefined.

**Output dataset:**

`data/processed/raster_aggregations/landsat_valid_pixel_ratio_2026_12_17.parquet`

#### Final Validation Results

| Check | Result |
|---|---:|
| Total grid cells | 4,977 |
| Unique grid IDs | 4,977 |
| Cells with defined ratios | 4,959 |
| Cells with null ratios | 18 |
| Invalid geometries | 0 |
| Missing geometries | 0 |
| Ratios outside 0–1 | 0 |
| CRS | EPSG:32647 |

#### Valid Pixel Ratio Statistics

| Statistic | Result |
|---|---:|
| Minimum ratio | 0.0000 |
| Maximum ratio | 1.0000 |
| Mean ratio | 0.8228 (82.28%) |

The mean ratio is calculated across the 4,959 grid cells with defined ratios.

The 18 cells with zero denominator retain null ratios. No artificial zero ratios were assigned.

