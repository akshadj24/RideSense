# NCR Ride Bookings — Cleaning Log

Source: `Data/Raw/ncr_ride_bookings.csv`  
Output: `Data/Processed/ncr_ride_bookings_cleaned.csv`

## Result

- Source rows: 150,000
- Output rows: 150,000
- Output columns: 23
- Rows removed: 0
- Quality-validation failures after cleaning: 0

## Transformations

1. Renamed all columns to descriptive `snake_case` names.
2. Trimmed whitespace from text fields.
3. Removed surrounding double quotes from `booking_id` and `customer_id`.
4. Created `booking_timestamp` by combining the raw date and time values.
5. Converted `booking_date` and `booking_time` to ISO-friendly date and time values.
6. Converted cancellation and incomplete-ride markers to nullable integer flags.
7. Added `ride_record_id`, a unique row-level key from 1 through 150,000.

## Data-use rules

- Use `ride_record_id` as the unique record key. `booking_id` is not unique: 2,457 rows share a booking ID.
- Use `booking_timestamp` for time-series work; do not treat a time-only value as a datetime.
- Missing values in cancellation, incomplete-ride, payment, fare, distance, and rating fields are status-dependent and expected when the related ride outcome did not occur.

## Validation checks passed

- No exact duplicate rows
- No invalid booking timestamps
- No quoted booking IDs remaining
- No completed or incomplete rides missing required operational fields
- No cancellation records missing their required marker or reason
- No ratings outside the 3–5 range
- No nonpositive booking values or ride distances
