
from sedona.spark import SedonaContext

# Configure Spark and load the matching Sedona JVM library
config = (
    SedonaContext.builder()
    .master("local[2]")
    .appName("UrbanCoolAI_Sedona_Test")
    .config(
        "spark.jars.packages",
        "org.apache.sedona:sedona-spark-4.0_2.13:1.9.0"
    )
    .getOrCreate()
)

# Create Sedona context
sedona = SedonaContext.create(config)

# Sample points and grid polygons
data = [
    (
        "P1",
        "POINT (300250 185250)",
        "POLYGON ((300000 185000, 300500 185000, 300500 185500, 300000 185500, 300000 185000))"
    ),
    (
        "P2",
        "POINT (300750 185250)",
        "POLYGON ((300500 185000, 301000 185000, 301000 185500, 300500 185500, 300500 185000))"
    )
]

df = sedona.createDataFrame(
    data,
    ["point_id", "point_wkt", "polygon_wkt"]
)

df.createOrReplaceTempView("spatial_data")

# Perform spatial containment test
result = sedona.sql("""
    SELECT
        point_id,
        ST_Contains(
            ST_GeomFromWKT(polygon_wkt),
            ST_GeomFromWKT(point_wkt)
        ) AS matched
    FROM spatial_data
""")

result.show()

# Close Spark
sedona.stop()
