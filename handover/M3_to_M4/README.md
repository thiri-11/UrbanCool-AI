# \# M3 to M4 Dataset Handover

# 

# \## Dataset

# File: `integrated\_observed\_features\_2026\_12\_17.parquet`

# 

# \## Overview

# \- 4,977 Yangon grid cells

# \- CRS: EPSG:32647

# \- Data kind: observed

# \- Observation date: 2026-12-17

# 

# \## Included data

# \- Landsat 9: LST, NDVI, NDBI, MNDWI

# \- WorldPop 2025: population

# \- OpenStreetMap: building\_density, park\_distance\_m

# 

# \## Missing values

# Some cells have missing Landsat and population values.

# 

# The following fields are currently unavailable in the integrated dataset:

# \- air\_temperature

# \- humidity

# \- vegetation\_fraction

# \- vulnerability\_index

# 

# Missing values are kept as null, not replaced with zero.

# 

# \### Valid Pixel Ratio

# A separate valid pixel ratio dataset is available:

# 

# `data/processed/raster\_aggregations/landsat\_valid\_pixel\_ratio\_2026\_12\_17.parquet`

# 

# \- Total grid cells: 4,977

# \- Defined ratios: 4,959

# \- Null ratios: 18

# \- Mean valid pixel ratio: 82.28%

# 

# M4 should inspect missing values and apply suitable preprocessing before model training.

# 

# \## Notes

# This is the current observed feature dataset from M3.

# It is not a claim that every feature in the full project contract is populated.

