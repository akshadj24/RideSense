
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

# --------------------------------------------------
# 1. Paths and settings
# --------------------------------------------------
BASE_DIR = Path(r"D:\DA_project")
DATA_DIR = BASE_DIR / "Data" / "Processed"
MODEL_FILE = BASE_DIR / "Models" / "ridesense_random_forest.joblib"
HISTORY_FILE = DATA_DIR / "hourly_demand.csv"
OUTPUT_FILE = DATA_DIR / "future_demand_forecast.csv"

FORECAST_HOURS = 168  # 7 days

# --------------------------------------------------
# 2. Load model and historical hourly data
# --------------------------------------------------
saved = joblib.load(MODEL_FILE)
model = saved["model"]
feature_cols = saved["features"]

history_df = pd.read_csv(
    HISTORY_FILE,
    parse_dates=["timestamp"]
).sort_values("timestamp")

history = history_df.set_index("timestamp")["booking_count"].astype(float)

if history.index.duplicated().any():
    raise ValueError("Historical data contains duplicate timestamps.")

if history.isna().any():
    raise ValueError("Historical booking counts contain missing values.")

if len(history) < 168:
    raise ValueError("At least 168 historical hours are required.")

if not history.index.is_monotonic_increasing:
    raise ValueError("Historical timestamps must be sorted.")

last_timestamp = history.index[-1]
expected_next = last_timestamp + pd.Timedelta(hours=1)

if history.index[-1] - history.index[0] != pd.Timedelta(
    hours=len(history) - 1
):
    raise ValueError("Historical timestamps are not continuous hourly data.")

# --------------------------------------------------
# 3. Create feature row for one future timestamp
# --------------------------------------------------
def make_features(timestamp, values):
    hour = timestamp.hour
    dow = timestamp.dayofweek

    row = {
        "hour": hour,
        "day_of_week": dow,
        "day_of_month": timestamp.day,
        "month": timestamp.month,
        "is_weekend": int(dow >= 5),
        "hour_sin": np.sin(2 * np.pi * hour / 24),
        "hour_cos": np.cos(2 * np.pi * hour / 24),
        "dow_sin": np.sin(2 * np.pi * dow / 7),
        "dow_cos": np.cos(2 * np.pi * dow / 7),
        "lag_1": values.iloc[-1],
        "lag_2": values.iloc[-2],
        "lag_24": values.iloc[-24],
        "lag_168": values.iloc[-168],
        "rolling_mean_24": values.iloc[-24:].mean(),
        "rolling_mean_168": values.iloc[-168:].mean(),
    }

    return pd.DataFrame(
        [[row[col] for col in feature_cols]],
        columns=feature_cols
    )

# --------------------------------------------------
# 4. Predict recursively for the next 168 hours
# --------------------------------------------------
values = history.copy()
forecast_rows = []

future_timestamps = pd.date_range(
    start=expected_next,
    periods=FORECAST_HOURS,
    freq="h"
)

for timestamp in future_timestamps:
    X_future = make_features(timestamp, values)

    prediction = float(model.predict(X_future)[0])

    # Demand counts cannot be negative.
    # Round to a whole booking for practical reporting.
    prediction = max(0, int(round(prediction)))

    forecast_rows.append({
        "timestamp": timestamp,
        "predicted_bookings": prediction,
        "forecast_type": "Forecast"
    })

    # Append this prediction so the next hour can use it as a lag.
    values.loc[timestamp] = prediction

# --------------------------------------------------
# 5. Save forecast for Power BI
# --------------------------------------------------
forecast_df = pd.DataFrame(forecast_rows)
forecast_df["hour_of_day"] = forecast_df["timestamp"].dt.hour
forecast_df["day_of_week"] = forecast_df["timestamp"].dt.dayofweek
forecast_df["date"] = forecast_df["timestamp"].dt.date

forecast_df.to_csv(OUTPUT_FILE, index=False)

# --------------------------------------------------
# 6. Display summary
# --------------------------------------------------
print("\nForecast generated successfully!")
print("Last historical timestamp:", last_timestamp)
print("First forecast timestamp:", forecast_df["timestamp"].min())
print("Last forecast timestamp:", forecast_df["timestamp"].max())
print("Forecast hours:", len(forecast_df))
print("Predicted bookings in next 7 days:",
      forecast_df["predicted_bookings"].sum())
print("\nFirst 10 forecast rows:")
print(forecast_df.head(10).to_string(index=False))
print("\nSaved to:", OUTPUT_FILE)
