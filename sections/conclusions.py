import streamlit as st

def render(metrics: dict, added_total: float, what_if: int):
    st.title(" Summary and Perspectives of the Vélib’ Network")

    st.markdown("""
    After a complete exploration of the Vélib’ dataset, several **key findings** emerge 
    """)

    # ----------------------------------------------------------
    # Summary of Key Indicators
    # ----------------------------------------------------------
    st.subheader(" Summary of Key Indicators")
    st.markdown(f"""
    - Total number of visible stations: **{metrics['n_stations']:,}**  
    - Current total capacity: **{metrics['capacity_total']:,} bikes**  
    - Median station capacity: **{metrics['capacity_median']:.0f} bikes/station**  
    - Stations with defined operating hours: **{metrics['with_hours']:,}**  
    """.replace(",", " "))

    st.markdown("---")

    # ----------------------------------------------------------
    #  What-If Scenario
    # ----------------------------------------------------------
    st.subheader(" ‘What-If’ Simulation")
    st.markdown(f"""
    A simulation of a **+{what_if}%** increase in average station capacity shows that  
    the network could potentially accommodate **{added_total:,.0f} additional bikes**.  
    This growth particularly highlights:
    - already **high-density arrondissements** (requiring better balance), and  
    - **under-equipped outer districts**, which represent potential areas for expansion.  
    """.replace(",", " "))

    st.markdown("---")

    # ----------------------------------------------------------
    #  Key Insights
    # ----------------------------------------------------------
    st.subheader(" Main Insights")
    st.markdown("""
    1. Central Paris stations exhibit **high density** and above-average capacity.  
    2. Several outer arrondissements remain **under-equipped**, despite likely demand.  
    3. Overall, the network is **well-balanced**, but **targeted optimizations** could improve coverage.  
    4. Data quality is **strong** following the cleaning process (duplicates removed, columns standardized).  
    """)

    # ----------------------------------------------------------
    #  Recommendations
    # ----------------------------------------------------------
    st.subheader(" Recommendations")
    st.markdown("""
    - Gradually expand station coverage in the **13th, 18th, 19th, and 20th arrondissements**.  
    - Monitor the capacity of central stations to avoid over-saturation.  
    - Integrate **real-time data** (bike availability, weather, traffic) for future predictive analyses.  
    """)

    st.markdown("---")

    # ----------------------------------------------------------
    #  Summary Message
    # ----------------------------------------------------------
    st.markdown("""
    ###  In Summary
    > The Vélib’ network perfectly illustrates the success of a shared mobility model.  
    > Through open data analysis, we can now **visualize, understand, and anticipate** the evolution of the service.  
    """)

    st.success(" Vélib’ network analysis completed successfully. Thank you for exploring 🚴‍♀️")
