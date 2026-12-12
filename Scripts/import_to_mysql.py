
import pandas as pd
from pathlib import Path
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

# 1. CSV location
csv_path = Path("Data/Processed/ncr_ride_bookings_cleaned.csv")


username = "root"
password = "admin123"
host = "localhost"
port = 3306
database = "ridesense"

connection_url = URL.create(
    "mysql+pymysql",
    username=username,
    password=password,
    host=host,
    port=port,
    database=database,
)

engine = create_engine(
    connection_url,
    pool_pre_ping=True,
)

# 3. Confirm CSV row count
total_rows = sum(1 for _ in open(csv_path, encoding="utf-8")) - 1
print(f"Rows in CSV: {total_rows:,}")

# 4. Read and insert in batches
batch_size = 5000
inserted = 0

try:
    # Read first batch to establish column names
    first_batch = pd.read_csv(csv_path, nrows=batch_size)

    # Replace the incomplete table with the first batch.
    # Subsequent batches append to the new table.
    first_batch.to_sql(
        name="ride_bookings",
        con=engine,
        if_exists="replace",
        index=False,
        chunksize=1000,
        method="multi",
    )

    inserted = len(first_batch)
    print(f"Imported {inserted:,} / {total_rows:,} rows")

    # Read remaining rows
    for batch in pd.read_csv(
        csv_path,
        skiprows=range(1, batch_size + 1),
        chunksize=batch_size,
    ):
        batch.to_sql(
            name="ride_bookings",
            con=engine,
            if_exists="append",
            index=False,
            chunksize=1000,
            method="multi",
        )

        inserted += len(batch)
        print(f"Imported {inserted:,} / {total_rows:,} rows")

    # 5. Verify the final count
    with engine.connect() as conn:
        actual_rows = conn.execute(
            text("SELECT COUNT(*) FROM ride_bookings")
        ).scalar_one()

    print(f"\nCSV rows: {total_rows:,}")
    print(f"MySQL rows: {actual_rows:,}")

    if actual_rows == total_rows:
        print("SUCCESS: All rows imported.")
    else:
        print("WARNING: Row counts do not match.")

finally:
    engine.dispose()
