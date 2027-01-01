from pathlib import Path
import math
import geopandas as gpd
from shapely.geometry import box

ROOT = Path(__file__).resolve().parents[2]

STUDY_PATH = ROOT / "data/boundaries/ycdc_study_area.gpkg"
TOWNSHIP_PATH = ROOT / "data/boundaries/ycdc_townships_reviewed.gpkg"
OUTPUT_PATH = ROOT / "data/processed/ycdc_grid_500m.gpkg"

CELL_SIZE = 500
CRS = "EPSG:32647"


def main():
    study = gpd.read_file(STUDY_PATH).to_crs(CRS)
    townships = gpd.read_file(TOWNSHIP_PATH).to_crs(CRS)

    study_area = study.geometry.union_all()

    minx, miny, maxx, maxy = study_area.bounds

    min_col = math.floor(minx / CELL_SIZE)
    max_col = math.floor(maxx / CELL_SIZE)
    min_row = math.floor(miny / CELL_SIZE)
    max_row = math.floor(maxy / CELL_SIZE)

    spatial_index = townships.sindex
    records = []

    for col in range(min_col, max_col + 1):
        for row in range(min_row, max_row + 1):

            full_cell = box(
                col * CELL_SIZE,
                row * CELL_SIZE,
                (col + 1) * CELL_SIZE,
                (row + 1) * CELL_SIZE
            )

            if not full_cell.intersects(study_area):
                continue

            clipped = full_cell.intersection(study_area)

            if clipped.is_empty or clipped.area <= 0:
                continue

            candidates = spatial_index.query(
                clipped, predicate="intersects"
            )

            overlaps = []

            for idx in candidates:
                township = townships.iloc[idx]
                overlap_area = clipped.intersection(
                    township.geometry
                ).area

                if overlap_area > 0.01:
                    overlaps.append(
                        (overlap_area, township["ts_code"],
                         township["ts_name"])
                    )

            if overlaps:
                best = max(overlaps, key=lambda x: x[0])
                township_id = best[1]
                township_name = best[2]
                status = "assigned"
            else:
                township_id = None
                township_name = None
                status = "unresolved"

            records.append({
                "grid_id": f"YGN_32647_{col}_{row}",
                "col": col,
                "row": row,
                "township_id": township_id,
                "township_name": township_name,
                "township_assignment_status": status,
                "cell_area_m2": clipped.area,
                "geometry": clipped
            })

    grid = gpd.GeoDataFrame(
        records, geometry="geometry", crs=CRS
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    grid.to_file(
        OUTPUT_PATH,
        layer="grid_cells",
        driver="GPKG"
    )

    print("Grid generation completed")
    print("Grid cells:", len(grid))
    print("CRS:", grid.crs)
    print("Cell size:", CELL_SIZE, "m")
    print("Assigned:", (grid["township_assignment_status"] == "assigned").sum())
    print("Unresolved:", (grid["township_assignment_status"] == "unresolved").sum())
    print("Unique grid IDs:", grid["grid_id"].nunique())
    print("All geometries valid:", grid.geometry.is_valid.all())
    print("Output:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
