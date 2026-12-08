import pandas as pd
import h3
import plotly.graph_objects as go
from plotly.colors import sample_colorscale

df = pd.read_csv("data/processed/h3_cell_summary.csv")

max_count = df["ping_count"].max()
min_count = df["ping_count"].min()

fig = go.Figure()

for _, row in df.iterrows():
    boundary = h3.cell_to_boundary(row["H3Cell"])
    lats = [p[0] for p in boundary] + [boundary[0][0]]
    lons = [p[1] for p in boundary] + [boundary[0][1]]

    normalized = (row["ping_count"] - min_count) / max(max_count - min_count, 1)
    color = sample_colorscale("Plasma", [normalized])[0]

    fig.add_trace(go.Scatter(
        x=lons,
        y=lats,
        fill="toself",
        fillcolor=color,
        line=dict(color="white", width=0.6),
        mode="lines",
        name=row["H3Cell"],
        hovertemplate=(
            "H3 Cell: " + str(row["H3Cell"]) +
            "<br>GPS Pings: " + str(row["ping_count"]) +
            "<br>Unique Devices: " + str(row["unique_devices"]) +
            "<extra></extra>"
        ),
        showlegend=False
    ))

fig.update_layout(
    title="GeoPulse - Chennai H3 Mobility Density",
    xaxis_title="Longitude",
    yaxis_title="Latitude",
    template="plotly_white",
    width=1100,
    height=750,
    xaxis=dict(scaleanchor="y", scaleratio=1),
)

fig.write_html("reports/h3_mobility_map.html")

print("H3 HEXAGONAL MOBILITY MAP GENERATED!")
print("Total H3 cells:", len(df))
print("Output: reports/h3_mobility_map.html")
