from pathlib import Path

import h3
import pandas as pd

INPUT_FILE = Path("data/raw/synthetic_gps_data.csv")
OUTPUT_DIR = Path("data/processed")

H3_RESOLUTION = 9


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(INPUT_FILE)

    required_columns = ["DeviceID", "Lat", "Long", "Timestamp"]
    missing = set(required_columns) - set(df.columns)

    if missing:
        raise ValueError(f"Missing required columns: {missing}")

    df["Lat"] = pd.to_numeric(df["Lat"], errors="raise")
    df["Long"] = pd.to_numeric(df["Long"], errors="raise")

    if not df["Lat"].between(-90, 90).all():
        raise ValueError("Invalid latitude values detected.")

    if not df["Long"].between(-180, 180).all():
        raise ValueError("Invalid longitude values detected.")

    df["Timestamp"] = pd.to_datetime(df["Timestamp"], errors="raise")

    # Assign every GPS ping to an H3 hexagonal cell.
    df["H3Cell"] = df.apply(
        lambda row: h3.latlng_to_cell(
            row["Lat"],
            row["Long"],
            H3_RESOLUTION
        ),
        axis=1
    )

    df["H3Resolution"] = H3_RESOLUTION

    indexed_file = OUTPUT_DIR / "gps_h3_indexed.csv"
    df.to_csv(indexed_file, index=False)

    # Aggregate GPS activity by H3 cell.
    summary = (
        df.groupby("H3Cell")
        .agg(
            ping_count=("DeviceID", "size"),
            unique_devices=("DeviceID", "nunique"),
            first_seen=("Timestamp", "min"),
            last_seen=("Timestamp", "max")
        )
        .reset_index()
    )

    # Calculate the geographic center of each hexagonal cell.
    summary["CenterLat"] = summary["H3Cell"].apply(
        lambda cell: h3.cell_to_latlng(cell)[0]
    )

    summary["CenterLong"] = summary["H3Cell"].apply(
        lambda cell: h3.cell_to_latlng(cell)[1]
    )

    summary["H3Resolution"] = H3_RESOLUTION

    summary_file = OUTPUT_DIR / "h3_cell_summary.csv"
    summary.to_csv(summary_file, index=False)

    print("\nH3 SPATIAL INDEXING COMPLETED")
    print("--------------------------------")
    print(f"GPS records processed: {len(df)}")
    print(f"Unique H3 cells: {df['H3Cell'].nunique()}")
    print(f"H3 resolution: {H3_RESOLUTION}")
    print(f"Indexed GPS data: {indexed_file}")
    print(f"Cell summary: {summary_file}")

    print("\nTop 10 busiest H3 cells:")
    print(
        summary.sort_values("ping_count", ascending=False)
        .head(10)
        .to_string(index=False)
    )


if __name__ == "__main__":
    main()
