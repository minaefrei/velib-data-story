import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px

from utils.io import load_velib_stations
from utils.prep import clean_velib, kpis, simulate_capacity_increase
from sections import intro, overview, deep_dives, conclusions

# Global EFREI Blue Plot Style
PLOTLY_STYLE = dict(
    title_font=dict(size=22, color="#003366"),
    font=dict(color="#001f3f", size=13),
    plot_bgcolor="#f5f8ff",
    paper_bgcolor="#f5f8ff",
    legend_title_font=dict(color="#003366"),
    legend_font=dict(size=12)
)

# Page Configuration
st.set_page_config(page_title="Vélib' Data Story – EFREI 2025", layout='wide')

# -----------------------------------------
# SIDEBAR — NAVIGATION MENU
# -----------------------------------------
st.sidebar.title("Navigation")
page = st.sidebar.radio(
    "Go to:",
    [
        "Introduction",
        "Data Quality",
        "Overview",
        "Deep Dive Analysis",
        "Conclusion"
    ]
)

# Global controls (visible on every page)
st.sidebar.markdown("---")
st.sidebar.header("Global Controls")
capacity_min, capacity_max = st.sidebar.slider("Capacity Range", 0, 100, (0, 100), step=1)
query = st.sidebar.text_input("Search (city or arrondissement name)", value="")
what_if = st.sidebar.slider("What-if Scenario: +% Capacity", 0, 50, 10, step=5, key="slider_whatif")

# -----------------------------------------
# DATA LOADING AND CLEANING
# -----------------------------------------
@st.cache_data(show_spinner=True)
def _load_clean():
    df = load_velib_stations()
    df = clean_velib(df)
    return df

try:
    df = _load_clean()
except FileNotFoundError as e:
    st.error(str(e))
    st.stop()

# Apply filters
mask = (df['capacity'].fillna(0).between(capacity_min, capacity_max))
if query:
    mask &= df['name_clean'].str.contains(query, case=False, na=False)
df_f = df[mask].copy()

# -----------------------------------------
# PAGE STRUCTURE
# -----------------------------------------
if page == "Introduction":
    intro.render()

elif page == "Data Quality":
    st.header("Data Quality Assessment – Vélib’ Dataset")

    st.markdown("""
    This section evaluates the **quality and reliability** of the Vélib’ dataset prior to analysis.
    We aim to identify:
    - the presence of **missing or inconsistent values**;
    - any **duplicate records**;
    - and whether **data types** are correctly formatted (numeric, text, etc.).
    """)

    # Dataset Preview
    st.subheader("Dataset Preview")
    st.dataframe(df.head(10), use_container_width=True)

    # Data Types and Missing Values
    st.subheader("Column Types and Missing Values Check")
    quality_report = pd.DataFrame({
        "Data Type": df.dtypes,
        "Missing Values (%)": df.isna().mean().round(3) * 100,
        "Unique Values Count": df.nunique()
    })
    st.dataframe(quality_report, use_container_width=True)

    # Duplicate Records
    duplicates = df.duplicated().sum()
    if duplicates > 0:
        st.warning(f"{duplicates} duplicate rows detected in the dataset.")
    else:
        st.success("No duplicate records detected in the dataset.")

    # Data Quality Score
    missing_score = 100 - df.isna().mean().mean() * 100
    duplicate_penalty = duplicates / len(df) * 100 if len(df) > 0 else 0
    quality_score = max(0, round(missing_score - duplicate_penalty, 1))

    st.metric(" Overall Data Quality Score", f"{quality_score} / 100")
    
    #  Pie Chart: Data Completeness
    st.subheader(" Overall Dataset Completeness")

    total_cells = df.size
    missing_cells = df.isna().sum().sum()
    complete_cells = total_cells - missing_cells

    pie_data = pd.DataFrame({
        "Status": ["Complete Values", "Missing Values"],
        "Count": [complete_cells, missing_cells]
    })

    fig_pie = px.pie(
        pie_data,
        names="Status",
        values="Count",
        color="Status",
        color_discrete_map={
            "Complete Values": "#0074D9",   # EFREI Blue
            "Missing Values": "#FF4136"     # Red
        },
        title="Distribution of Complete vs Missing Data"
    )

    fig_pie.update_traces(textinfo="label+percent", pull=[0, 0.05])
    fig_pie.update_layout(**PLOTLY_STYLE)

    st.plotly_chart(fig_pie, use_container_width=True)

    #  Data Cleaning Steps Explanation
    st.subheader(" Data Cleaning Steps Performed")
    st.markdown("""
    The following key transformations were applied in the **`clean_velib()`** function:

    1. **Duplicate Removal** — eliminated identical rows.  
    2. **Missing Values Handling** — filled missing coordinates and dropped critical empty rows.  
    3. **Data Type Conversion** — converted the `capacity` column to numerical (`int` or `float`).  
    4. **Name Normalization** — created a lowercase `name_clean` column to simplify text-based filtering.  
    5. **Coordinate Extraction** — separated `coordonnees_geo` into `lat` and `lon` fields.  
    6. **Active Stations Filtering** — retained only stations that are currently open.
    """)

    #  Missing Values Visualization
    st.subheader(" Visualization of Missing Values by Column")
    missing = df.isna().mean().reset_index()
    missing.columns = ["Column", "Missing Value Rate (%)"]
    fig_missing = px.bar(
        missing,
        x="Column",
        y="Missing Value Rate (%)",
        title="Missing Data Rate per Column",
        color="Missing Value Rate (%)",
        color_continuous_scale="Reds"
    )
    fig_missing.update_layout(**PLOTLY_STYLE)
    st.plotly_chart(fig_missing, use_container_width=True)

    # Summary
    st.markdown("""
    ---
    **Conclusion:** The Vélib’ dataset is generally clean and reliable,
    after removing duplicates, correcting data types, and normalizing station names.
    """)

elif page == "Overview":
    overview.render(df_f)

elif page == "Deep Dive Analysis":
    deep_dives.render(df_f)

elif page == "Conclusion":
    m = kpis(df_f)
    added_total = simulate_capacity_increase(df_f, percent=what_if)
    conclusions.render(m, added_total, what_if)

# -----------------------------------------
# FOOTER
# -----------------------------------------
st.markdown("""
---
<div style='text-align:center; color:#003366; font-size:14px;'>
  <b>EFREI Data Storytelling Project 2025 — Vélib’ Data Dashboard 🚴‍♂️</b><br>
  Created by <b>Minab Belmokhtar</b> — EFREI Paris<br>
  <i>Data Source: opendata.paris.fr</i>
</div>
""", unsafe_allow_html=True)
