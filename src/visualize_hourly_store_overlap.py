import os
import pandas as pd
import matplotlib.pyplot as plt

INPUT_FILE = "reports/hourly_store_overlap.csv"
OUTPUT_DIR = "reports/figures"

os.makedirs(OUTPUT_DIR, exist_ok=True)

df = pd.read_csv(INPUT_FILE)

# Create store pair labels
df["StorePair"] = df["StoreA"] + " - " + df["StoreB"]

# 1. Generate hourly overlap heatmap
heatmap_data = df.pivot(
    index="StorePair",
    columns="Hour",
    values="JaccardSimilarity"
)

plt.figure(figsize=(16, 7))

plt.imshow(heatmap_data, aspect="auto", interpolation="nearest")
plt.colorbar(label="Jaccard Similarity")

plt.xticks(range(24))
plt.yticks(range(len(heatmap_data.index)), heatmap_data.index)

plt.xlabel("Hour of Day")
plt.ylabel("Store Pair")
plt.title("Hourly Cross-Store Device Overlap")

plt.tight_layout()

plt.savefig(
    f"{OUTPUT_DIR}/hourly_store_overlap_heatmap.png",
    dpi=300
)
plt.close()

# 2. Generate hourly overlap trend chart
plt.figure(figsize=(14, 7))

for store_pair, group in df.groupby("StorePair"):
    group = group.sort_values("Hour")

    plt.plot(
        group["Hour"],
        group["OverlapPercentage"],
        marker="o",
        label=store_pair
    )

plt.xlabel("Hour of Day")
plt.ylabel("Overlap Percentage (%)")
plt.title("Hourly Store Pair Overlap Trends")

plt.xticks(range(24))
plt.grid(True, alpha=0.3)
plt.legend(bbox_to_anchor=(1.02, 1), loc="upper left")

plt.tight_layout()

plt.savefig(
    f"{OUTPUT_DIR}/hourly_store_overlap_trends.png",
    dpi=300
)
plt.close()

print("Hourly overlap visualizations generated successfully!")
print("Heatmap saved: reports/figures/hourly_store_overlap_heatmap.png")
print("Trend chart saved: reports/figures/hourly_store_overlap_trends.png")