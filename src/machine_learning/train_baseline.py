
from pathlib import Path
import json

import joblib
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression


# Project directories
ROOT = Path(__file__).resolve().parents[2]

DATA_FILE = ROOT / "outputs" / "cleaned_features.parquet"
MODEL_DIR = ROOT / "models"
OUTPUT_DIR = ROOT / "outputs"

TARGET = "lst_celsius"

FEATURES = [
    "latitude",
    "longitude",
    "ndvi",
    "ndbi",
    "mndwi",
    "population",
    "park_distance_m",
    "building_density",
]


def main():

    MODEL_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Load dataset
    df = pd.read_parquet(DATA_FILE)

    print("Dataset loaded:", df.shape)

    # 2. Select input and target
    X = df[FEATURES].copy()
    y = df[TARGET].copy()

    # 3. Split training and testing data
    X_train, X_test, y_train, y_test = train_test_split(
        X,
        y,
        test_size=0.20,
        random_state=42
    )

    # 4. Build preprocessing and regression pipeline
    model = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("regressor", LinearRegression())
    ])

    # 5. Train model
    model.fit(X_train, y_train)

    # 6. Predict test data
    predictions = model.predict(X_test)

    # 7. Check predictions
    if not np.isfinite(predictions).all():
        raise ValueError("Non-finite predictions detected")

    # 8. Export trained model
    model_path = MODEL_DIR / "baseline_model.joblib"
    joblib.dump(model, model_path)

    # 9. Export test predictions
    prediction_df = pd.DataFrame({
        "grid_id": df.loc[X_test.index, "grid_id"].values,
        "date": df.loc[X_test.index, "date"].values,
        "model_version": "baseline_v1",
        "predicted_lst_celsius": predictions,
        "observed_lst_celsius": y_test.values,
        "prediction_error": predictions - y_test.values,
        "data_kind": df.loc[X_test.index, "data_kind"].values,
    })

    prediction_path = OUTPUT_DIR / "baseline_predictions.parquet"
    prediction_df.to_parquet(prediction_path, index=False)

    # 10. Save model information
    metadata = {
        "model_version": "baseline_v1",
        "model_type": "LinearRegression",
        "target": TARGET,
        "features": FEATURES,
        "training_rows": int(len(X_train)),
        "testing_rows": int(len(X_test)),
        "test_size": 0.20,
        "random_seed": 42,
        "imputation": "Median fitted on training data",
        "data_kind": "observed"
    }

    with open(OUTPUT_DIR / "baseline_metadata.json", "w") as f:
        json.dump(metadata, f, indent=4)

    print("\nBASELINE TRAINING COMPLETED")
    print("---------------------------")
    print("Training rows:", len(X_train))
    print("Testing rows:", len(X_test))
    print("Features:", FEATURES)
    print("Model saved:", model_path)
    print("Predictions saved:", prediction_path)
    print("Metadata saved:", OUTPUT_DIR / "baseline_metadata.json")


if __name__ == "__main__":
    main()
