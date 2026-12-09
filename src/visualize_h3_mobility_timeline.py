import pandas as pd
import plotly.graph_objects as go
import h3
from pathlib import Path

# --------------------------------------------------
# 1. PROJECT PATHS
# --------------------------------------------------

ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = ROOT / "data" / "processed" / "h3_hourly_mobility.csv"
OUTPUT_FILE = ROOT / "reports" / "h3_mobility_timeline.html"

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# 2. LOAD HOURLY H3 DATA
# --------------------------------------------------

df = pd.read_csv(INPUT_FILE)

required_columns = ["H3Cell", "Hour", "TotalPings", "UniqueDevices"]

if not all(col in df.columns for col in required_columns):
    raise ValueError("Required columns are missing from the input dataset.")

df["Hour"] = df["Hour"].astype(int)

print("Loaded hourly H3 mobility data.")
print(f"Total records: {len(df)}")
print(f"Unique H3 cells: {df['H3Cell'].nunique()}")


# --------------------------------------------------
# 3. CALCULATE H3 CELL CENTERS
# --------------------------------------------------

cells = df["H3Cell"].unique()

cell_centers = {
    cell: h3.cell_to_latlng(cell)
    for cell in cells
}


# --------------------------------------------------
# 4. GENERATE 24-HOUR ANIMATION FRAMES
# --------------------------------------------------

frames = []

max_devices = int(df["UniqueDevices"].max())

for hour in range(24):

    hourly = df[df["Hour"] == hour].copy()

    latitudes = []
    longitudes = []
    device_counts = []
    hover_text = []

    for _, row in hourly.iterrows():

        cell = row["H3Cell"]

        lat, lon = cell_centers[cell]

        latitudes.append(lat)
        longitudes.append(lon)

        device_counts.append(row["UniqueDevices"])

        hover_text.append(
            f"H3 Cell: {cell}<br>"
            f"Hour: {hour:02d}:00<br>"
            f"Unique Devices: {row['UniqueDevices']}<br>"
            f"Total GPS Pings: {row['TotalPings']}"
        )

    trace = go.Scattergeo(

        lat=latitudes,
        lon=longitudes,

        mode="markers",

        marker=dict(
            size=12,
            color=device_counts,
            colorscale="Turbo",
            cmin=0,
            cmax=max_devices,
            showscale=True,
            colorbar=dict(
                title="Unique Devices"
            ),
            opacity=0.85
        ),

        text=hover_text,

        hovertemplate="%{text}<extra></extra>"
    )

    frames.append(
        go.Frame(
            name=str(hour),
            data=[trace]
        )
    )


# --------------------------------------------------
# 5. INITIAL MAP DATA
# --------------------------------------------------

initial_hour = 0

initial_data = frames[initial_hour].data[0]


# --------------------------------------------------
# 6. CREATE INTERACTIVE FIGURE
# --------------------------------------------------

fig = go.Figure(

    data=[initial_data],

    frames=frames
)


# --------------------------------------------------
# 7. CREATE 24-HOUR SLIDER
# --------------------------------------------------

slider_steps = []

for hour in range(24):

    step = dict(

        method="animate",

        label=f"{hour:02d}:00",

        args=[
            [str(hour)],

            {
                "mode": "immediate",

                "frame": {
                    "duration": 400,
                    "redraw": True
                },

                "transition": {
                    "duration": 200
                }
            }
        ]
    )

    slider_steps.append(step)


# --------------------------------------------------
# 8. PLAY AND PAUSE BUTTONS
# --------------------------------------------------

play_pause_buttons = [

    dict(

        label="▶ Play",

        method="animate",

        args=[

            None,

            {
                "frame": {
                    "duration": 500,
                    "redraw": True
                },

                "transition": {
                    "duration": 200
                },

                "fromcurrent": True
            }
        ]
    ),

    dict(

        label="⏸ Pause",

        method="animate",

        args=[

            [None],

            {
                "mode": "immediate",

                "frame": {
                    "duration": 0,
                    "redraw": False
                },

                "transition": {
                    "duration": 0
                }
            }
        ]
    )
]


# --------------------------------------------------
# 9. MAP AND LAYOUT CONFIGURATION
# --------------------------------------------------

fig.update_layout(

    title=dict(

        text="GeoPulse - 24-Hour H3 Mobility Timeline",

        x=0.5
    ),

    geo=dict(

        scope="asia",

        projection_type="mercator",

        showland=True,

        landcolor="rgb(235, 235, 235)",

        showcountries=True,

        countrycolor="rgb(180, 180, 180)",

        showcoastlines=True,

        coastlinecolor="rgb(150, 150, 150)",

        showocean=True,

        oceancolor="rgb(220, 235, 245)",

        center=dict(
            lat=13.03,
            lon=80.23
        ),

        lataxis=dict(
            range=[12.90, 13.15]
        ),

        lonaxis=dict(
            range=[80.10, 80.35]
        )
    ),

    height=800,

    margin=dict(
        l=20,
        r=20,
        t=80,
        b=50
    ),

    sliders=[

        dict(

            active=0,

            currentvalue=dict(
                prefix="Hour: "
            ),

            pad=dict(
                t=50
            ),

            steps=slider_steps
        )
    ],

    updatemenus=[

        dict(

            type="buttons",

            showactive=False,

            direction="left",

            x=0.05,

            y=1.08,

            buttons=play_pause_buttons
        )
    ]
)


# --------------------------------------------------
# 10. GENERATE HTML OUTPUT
# --------------------------------------------------

fig.write_html(

    OUTPUT_FILE,

    include_plotlyjs=True,

    full_html=True,

    auto_open=False
)


# --------------------------------------------------
# 11. VALIDATION
# --------------------------------------------------

print("\n" + "=" * 50)

print("24-HOUR H3 MOBILITY TIMELINE GENERATED!")

print("=" * 50)

print(f"Total H3 cells: {df['H3Cell'].nunique()}")

print(f"Total animation frames: {len(frames)}")

print(f"Hours covered: {df['Hour'].nunique()}")

print(f"Total GPS pings: {df['TotalPings'].sum()}")

print(f"Maximum unique devices in a cell-hour: {max_devices}")

print(f"\nOutput file: {OUTPUT_FILE}")

print("\nFeatures:")
print("- Interactive geographic visualization")
print("- 24-hour timeline slider")
print("- Play and Pause controls")
print("- H3 mobility density visualization")
print("- Hover details for individual H3 cells")
print("- No external map tile dependency")

print("\nValidation completed!")