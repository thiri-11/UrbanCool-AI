
import pandas as pd
import numpy as np

# Clearly labeled integration-test fixture.
# These are NOT real ML predictions.

data = {
    "grid_id": [
        "YGN_TEST_001",
        "YGN_TEST_002",
        "YGN_TEST_003"
    ],
    "date": [
        "2025-04-15",
        "2025-04-15",
        "2025-04-15"
    ],
    "model_version": ["fixture_v0"] * 3,
    "predicted_lst_celsius": np.array(
        [32.5, 34.0, 35.2],
        dtype="float32"
    ),
    "observed_lst_celsius": np.array(
        [32.0, 34.5, 34.8],
        dtype="float32"
    ),
    "data_kind": ["synthetic"] * 3
}

df = pd.DataFrame(data)

df["prediction_error"] = (
    df["predicted_lst_celsius"]
    - df["observed_lst_celsius"]
).astype("float32")

df["date"] = pd.to_datetime(df["date"])

df.to_parquet(
    "sample_data/predictions_fixture.parquet",
    index=False
)

print("Fixture created successfully!")
print(df)
print("\nShape:", df.shape)
