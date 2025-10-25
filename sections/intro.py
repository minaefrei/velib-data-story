import streamlit as st
from streamlit_lottie import st_lottie
import requests

def render():
    # -------------------------------
    #  STYLE & PAGE DESIGN
    # -------------------------------
    st.markdown(
        """
        <style>
        .title-main {
            color: #003366;
            text-align: center;
            font-size: 42px;
            font-weight: bold;
            margin-bottom: -10px;
        }
        .subtitle {
            color: #00509E;
            text-align: center;
            font-size: 20px;
            margin-top: 0px;
        }
        .footer-text {
            text-align: center;
            color: #555;
            font-size: 14px;
            margin-top: 40px;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )

    # -------------------------------
    #  TITLE & ANIMATION
    # -------------------------------
    st.markdown("<h1 class='title-main'> Vélib’ Data Story 🚴‍♂️</h1>", unsafe_allow_html=True)
    st.markdown("<h3 class='subtitle'>An interactive analysis of the Vélib’ network in Paris</h3>", unsafe_allow_html=True)
    st.markdown("### ")

    # -------------------------------
    #  LOAD LOTTIE ANIMATION (TESTED LINK)
    # -------------------------------
    def load_lottie_url(url: str):
        """Try to load animation JSON from LottieFiles"""
        try:
            r = requests.get(url)
            if r.status_code != 200:
                return None
            return r.json()
        except Exception as e:
            st.warning(f"⚠️ Error loading animation: {e}")
            return None

    #  WORKING PUBLIC LOTTIE LINK (bike animation)
    lottie_url = "https://assets10.lottiefiles.com/packages/lf20_w51pcehl.json"
    lottie_velib = load_lottie_url(lottie_url)

    # Debug check
    if lottie_velib is None:
        st.warning(" Animation could not be loaded — displaying fallback image instead.")
    else:
        st.success(" Animation JSON successfully loaded.")

    # Display animation or fallback image
    if lottie_velib:
        st_lottie(lottie_velib, height=300, key="velib_animation")
    else:
        st.image(
            "https://upload.wikimedia.org/wikipedia/commons/0/0b/Velib_station.jpg",
            caption="Vélib’ station in Paris",
            width=500,
        )

    # -------------------------------
    #  PROJECT CONTEXT
    # -------------------------------
    st.markdown("##  Project Context")

    st.markdown("""
    The **Vélib’ Métropole** service is a cornerstone of sustainable mobility in Paris.  
    With more than **20,000 bicycles** and thousands of stations, it provides a rich dataset  
    for a **data-driven analysis** of urban transportation patterns and infrastructure performance.  

    This project was developed as part of the **Data Storytelling module** at **EFREI Paris (Class of 2027)**,  
    with the objective of transforming **open data into meaningful, actionable insights** through interactive analytics.
    """)

    # -------------------------------
    #  PROJECT OBJECTIVES
    # -------------------------------
    st.markdown("##  Project Objectives")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("""
        - Explore the **geographical distribution** of Vélib’ stations  
        - Analyze **station capacity** and **local density trends**  
        - Evaluate the **overall data quality** of the dataset  
        """)
    with col2:
        st.markdown("""
        - Identify **under-equipped areas** in the city  
        - Simulate **“What-if” scenarios** (e.g., +10% capacity)  
        - Present an **interactive and visual summary** of the analysis  
        """)

    st.markdown("---")

    # -------------------------------
    #  DASHBOARD STRUCTURE
    # -------------------------------
    st.markdown("##  Dashboard Structure")

    st.markdown("""
    | Section | Description |
    |----------|-------------|
    |  Data Quality | Assessing dataset cleanliness and consistency |
    |  Overview | Interactive map and global key metrics |
    | Deep Dive Analysis| In-depth exploration, rankings, and trends |
    | What-If Simulation | Potential impact of capacity increase |
    | Conclusion | Summary of findings and recommendations |
    """)

    # -------------------------------
    #  ABOUT THE PROJECT
    # -------------------------------
    st.markdown("---")
    st.markdown("##  About the Project")

    st.info("""
    This dashboard is a **Streamlit-based application** using open data  
    from [**opendata.paris.fr**](https://opendata.paris.fr).  
    It demonstrates the core principles of **Data Storytelling** — understanding, visualizing,  
    and communicating insights effectively through data.
    """)

