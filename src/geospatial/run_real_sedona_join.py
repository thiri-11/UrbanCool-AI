from pathlib import Path

from sedona.spark import SedonaContext


ROOT = Path(__file__).resolve().parents[2]

BUILDINGS_PATH = (
    ROOT / "data/processed/spatial_joins/"
    "yangon_osm_buildings_bbox.parquet"
)

GRID_PATH = (
    ROOT / "data/processed/spatial_joins/"
    "ycdc_grid_for_sedona.parquet"
)

OUTPUT_PATH = (
    ROOT / "data/processed/spatial_joins/"
    "sedona_building_grid_result_pandas.parquet"
)

def main():
    config = (
        SedonaContext.builder()
        .master("local[2]")
        .appName("UrbanCoolAI_Real_Sedona_Join")
        .config(
            "spark.jars.packages",
            "org.apache.sedona:sedona-spark-4.0_2.13:1.9.0"
        )
        .getOrCreate()
    )

    sedona = SedonaContext.create(config)

    try:
        print("Loading real OSM buildings and Yangon grid...")

        buildings = sedona.read.parquet(str(BUILDINGS_PATH))
        grids = sedona.read.parquet(str(GRID_PATH))

        print("BUILDINGS:", buildings.count())
        print("GRID CELLS:", grids.count())

        buildings.createOrReplaceTempView("buildings")
        grids.createOrReplaceTempView("grids")

        print("Running Sedona spatial join...")

        result = sedona.sql("""
            SELECT DISTINCT
                b.osm_id,
                g.grid_id
            FROM buildings b
            JOIN grids g
            ON ST_Intersects(
                ST_GeomFromWKB(b.geometry),
                ST_GeomFromWKB(g.geometry)
            )
        """)

        result = result.dropDuplicates(["osm_id", "grid_id"])

        print("MATCHED BUILDING-GRID PAIRS:", result.count())
        print("UNIQUE MATCHED BUILDINGS:", result.select("osm_id").distinct().count())
        print("GRID CELLS WITH BUILDINGS:", result.select("grid_id").distinct().count())

        print("Converting Sedona result to Pandas...")

        result_pd = result.orderBy("osm_id", "grid_id").toPandas()

        print("Saving with PyArrow...")

        result_pd.to_parquet(
            OUTPUT_PATH,
            engine="pyarrow",
            index=False
        )

        print("RESULT SAVED:", OUTPUT_PATH)
        print("SAVED ROWS:", len(result_pd))
        print("SAVED COLUMNS:", list(result_pd.columns))

        print("FIRST 10 ROWS:")
        print(result_pd.head(10).to_string(index=False))

    finally:
        sedona.stop()


if __name__ == "__main__":
    main()