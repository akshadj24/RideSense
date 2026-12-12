
from pathlib import Path
from h11 import Data
import pandas as pd

INPUT_FILE = Path(
   "Data/Processed/ncr_ride_bookings_cleaned.csv"
)

OUTPUT_DIR = Path(r"Data/Processed")
OUTPUT_FILE = OUTPUT_DIR / "hourly_demand.csv"

# 2. Load the cleaned dataset
df = pd.read_csv(INPUT_FILE)

print("Original dataset shape:", df.shape)
print("\nAvailable columns:")
print(df.columns.tolist())

# 3. Identify the date and time columns
columns = {col.strip().lower(): col for col in df.columns}

date_col = columns.get("date") or columns.get("booking_date")
time_col = columns.get("time") or columns.get("booking_time")

if date_col is None or time_col is None:
    raise ValueError(
        "Could not identify date and time columns. "
        "Check the printed column names and update date_col/time_col."
    )

# 4. Combine date and time into one timestamp
date_text = df[date_col].astype("string").str.strip()
time_text = df[time_col].astype("string").str.strip()

df["timestamp"] = pd.to_datetime(
    date_text + " " + time_text,
    errors="coerce"
)

# 5. Validate timestamps
invalid_count = df["timestamp"].isna().sum()
print("\nRows with invalid timestamps:", invalid_count)

df = df.dropna(subset=["timestamp"]).copy()

if df.empty:
    raise ValueError(
        "No valid timestamps found. Check the date/time formats."
    )

# 6. Count all bookings per hour
df["hour"] = df["timestamp"].dt.floor("h")

hourly = (
    df.groupby("hour")
    .size()
    .rename("booking_count")
    .to_frame()
)

# 7. Fill missing hours with zero bookings
full_hours = pd.date_range(
    start=hourly.index.min(),
    end=hourly.index.max(),
    freq="h"
)

hourly = hourly.reindex(full_hours, fill_value=0)
hourly.index.name = "timestamp"
hourly = hourly.reset_index()

# 8. Add calendar features for later modeling
hourly["hour_of_day"] = hourly["timestamp"].dt.hour
hourly["day_of_week"] = hourly["timestamp"].dt.dayofweek
hourly["month"] = hourly["timestamp"].dt.month
hourly["is_weekend"] = (
    hourly["day_of_week"] >= 5
).astype(int)

# 9. Save the prepared dataset
hourly.to_csv(OUTPUT_FILE, index=False)

# 10. Display a summary
print("\nHourly dataset shape:", hourly.shape)
print("Total bookings represented:", hourly["booking_count"].sum())
print("Total hourly records:", len(hourly))
print("First timestamp:", hourly["timestamp"].min())
print("Last timestamp:", hourly["timestamp"].max())
print("Hours with zero bookings:", (hourly["booking_count"] == 0).sum())

print("\nFirst 10 rows:")
print(hourly.head(10).to_string(index=False))

print("\nSaved file to:", OUTPUT_FILE)
