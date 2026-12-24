from pathlib import Path

import geopandas as gpd
import pandas as pd
import shapely


ROOT = Path(__file__).resolve().parents[2]

GRID_PATH = ROOT / "data/processed/ycdc_grid_500m.gpkg"
BUILDINGS_PATH = ROOT / "data/raw/osm/ycdc_buildings.gpkg"
PARKS_PATH = ROOT / "data/raw/osm/ycdc_parks.gpkg"

OUTPUT_PATH = ROOT / "data/processed/features/osm_features.parquet"

CRS = "EPSG:32647"


def main():
    print("Loading grid and OSM data...")

    grid = gpd.read_file(GRID_PATH)
    buildings = gpd.read_file(BUILDINGS_PATH)
    parks = gpd.read_file(PARKS_PATH)

    # Check coordinate systems.
    for name, data in [
        ("Grid", grid),
        ("Buildings", buildings),
        ("Parks", parks),
    ]:
        if data.crs is None:
            raise ValueError(f"{name} has no CRS.")

        if data.crs.to_string() != CRS:
            raise ValueError(f"{name} must use {CRS}.")

    if grid["grid_id"].duplicated().any():
        raise ValueError("Duplicate grid IDs.")

    if not (grid["cell_area_m2"] > 0).all():
        raise ValueError("Invalid grid cell areas.")

    print("Grid cells:", len(grid))
    print("Buildings:", len(buildings))
    print("Parks:", len(parks))

    # 1. Calculate building footprint area per grid cell.
    print("\nCalculating building density...")

    joined = gpd.sjoin(
        buildings[["geometry"]],
        grid[["grid_id", "geometry"]],
        how="inner",
        predicate="intersects",
    )

    print("Building-grid intersections:", len(joined))

    grid_geometries = grid.geometry.iloc[
        joined["index_right"].to_numpy()
    ].to_numpy()

    intersection_geometries = shapely.intersection(
        joined.geometry.to_numpy(),
        grid_geometries,
    )

    intersection_areas = shapely.area(
        intersection_geometries
    )

    area_by_grid = (
        pd.Series(
            intersection_areas,
            index=joined["grid_id"].to_numpy(),
        )
        .groupby(level=0)
        .sum()
    )

    building_area = (
        grid["grid_id"]
        .map(area_by_grid)
        .fillna(0)
        .to_numpy()
    )

    building_density = (
        building_area / grid["cell_area_m2"].to_numpy()
    )

    if (building_density > 1.000001).any():
        count = int((building_density > 1.000001).sum())
        maximum = float(building_density.max())

        raise ValueError(
            f"Building density exceeds 1 in {count} cells. "
            f"Maximum: {maximum}. Check overlapping footprints."
        )

    # 2. Calculate distance from each grid centroid
    # to the nearest selected park polygon.
    print("\nCalculating nearest park distances...")

    park_union = parks.geometry.union_all()
    centroids = grid.geometry.centroid

    park_distance = centroids.distance(park_union)

    # 3. Create a separate feature table.
    features = pd.DataFrame({
        "grid_id": grid["grid_id"],
        "building_density": building_density,
        "park_distance_m": park_distance,
    })

    if features["grid_id"].duplicated().any():
        raise ValueError("Duplicate grid IDs in output.")

    if features[["building_density", "park_distance_m"]].isna().any().any():
        raise ValueError("Missing OSM feature values.")

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    features.to_parquet(
        OUTPUT_PATH,
        index=False,
    )

    print("\nOSM aggregation completed.")
    print("Output:", OUTPUT_PATH)
    print("Records:", len(features))
    print("\nFeature summary:")
    print(features[["building_density", "park_distance_m"]].describe())


if __name__ == "__main__":
    main()
