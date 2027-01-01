
from pathlib import Path
import json

import geopandas as gpd
from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parents[2]

SCHEMA_PATH = ROOT / "contracts/features.schema.json"
DATA_PATH = ROOT / "sample_data/features.parquet"


def main():
    # Load feature schema
    with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
        schema = json.load(file)

    # Load GeoParquet dataset
    gdf = gpd.read_parquet(DATA_PATH)

    validator = Draft202012Validator(
        schema,
        format_checker=FormatChecker()
    )

    errors = []

    for index, row in gdf.iterrows():
        record = row.to_dict()

        # Convert date to ISO date string
        if record.get("date") is not None:
            record["date"] = str(record["date"])[:10]

        # Validate non-geometry fields
        for error in validator.iter_errors(record):
            errors.append(
                f"Record {index + 1}, "
                f"field '{error.json_path}': {error.message}"
            )

        # Validate geometry separately
        geometry = row.geometry

        if geometry is None:
            errors.append(
                f"Record {index + 1}: Missing geometry"
            )
            continue

        if geometry.is_empty:
            errors.append(
                f"Record {index + 1}: Empty geometry"
            )
            continue

        if geometry.geom_type not in ("Polygon", "MultiPolygon"):
            errors.append(
                f"Record {index + 1}: Unsupported geometry type "
                f"'{geometry.geom_type}'"
            )
            continue

        if not geometry.is_valid:
            errors.append(
                f"Record {index + 1}: Invalid geometry"
            )

    if errors:
        print("Validation failed:")
        for error in errors:
            print("-", error)
    else:
        print("All records passed schema and geometry validation!")
        print("Records:", len(gdf))
        print("Geometry types:", gdf.geometry.geom_type.value_counts().to_dict())
        print("CRS:", gdf.crs)


if __name__ == "__main__":
    main()
