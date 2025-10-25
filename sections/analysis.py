# sections/analysis.py
import streamlit as st
import pydeck as pdk
import pandas as pd
from utils.geo import make_grid_density, find_underserved_cells, suggest_new_stations

BLUE = "#003366"
PLOTLY_STYLE = dict(
    title_font=dict(size=22, color=BLUE),
    font=dict(color="#001f3f", size=13),
    plot_bgcolor="#f5f8ff",
    paper_bgcolor="#f5f8ff",
    legend_title_font=dict(color=BLUE),
    legend_font=dict(size=12),
)

def _base_view(df: pd.DataFrame):
    """Set default map view centered on Paris"""
    if df.empty:
        return pdk.ViewState(latitude=48.8566, longitude=2.3522, zoom=11, pitch=0)
    return pdk.ViewState(latitude=float(df["lat"].median()), longitude=float(df["lon"].median()), zoom=11, pitch=0)

def render(df: pd.DataFrame):
    st.header(" Advanced Analysis: Density & Station Placement Suggestions")

    # -------------------------------------------------------------
    #  Control Panel
    # -------------------------------------------------------------
    c1, c2, c3, c4 = st.columns([1, 1, 1, 1])
    with c1:
        cell_km = st.slider("Grid Cell Size (km)", 0.2, 1.5, 0.5, step=0.1, key="cell_slider")
    with c2:
        metric = st.selectbox(
            "Density Metric",
            ["dens_st", "dens_cap"],
            format_func=lambda x: "Stations/km²" if x == "dens_st" else "Capacity/km²",
        )
    with c3:
        frac = st.slider("Under-equipped threshold (% of city average)", 10, 100, 50, step=5, key="frac_slider")
    with c4:
        k = st.slider("Number of suggested stations", 5, 50, 20, step=5, key="prop_slider")

    grid = make_grid_density(df, cell_km=cell_km)

    # -------------------------------------------------------------
    #  KPIs and Grid Metrics
    # -------------------------------------------------------------
    city_avg = grid[metric].mean() if not grid.empty else 0.0
    total_cells = len(grid)
    st.metric("Average City Density", f"{city_avg:.2f} {'st./km²' if metric == 'dens_st' else 'cap./km²'}")
    st.caption(f"Grid composed of {total_cells} cells — cell size: {cell_km}×{cell_km} km")

    # -------------------------------------------------------------
    #  Detect Under-equipped Areas
    # -------------------------------------------------------------
    under = find_underserved_cells(grid, metric=metric, frac_of_city_avg=frac, min_stations=0)
    st.markdown(f"**Detected under-equipped zones:** {len(under)}")

    # -------------------------------------------------------------
    #  Suggest New Station Locations
    # -------------------------------------------------------------
    suggestions = suggest_new_stations(df, under, k=k, min_distance_m=300)
    st.markdown(f"**Suggested new station locations:** {len(suggestions)} (minimum distance of 300 m from existing stations)")

    # -------------------------------------------------------------
    #  Map Visualization (PyDeck)
    # -------------------------------------------------------------
    view = _base_view(df)

    # Hexagonal 3D layer — spatial density
    hex_layer = pdk.Layer(
        "HexagonLayer",
        data=df.rename(columns={"lat": "latitude", "lon": "longitude"}),
        get_position='[longitude, latitude]',
        radius=int(1000 * cell_km / 2),
        elevation_scale=30,
        elevation_range=[0, 1500],
        extruded=True,
        coverage=0.9,
        pickable=False,
    )

    # Existing stations
    pts_exist = pdk.Layer(
        "ScatterplotLayer",
        data=df.rename(columns={"lat": "latitude", "lon": "longitude"}),
        get_position='[longitude, latitude]',
        get_radius=25,
        get_fill_color=[0, 90, 180, 180],  # blue
        pickable=True,
        auto_highlight=True,
    )

    # Suggested new locations (red)
    sug_layer = None
    if not suggestions.empty:
        sug_layer = pdk.Layer(
            "ScatterplotLayer",
            data=suggestions.rename(columns={"lat": "latitude", "lon": "longitude"}),
            get_position='[longitude, latitude]',
            get_radius=40,
            get_fill_color=[200, 30, 30, 220],
            pickable=True,
            auto_highlight=True,
        )

    layers = [hex_layer, pts_exist] + ([sug_layer] if sug_layer is not None else [])
    deck = pdk.Deck(
        map_style=None,
        initial_view_state=view,
        tooltip={"text": "{suggested_name}"},
        layers=layers,
    )
    st.pydeck_chart(deck, use_container_width=True)

    # -------------------------------------------------------------
    #  Detailed Data Tables
    # -------------------------------------------------------------
    colA, colB = st.columns(2)
    with colA:
        st.markdown("**Under-equipped Cells (Top 20)**")
        st.dataframe(
            under[["lat", "lon", "n_stations", "capacity_sum", "dens_st", "dens_cap", "gap"]].head(20),
            use_container_width=True,
        )
    with colB:
        st.markdown("**Suggested New Station Points (Top k)**")
        st.dataframe(suggestions, use_container_width=True)
