
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error

# --------------------------------------------------
# 1. Paths
# --------------------------------------------------
BASE_DIR = Path(r"D:\DA_project")
DATA_FILE = BASE_DIR / "Data" / "Processed" / "hourly_demand.csv"
MODEL_DIR = BASE_DIR / "Models"
OUTPUT_DIR = BASE_DIR / "Data" / "Processed"

MODEL_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# 2. Load and validate data
# --------------------------------------------------
df = pd.read_csv(DATA_FILE, parse_dates=["timestamp"])
df = df.sort_values("timestamp").reset_index(drop=True)

if df["booking_count"].isna().any():
    raise ValueError("booking_count contains missing values.")

if df["timestamp"].duplicated().any():
    raise ValueError("Duplicate timestamps found.")

# --------------------------------------------------
# 3. Create features
# --------------------------------------------------
df["hour"] = df["timestamp"].dt.hour
df["day_of_week"] = df["timestamp"].dt.dayofweek
df["day_of_month"] = df["timestamp"].dt.day
df["month"] = df["timestamp"].dt.month
df["is_weekend"] = (df["day_of_week"] >= 5).astype(int)

# Cyclical features preserve the circular nature of time
df["hour_sin"] = np.sin(2 * np.pi * df["hour"] / 24)
df["hour_cos"] = np.cos(2 * np.pi * df["hour"] / 24)
df["dow_sin"] = np.sin(2 * np.pi * df["day_of_week"] / 7)
df["dow_cos"] = np.cos(2 * np.pi * df["day_of_week"] / 7)

# Lag features use only past booking counts
for lag in [1, 2, 24, 168]:
    df[f"lag_{lag}"] = df["booking_count"].shift(lag)

# Rolling average uses previous hours only
df["rolling_mean_24"] = (
    df["booking_count"].shift(1).rolling(24).mean()
)
df["rolling_mean_168"] = (
    df["booking_count"].shift(1).rolling(168).mean()
)

feature_cols = [
    "hour", "day_of_week", "day_of_month", "month", "is_weekend",
    "hour_sin", "hour_cos", "dow_sin", "dow_cos",
    "lag_1", "lag_2", "lag_24", "lag_168",
    "rolling_mean_24", "rolling_mean_168"
]

model_df = df.dropna(subset=feature_cols).copy()

# --------------------------------------------------
# 4. Chronological train/test split
# --------------------------------------------------
split_time = pd.Timestamp("2024-11-01")

train = model_df[model_df["timestamp"] < split_time].copy()
test = model_df[model_df["timestamp"] >= split_time].copy()

X_train = train[feature_cols]
y_train = train["booking_count"]
X_test = test[feature_cols]
y_test = test["booking_count"]

if train.empty or test.empty:
    raise ValueError("Training or testing data is empty.")

# --------------------------------------------------
# 5. Baseline: previous week's same hour
# --------------------------------------------------
baseline_predictions = test["lag_168"].to_numpy()

# --------------------------------------------------
# 6. Train Random Forest
# --------------------------------------------------
model = RandomForestRegressor(
    n_estimators=200,
    max_depth=15,
    min_samples_leaf=3,
    random_state=42,
    n_jobs=-1
)

model.fit(X_train, y_train)

predictions = model.predict(X_test)
predictions = np.maximum(predictions, 0)

# --------------------------------------------------
# 7. Evaluate both models
# --------------------------------------------------
def evaluate(name, actual, predicted):
    mae = mean_absolute_error(actual, predicted)
    rmse = np.sqrt(mean_squared_error(actual, predicted))

    print(f"\n{name}")
    print(f"MAE:  {mae:.3f} bookings/hour")
    print(f"RMSE: {rmse:.3f} bookings/hour")

    return {"Model": name, "MAE": mae, "RMSE": rmse}

results = [
    evaluate("Weekly baseline", y_test, baseline_predictions),
    evaluate("Random Forest", y_test, predictions)
]

results_df = pd.DataFrame(results)
results_df.to_csv(OUTPUT_DIR / "model_evaluation.csv", index=False)

# --------------------------------------------------
# 8. Save test predictions for Power BI
# --------------------------------------------------
test_output = test[["timestamp", "booking_count"]].copy()
test_output = test_output.rename(
    columns={"booking_count": "actual_bookings"}
)
test_output["baseline_prediction"] = baseline_predictions
test_output["predicted_bookings"] = predictions

test_output.to_csv(
    OUTPUT_DIR / "test_predictions.csv",
    index=False
)

# --------------------------------------------------
# 9. Save model and feature names
# --------------------------------------------------
joblib.dump(
    {"model": model, "features": feature_cols},
    MODEL_DIR / "ridesense_random_forest.joblib"
)

print("\nTraining rows:", len(train))
print("Testing rows:", len(test))
print("\nSaved model to:", MODEL_DIR / "ridesense_random_forest.joblib")
print("Saved evaluation to:", OUTPUT_DIR / "model_evaluation.csv")
print("Saved predictions to:", OUTPUT_DIR / "test_predictions.csv")
print("\nCompare the MAE and RMSE before choosing a model.")
