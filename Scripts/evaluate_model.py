
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd

BASE_DIR = Path(r"D:\DA_project")
DATA_FILE = BASE_DIR / "Data" / "Processed" / "test_predictions.csv"
OUTPUT_FILE = BASE_DIR / "Data" / "Processed" / "actual_vs_predicted.png"

df = pd.read_csv(DATA_FILE, parse_dates=["timestamp"])

# Display the first 7 days of the test period
start = df["timestamp"].min()
end = start + pd.Timedelta(days=7)
week = df[(df["timestamp"] >= start) & (df["timestamp"] < end)]

plt.figure(figsize=(14, 6))
plt.plot(
    week["timestamp"],
    week["actual_bookings"],
    label="Actual bookings"
)
plt.plot(
    week["timestamp"],
    week["predicted_bookings"],
    label="Random Forest predictions"
)

plt.title("RideSense: Actual vs Predicted Hourly Bookings")
plt.xlabel("Timestamp")
plt.ylabel("Bookings per hour")
plt.legend()
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(OUTPUT_FILE, dpi=150)
plt.show()

print("Chart saved to:", OUTPUT_FILE)
