import pandas as pd
from pathlib import Path

# Project paths
ROOT = Path(__file__).resolve().parent.parent
INPUT_FILE = ROOT / "data" / "processed" / "gps_h3_indexed.csv"
OUTPUT_FILE = ROOT / "data" / "processed" / "h3_hourly_mobility.csv"

# Load H3-indexed GPS data
df = pd.read_csv(INPUT_FILE)

# Convert timestamps
df["Timestamp"] = pd.to_datetime(df["Timestamp"])
df["Hour"] = df["Timestamp"].dt.hour

# Aggregate hourly mobility by H3 cell
hourly = (
    df.groupby(["H3Cell", "Hour"])
    .agg(
        TotalPings=("DeviceID", "count"),
        UniqueDevices=("DeviceID", "nunique")
    )
    .reset_index()
)

# Save results
hourly.to_csv(OUTPUT_FILE, index=False)

print("Hourly H3 mobility aggregation completed!")
print(f"Total records: {len(hourly)}")
print(f"Unique H3 cells: {hourly['H3Cell'].nunique()}")
print(f"Hours covered: {hourly['Hour'].nunique()}")
print(f"Output saved to: {OUTPUT_FILE}")
print("\nSample results:")
print(hourly.head(10))