import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

#  General Map and Design Style
MAPBOX_STYLE = "carto-positron"

def _approx_arrondissement(df: pd.DataFrame):
    """Approximate the arrondissement number based on GPS coordinates."""
    arr_limits = [
        (48.870, 2.350, "1er"),
        (48.863, 2.335, "2e"),
        (48.865, 2.365, "3e"),
        (48.855, 2.365, "4e"),
        (48.853, 2.330, "5e"),
        (48.845, 2.325, "6e"),
        (48.860, 2.315, "7e"),
        (48.875, 2.310, "8e"),
        (48.890, 2.340, "9e"),
        (48.885, 2.355, "10e"),
        (48.875, 2.375, "11e"),
        (48.870, 2.400, "12e"),
        (48.835, 2.365, "13e"),
        (48.830, 2.295, "14e"),
        (48.855, 2.285, "15e"),
        (48.870, 2.270, "16e"),
        (48.895, 2.320, "17e"),
        (48.895, 2.370, "18e"),
        (48.885, 2.400, "19e"),
        (48.850, 2.400, "20e"),
    ]
    ref = pd.DataFrame(arr_limits, columns=["lat_ref", "lon_ref", "arrondissement"])

    def nearest_arr(lat, lon):
        distances = np.sqrt((ref["lat_ref"] - lat) ** 2 + (ref["lon_ref"] - lon) ** 2)
        return ref.loc[distances.idxmin(), "arrondissement"]

    df["arrondissement"] = df.apply(
        lambda r: nearest_arr(r["lat"], r["lon"]) if not pd.isna(r["lat"]) else "Inconnu",
        axis=1,
    )
    return df


def render(df: pd.DataFrame):
    st.header(" Overview – The Vélib’ Network in Paris")

    if df.empty:
        st.warning(" No data available to display. Please check your filters or dataset.")
        return

    # -------------------------------------------------------
    # KPI — Key Performance Indicators
    # -------------------------------------------------------
    st.subheader(" Main Indicators")
    n_stations = len(df)
    total_capacity = int(df["capacity"].sum())
    median_capacity = df["capacity"].median()
    avg_capacity = df["capacity"].mean()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Active Stations", f"{n_stations:,}".replace(",", " "))
    c2.metric("Total Capacity", f"{total_capacity:,}".replace(",", " "))
    c3.metric("Average Capacity", f"{avg_capacity:.1f}")
    c4.metric("Median Capacity", f"{median_capacity:.0f}")

    st.markdown("---")

    # -------------------------------------------------------
    # Enhanced Map – Plotly Scatter Mapbox
    # -------------------------------------------------------
    st.subheader(" Geographical Distribution of Vélib’ Stations")

    # Add arrondissement info
    df = _approx_arrondissement(df)

    # Interactive map with colors per arrondissement & size by capacity
    fig_map = px.scatter_mapbox(
        df,
        lat="lat",
        lon="lon",
        hover_name="name",
        hover_data={"capacity": True, "arrondissement": True},
        color="arrondissement",
        size="capacity",
        size_max=15,
        zoom=11,
        height=650,
        title="Vélib’ Stations – Colored by Arrondissement and Sized by Capacity",
    )

    fig_map.update_layout(
        mapbox_style=MAPBOX_STYLE,
        margin=dict(l=0, r=0, t=50, b=0),
        legend_title_text="Arrondissement",
    )

    st.plotly_chart(fig_map, use_container_width=True)

    # -------------------------------------------------------
    # Quick Insights
    # -------------------------------------------------------
    st.markdown(
        """
    ###  Quick Insights:
    - Central arrondissements (1er–11e) show a **high concentration** of stations.  
    - Outer districts like **13e, 18e, 19e, and 20e** have fewer but larger stations.  
    - The size of bubbles indicates each station’s **bike capacity**.  
    - Hover over the points to see **station names and capacity**.
    """
    )

    # -------------------------------------------------------
    # Ranking by Arrondissement
    # -------------------------------------------------------
    st.markdown("---")
    st.subheader(" Ranking of the Best-Equipped Arrondissements")

    arr_stats = (
        df.groupby("arrondissement", as_index=False)["capacity"]
        .sum()
        .sort_values("capacity", ascending=False)
    )

    top10 = arr_stats.head(10)

    fig_arr = px.bar(
        top10,
        x="capacity",
        y="arrondissement",
        orientation="h",
        title="Top 10 Arrondissements by Total Vélib’ Capacity",
        color="capacity",
        color_continuous_scale="Blues",
        text="capacity",
    )

    fig_arr.update_traces(
        textposition="outside",
        marker_line_color="#003366",
        marker_line_width=1.5,
    )

    fig_arr.update_layout(
        title_font=dict(size=22, color="#003366"),
        font=dict(color="#001f3f", size=13),
        plot_bgcolor="#f5f8ff",
        paper_bgcolor="#f5f8ff",
        xaxis_title="Total Capacity (number of bikes)",
        yaxis_title="Arrondissement",
        showlegend=False,
    )

    st.plotly_chart(fig_arr, use_container_width=True)

    st.info(
        " This chart highlights the 10 arrondissements with the highest total Vélib’ capacity, calculated from GPS data."
    )
