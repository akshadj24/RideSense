"""Create an analysis-ready NCR ride-bookings dataset from the raw source."""

from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent
RAW_PATH = PROJECT_ROOT / "Data" / "Raw" / "ncr_ride_bookings.csv"
OUTPUT_DIR = PROJECT_ROOT / "Data" / "Processed"
OUTPUT_PATH = OUTPUT_DIR / "ncr_ride_bookings_cleaned.csv"

COLUMN_RENAMES = {
    "Date": "booking_date",
    "Time": "booking_time",
    "Booking ID": "booking_id",
    "Booking Status": "booking_status",
    "Customer ID": "customer_id",
    "Vehicle Type": "vehicle_type",
    "Pickup Location": "pickup_location",
    "Drop Location": "drop_location",
    "Avg VTAT": "avg_vtat_minutes",
    "Avg CTAT": "avg_ctat_minutes",
    "Cancelled Rides by Customer": "cancelled_by_customer",
    "Reason for cancelling by Customer": "customer_cancellation_reason",
    "Cancelled Rides by Driver": "cancelled_by_driver",
    "Driver Cancellation Reason": "driver_cancellation_reason",
    "Incomplete Rides": "incomplete_ride",
    "Incomplete Rides Reason": "incomplete_ride_reason",
    "Booking Value": "booking_value",
    "Ride Distance": "ride_distance_km",
    "Driver Ratings": "driver_rating",
    "Customer Rating": "customer_rating",
    "Payment Method": "payment_method",
}

STRING_COLUMNS = [
    "booking_id",
    "booking_status",
    "customer_id",
    "vehicle_type",
    "pickup_location",
    "drop_location",
    "customer_cancellation_reason",
    "driver_cancellation_reason",
    "incomplete_ride_reason",
    "payment_method",
]

FLAG_COLUMNS = ["cancelled_by_customer", "cancelled_by_driver", "incomplete_ride"]


def validate(cleaned: pd.DataFrame) -> None:
    """Fail loudly if an essential cleaning or business rule is violated."""
    completed = cleaned["booking_status"].eq("Completed")
    incomplete = cleaned["booking_status"].eq("Incomplete")
    cancelled_customer = cleaned["booking_status"].eq("Cancelled by Customer")
    cancelled_driver = cleaned["booking_status"].eq("Cancelled by Driver")

    checks = {
        "duplicate rows": cleaned.duplicated().sum(),
        "invalid timestamps": cleaned["booking_timestamp"].isna().sum(),
        "quoted IDs": cleaned["booking_id"].str.match(r'^".*"$').sum(),
        "completed rides missing operational data": (
            completed
            & cleaned[
                [
                    "booking_value",
                    "ride_distance_km",
                    "payment_method",
                    "driver_rating",
                    "customer_rating",
                ]
            ].isna().any(axis=1)
        ).sum(),
        "incomplete rides missing required data": (
            incomplete
            & cleaned[
                [
                    "booking_value",
                    "ride_distance_km",
                    "payment_method",
                    "incomplete_ride",
                    "incomplete_ride_reason",
                ]
            ].isna().any(axis=1)
        ).sum(),
        "customer cancellations missing marker or reason": (
            cancelled_customer
            & cleaned[
                ["cancelled_by_customer", "customer_cancellation_reason"]
            ].isna().any(axis=1)
        ).sum(),
        "driver cancellations missing marker or reason": (
            cancelled_driver
            & cleaned[
                ["cancelled_by_driver", "driver_cancellation_reason"]
            ].isna().any(axis=1)
        ).sum(),
        "invalid ratings": (
            (cleaned["driver_rating"].notna() & ~cleaned["driver_rating"].between(3, 5))
            | (cleaned["customer_rating"].notna() & ~cleaned["customer_rating"].between(3, 5))
        ).sum(),
        "nonpositive fares or distances": (
            (cleaned["booking_value"].notna() & cleaned["booking_value"].le(0))
            | (cleaned["ride_distance_km"].notna() & cleaned["ride_distance_km"].le(0))
        ).sum(),
    }
    failures = {name: count for name, count in checks.items() if count}
    if failures:
        raise ValueError(f"Cleaning validation failed: {failures}")


def main() -> None:
    raw = pd.read_csv(RAW_PATH)
    cleaned = raw.rename(columns=COLUMN_RENAMES).copy()

    for column in STRING_COLUMNS:
        cleaned[column] = cleaned[column].astype("string").str.strip()

    for column in ["booking_id", "customer_id"]:
        cleaned[column] = cleaned[column].str.strip('"')

    cleaned["booking_timestamp"] = pd.to_datetime(
        cleaned["booking_date"] + " " + cleaned["booking_time"],
        format="%Y-%m-%d %H:%M:%S",
        errors="coerce",
    )
    cleaned["booking_date"] = pd.to_datetime(
        cleaned["booking_date"], format="%Y-%m-%d", errors="coerce"
    ).dt.date
    cleaned["booking_time"] = pd.to_datetime(
        cleaned["booking_time"], format="%H:%M:%S", errors="coerce"
    ).dt.time

    for column in FLAG_COLUMNS:
        cleaned[column] = cleaned[column].astype("Int64")

    cleaned.insert(0, "ride_record_id", range(1, len(cleaned) + 1))
    validate(cleaned)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    cleaned.to_csv(OUTPUT_PATH, index=False)
    print(f"Rows written: {len(cleaned):,}")
    print(f"Columns written: {len(cleaned.columns)}")
    print(f"Output: {OUTPUT_PATH}")
    print(f"Repeated booking-ID rows retained: {cleaned['booking_id'].duplicated(keep=False).sum():,}")


if __name__ == "__main__":
    main()
