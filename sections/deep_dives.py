import streamlit as st
import pandas as pd
import plotly.express as px

#  EFREI Blue Visual Style
PLOTLY_STYLE = dict(
    title_font=dict(size=22, color="#003366"),
    font=dict(color="#001f3f", size=13),
    plot_bgcolor="#f5f8ff",
    paper_bgcolor="#f5f8ff",
    legend_title_font=dict(color="#003366"),
    legend_font=dict(size=12)
)

def render(df: pd.DataFrame):
    st.header(" Deep Dive Analysis – Station Capacities")

    # Ensure 'capacity' column exists
    if "capacity" not in df.columns:
        st.error(" The 'capacity' column is missing from the dataset.")
        return

    # ------------------------------------------------------------
    #  Data Cleaning and Validation
    # ------------------------------------------------------------
    df["capacity"] = pd.to_numeric(df["capacity"], errors="coerce")
    df = df.dropna(subset=["capacity"])
    df = df[df["capacity"] > 0]

    # ------------------------------------------------------------
    #  CAPACITY DISTRIBUTION — HISTOGRAM
    # ------------------------------------------------------------
    st.subheader(" Distribution of Station Capacities")

    fig_hist = px.histogram(
        df,
        x="capacity",
        nbins=20,
        title="Distribution of the Number of Bikes per Station",
        color_discrete_sequence=["#0074D9"]
    )

    fig_hist.update_layout(
        **PLOTLY_STYLE,
        xaxis_title="Station Capacity (number of bikes)",
        yaxis_title="Number of Stations"
    )

    st.plotly_chart(fig_hist, use_container_width=True)
    st.info(" This chart shows how Vélib’ stations are distributed based on their total capacity.")

    # ------------------------------------------------------------
    #  RANKINGS — TOP & BOTTOM STATIONS
    # ------------------------------------------------------------
    st.subheader(" Station Ranking by Capacity")

    col1, col2 = st.columns(2)

    #  TOP 10 STATIONS
    with col1:
        st.markdown("**Top 10 Largest Stations**")
        top = df.nlargest(10, "capacity")[["name", "capacity"]]
        if top.empty:
            st.warning("No available data for the Top 10 ranking.")
        else:
            fig_top = px.bar(
                top,
                x="name",
                y="capacity",
                title="Top 10 Highest Capacity Stations",
                color="capacity",
                color_continuous_scale="Blues"
            )
            fig_top.update_layout(**PLOTLY_STYLE)
            st.plotly_chart(fig_top, use_container_width=True)

    #  BOTTOM 10 STATIONS
    with col2:
        st.markdown("**Bottom 10 Smallest Stations**")
        bottom = df.nsmallest(10, "capacity")[["name", "capacity"]]
        if bottom.empty:
            st.warning(" No valid data found for the smallest stations.")
        else:
            fig_bottom = px.bar(
                bottom,
                x="name",
                y="capacity",
                title="Bottom 10 Lowest Capacity Stations",
                color="capacity",
                color_continuous_scale="Reds"
            )
            fig_bottom.update_layout(**PLOTLY_STYLE)
            st.plotly_chart(fig_bottom, use_container_width=True)

    # ------------------------------------------------------------
    #  SUMMARY STATISTICS
    # ------------------------------------------------------------
    st.markdown("---")
    st.markdown("###  Summary Statistics on Station Capacity")
    st.write(df["capacity"].describe().to_frame().T.style.format("{:.2f}"))

    st.caption(" Data source: Vélib’ – opendata.paris.fr")
