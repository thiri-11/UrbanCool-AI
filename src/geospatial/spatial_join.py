from pathlib import Path
import geopandas as gpd

ROOT = Path(__file__).resolve().parents[2]

GRID_PATH = ROOT / "data/processed/ycdc_grid_500m.gpkg"
OUTPUT_DIR = ROOT / "data/processed/spatial_joins"

TARGET_CRS = "EPSG:32647"


def spatial_join(input_path, output_name, geometry_type="point"):
    """Join point or polygon datasets to the Yangon 500m grid."""

    input_path = Path(input_path)

    if not input_path.is_absolute():
        input_path = ROOT / input_path

    if geometry_type not in ("point", "polygon"):
        raise ValueError("geometry_type must be 'point' or 'polygon'")

    if not input_path.exists():
        raise FileNotFoundError(f"Input dataset not found: {input_path}")

    grid = gpd.read_file(GRID_PATH)
    source = gpd.read_file(input_path)

    if source.crs is None:
        raise ValueError("Input dataset has no CRS.")

    if source.empty:
        raise ValueError("Input dataset is empty.")

    if source.geometry.isna().any() or source.geometry.is_empty.any():
        raise ValueError("Input dataset contains missing or empty geometries.")

    source = source.to_crs(TARGET_CRS).reset_index(drop=True)
    grid = grid.to_crs(TARGET_CRS)

    # Unique ID for counting original input features.
    source["_source_row"] = range(len(source))

    if geometry_type == "point":
        if not source.geom_type.eq("Point").all():
            raise ValueError("Point mode requires Point geometries.")
        predicate = "within"

    else:
        if not source.geom_type.isin(["Polygon", "MultiPolygon"]).all():
            raise ValueError("Polygon mode requires polygon geometries.")
        predicate = "intersects"

    grid_fields = grid[
        ["grid_id", "township_id", "township_name", "geometry"]
    ]

    result = gpd.sjoin(
        source,
        grid_fields,
        how="left",
        predicate=predicate
    )

    matched_pairs = result["grid_id"].notna().sum()

    matched_inputs = result.loc[
        result["grid_id"].notna(), "_source_row"
    ].nunique()

    unmatched_inputs = len(source) - matched_inputs

    result = result.drop(
        columns=["index_right", "_source_row"],
        errors="ignore"
    )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output_path = OUTPUT_DIR / f"{output_name}.parquet"

    result.to_parquet(output_path)

    print("\nSpatial join completed")
    print("Input records:", len(source))
    print("Output records:", len(result))
    print("Matched input features:", matched_inputs)
    print("Unmatched input features:", unmatched_inputs)
    print("Matched grid pairs:", matched_pairs)
    print("Predicate:", predicate)
    print("CRS:", result.crs)
    print("Output:", output_path)

    return result


if __name__ == "__main__":
    print("UrbanCool AI spatial join module")
    print("Import spatial_join() to process a dataset.")
