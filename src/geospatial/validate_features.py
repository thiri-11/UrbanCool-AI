
from pathlib import Path
import json
from datetime import date, datetime

import geopandas as gpd
import pandas as pd
from jsonschema import Draft202012Validator, FormatChecker


ROOT = Path(__file__).resolve().parents[2]
SCHEMA_PATH = ROOT / "contracts/features.schema.json"

EXPECTED_CRS = "EPSG:32647"
EXPECTED_EPSG = 32647
EXPECTED_GEOMETRIES = {"Polygon", "MultiPolygon"}
ALLOWED_DATA_KINDS = {"synthetic", "observed"}


def to_json_value(value):
    """Convert pandas and NumPy values into JSON-compatible values."""

    if value is None:
        return None

    if isinstance(value, (pd.Timestamp, datetime, date)):
        return value.isoformat()

    if hasattr(value, "item"):
        value = value.item()

    if pd.isna(value):
        return None

    return value


def validate_features(input_path):
    input_path = Path(input_path)

    if not input_path.is_absolute():
        input_path = ROOT / input_path

    if not input_path.exists():
        raise FileNotFoundError(
            f"Feature file not found: {input_path}"
        )

    if not SCHEMA_PATH.exists():
        raise FileNotFoundError(
            f"Schema not found: {SCHEMA_PATH}"
        )

    with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
        schema = json.load(file)

    gdf = gpd.read_parquet(input_path)

    print("\n=== UrbanCool AI Feature Validation ===")
    print("Input:", input_path)
    print("Records:", len(gdf))

    # 1. Required columns
    required = schema.get("required", [])
    properties = schema.get("properties", {})

    missing_columns = [
        column for column in required
        if column not in gdf.columns
    ]

    print("\n[1] Required columns")
    print("Missing columns:", missing_columns or "None")

    # 2. Unexpected columns
    allowed = set(properties.keys())

    unexpected = [
        column for column in gdf.columns
        if column not in allowed
    ]

    print("\n[2] Unexpected columns")
    print(unexpected or "None")

    # 3. CRS validation
    print("\n[3] CRS validation")

    actual_epsg = (
        gdf.crs.to_epsg()
        if gdf.crs is not None
        else None
    )

    crs_ok = actual_epsg == EXPECTED_EPSG

    print("Actual CRS:", actual_epsg)
    print("Expected CRS:", EXPECTED_CRS)
    print("CRS correct:", crs_ok)

    # 4. Geometry validation
    print("\n[4] Geometry validation")

    geometry_exists = "geometry" in gdf.columns

    if geometry_exists:
        geometry = gdf.geometry

        missing_geometry = geometry.isna()
        empty_geometry = geometry.notna() & geometry.is_empty
        valid_geometry = (
            geometry.notna()
            & ~geometry.is_empty
            & geometry.is_valid
        )

        polygon_geometry = geometry.geom_type.isin(
            EXPECTED_GEOMETRIES
        )

        geometry_types = (
            geometry.geom_type.value_counts().to_dict()
        )

        print("Geometry types:", geometry_types)
        print("Valid geometries:", int(valid_geometry.sum()))
        print("Missing geometries:", int(missing_geometry.sum()))
        print("Empty geometries:", int(empty_geometry.sum()))
        print(
            "Invalid geometries:",
            int((~valid_geometry & ~missing_geometry).sum())
        )
        print(
            "Non-polygon geometries:",
            int((~polygon_geometry).sum())
        )

        geometry_ok = (
            valid_geometry.all()
            and polygon_geometry.all()
        )

    else:
        print("Geometry column: Missing")
        geometry_ok = False

    # 5. Grid ID validation
    print("\n[5] Grid ID validation")

    if "grid_id" in gdf.columns:
        duplicate_ids = int(
            gdf["grid_id"].duplicated().sum()
        )
        missing_ids = int(
            gdf["grid_id"].isna().sum()
        )
    else:
        duplicate_ids = None
        missing_ids = None

    print("Duplicate IDs:", duplicate_ids)
    print("Missing IDs:", missing_ids)

    grid_id_ok = (
        duplicate_ids == 0
        and missing_ids == 0
    )

    # 6. Missing-value summary
    print("\n[6] Missing-value summary")

    missing_summary = {}

    for column in properties:
        if column not in gdf.columns:
            continue

        count = int(gdf[column].isna().sum())
        missing_summary[column] = count

        if count > 0:
            percentage = (
                count / len(gdf) * 100
                if len(gdf) > 0
                else 0
            )

            print(
                f"{column}: {count} "
                f"({percentage:.2f}%)"
            )

    if not any(missing_summary.values()):
        print("No missing values.")

    # 7. JSON Schema validation
    print("\n[7] JSON Schema validation")

    validator = Draft202012Validator(
        schema,
        format_checker=FormatChecker()
    )

    schema_error_count = 0
    schema_error_samples = []

    for index, row in gdf.iterrows():
        record = {}

        for column in properties:
            if column not in gdf.columns:
                continue

            value = row[column]

            if column == "geometry":
                record[column] = value
            else:
                record[column] = to_json_value(value)

        errors = list(validator.iter_errors(record))

        schema_error_count += len(errors)

        for error in errors:
            if len(schema_error_samples) < 10:
                field = ".".join(
                    map(str, error.absolute_path)
                )

                schema_error_samples.append(
                    f"Row {index}, field {field}: "
                    f"{error.message}"
                )

    print("Schema errors:", schema_error_count)

    for error in schema_error_samples:
        print("-", error)

    # 8. Data kind validation
    print("\n[8] Data kind validation")

    if "data_kind" in gdf.columns:
        data_kind_counts = (
            gdf["data_kind"]
            .value_counts(dropna=False)
            .to_dict()
        )

        unique_kinds = set(
            gdf["data_kind"].dropna().unique()
        )

        data_kind_ok = (
            len(gdf) > 0
            and gdf["data_kind"].notna().all()
            and unique_kinds.issubset(ALLOWED_DATA_KINDS)
            and len(unique_kinds) == 1
        )

        print("Data kind summary:", data_kind_counts)
        print("Allowed kinds:", sorted(ALLOWED_DATA_KINDS))
        print("Single data kind:", data_kind_ok)

    else:
        data_kind_counts = {}
        data_kind_ok = False
        print("Data kind column: Missing")

    # 9. Final result
    structural_ok = (
        len(gdf) > 0
        and not missing_columns
        and not unexpected
        and crs_ok
        and geometry_ok
        and grid_id_ok
        and data_kind_ok
    )

    schema_ok = schema_error_count == 0

    print("\n=== FINAL RESULT ===")
    print(
        "Structural validation:",
        "PASS" if structural_ok else "FAIL"
    )
    print(
        "Schema validation:",
        "PASS" if schema_ok else "FAIL"
    )

    overall_ok = structural_ok and schema_ok

    print(
        "Overall:",
        "PASS" if overall_ok else "REVIEW REQUIRED"
    )

    return {
        "structural_ok": structural_ok,
        "schema_ok": schema_ok,
        "overall_ok": overall_ok,
        "schema_errors": schema_error_count,
        "missing_values": missing_summary,
        "data_kind": data_kind_counts,
    }


if __name__ == "__main__":
    validate_features(
        "data/processed/features/synthetic_yangon_features.parquet"
    )
