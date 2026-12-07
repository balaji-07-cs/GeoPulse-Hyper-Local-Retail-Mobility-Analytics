import os
from itertools import combinations

import pandas as pd

INPUT_FILE = "data/processed/gps_store_matches.csv"
OUTPUT_DIR = "reports"

os.makedirs(OUTPUT_DIR, exist_ok=True)

df = pd.read_csv(INPUT_FILE)

required_columns = {"DeviceID", "StoreID", "StoreName", "Hour"}

if not required_columns.issubset(df.columns):
    raise ValueError(f"Missing columns: {required_columns - set(df.columns)}")

if df[list(required_columns)].isnull().any().any():
    raise ValueError("Input contains missing values in required columns.")

df["Hour"] = pd.to_numeric(df["Hour"], errors="raise")

if not df["Hour"].between(0, 23).all():
    raise ValueError("Hour must be between 0 and 23.")

# Create device sets for each store and hour
hourly_store_devices = {
    (hour, store): set(group["DeviceID"].unique())
    for (hour, store), group in df.groupby(["Hour", "StoreID"])
}

stores = sorted(df["StoreID"].unique())
hours = range(24)

results = []

# Compare every store pair for every hour
for hour in hours:
    for store_a, store_b in combinations(stores, 2):

        devices_a = hourly_store_devices.get((hour, store_a), set())
        devices_b = hourly_store_devices.get((hour, store_b), set())

        shared = devices_a & devices_b
        union = devices_a | devices_b

        jaccard = len(shared) / len(union) if union else 0

        results.append({
            "Hour": hour,
            "StoreA": store_a,
            "StoreB": store_b,
            "DevicesInStoreA": len(devices_a),
            "DevicesInStoreB": len(devices_b),
            "SharedDevices": len(shared),
            "JaccardSimilarity": round(jaccard, 4),
            "OverlapPercentage": round(jaccard * 100, 2)
        })

hourly_df = pd.DataFrame(results)

output_file = f"{OUTPUT_DIR}/hourly_store_overlap.csv"
hourly_df.to_csv(output_file, index=False)

# Identify peak overlap for each store pair
peak_overlap = (
    hourly_df.sort_values(
        ["SharedDevices", "JaccardSimilarity", "Hour"],
        ascending=[False, False, True]
    )
    .groupby(["StoreA", "StoreB"], as_index=False)
    .first()
)

# Generate report
report = f"""# Hourly Cross-Store Device Overlap Analysis

## Overview

This analysis examines shared synthetic device identifiers
between store pairs across 24 hours.

## Dataset Summary

- Input records: {len(df):,}
- Unique devices: {df['DeviceID'].nunique():,}
- Stores analyzed: {len(stores)}
- Hours analyzed: 24
- Store pairs analyzed: {len(stores) * (len(stores) - 1) // 2}
- Hourly comparison records: {len(hourly_df):,}

## Peak Hourly Overlap by Store Pair

{peak_overlap.to_markdown(index=False)}

## Overall Peak Overlap

{hourly_df.sort_values(
    ["SharedDevices", "JaccardSimilarity"],
    ascending=False
).head(10).to_markdown(index=False)}

## Methodology

For each hour and store pair:

- Identify unique devices associated with each store.
- Calculate shared devices using set intersection.
- Calculate Jaccard similarity using set intersection divided
  by set union.
- Identify the hour with the highest shared-device count.

## Limitations

- The dataset contains synthetic GPS observations.
- Observations do not represent continuous movement trajectories.
- Shared devices do not prove actual customer visits or store switching.
- Hourly overlap is an analytical indicator, not confirmed retail cannibalization.

## Output

{output_file}
"""

report_file = f"{OUTPUT_DIR}/hourly_store_overlap_report.md"

with open(report_file, "w", encoding="utf-8") as file:
    file.write(report)

print("Hourly store overlap analysis completed!")
print(f"Hourly comparison records: {len(hourly_df)}")
print(f"Store pairs analyzed: {len(stores) * (len(stores) - 1) // 2}")
print(f"CSV saved: {output_file}")
print(f"Report saved: {report_file}")
print("\nPeak overlap by store pair:")
print(peak_overlap.to_string(index=False))