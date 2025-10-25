# Vélib’ Data Story – EFREI Paris 2027

> An interactive data storytelling dashboard analyzing the **Vélib’** bike-sharing network in Paris.  
> Built with **Streamlit**, **Plotly**, and **Python**, this project explores the geographical distribution, capacity, and data quality of the Vélib’ system using open data from **opendata.paris.fr**.

---

## Project Overview

The **Vélib’ Métropole** network is a cornerstone of sustainable mobility in the Paris metropolitan area, offering more than **20,000 bicycles** across thousands of stations.  
This project was developed as part of the **Data Storytelling** course at **EFREI Paris (Class of 2027)**.

It aims to:
- Transform open data into an **interactive narrative**  
- Analyze and visualize the **distribution and density** of stations  
- Evaluate **data quality** and **network performance**  
- Identify **under-equipped areas** and simulate **capacity growth** scenarios  

---

##  Dashboard Structure

The Streamlit app is divided into five main sections:

| Section | Description |
|----------|-------------|
| **Introduction** | Context, objectives, and structure of the project |
| **Data Quality** | Data validation, missing values, duplicates, and cleaning steps |
| **Overview** | Interactive map of Vélib’ stations (colored by arrondissement, sized by capacity) |
| **Deep Dive Analysis** | Statistical insights and rankings of stations by capacity |
| **What-If Simulation** | Scenario modeling (+10–50% capacity increase) |
| **Conclusion** | Summary of findings and actionable recommendations |

---

## Key Visualizations

- **Interactive Map (Plotly Mapbox)**  
  → Each station represented by a bubble sized by its capacity and colored by arrondissement.  
  → Hover for name, capacity, and arrondissement.

- **Capacity Distribution**  
  → Histogram of station capacities.  

- **Top/Bottom 10 Stations**  
  → Bar charts of the largest and smallest stations.  

- **Arrondissement Ranking**  
  → Horizontal bar chart showing total Vélib’ capacity by arrondissement.

- **Data Quality Dashboard**  
  → Pie chart for completeness, bar chart for missing values, and data cleaning summary.

---

## Data Cleaning Process

All cleaning steps were implemented in the `clean_velib()` function:

1. **Duplicate Removal** — Removes identical entries.  
2. **Missing Value Handling** — Drops or fills key missing data (coordinates, names).  
3. **Type Conversion** — Ensures `capacity` is numeric.  
4. **Text Normalization** — Creates `name_clean` for easy filtering.  
5. **Geolocation Extraction** — Splits `coordonnees_geo` into `lat` and `lon`.  
6. **Active Station Filtering** — Keeps only open/active stations.

---

## Key Insights

1. Central Paris (1er–11e) has the **highest density** of Vélib’ stations.  
2. Outer arrondissements (13e, 18e, 19e, 20e) are **under-equipped**.  
3. The **average station capacity** is around 25–30 bikes.  
4. After cleaning, the dataset quality score reached **above 90/100**.  
5. A +10% capacity increase could add **thousands of bikes** to the network.

---

## Technical Stack

| Component | Technology |
|------------|-------------|
| **Frontend / UI** | Streamlit |
| **Visualization** | Plotly, PyDeck |
| **Data Processing** | Pandas, NumPy |
| **Animation** | Streamlit-Lottie |
| **Data Source** | [opendata.paris.fr – Vélib’ dataset](https://opendata.paris.fr) |

---

## Installation & Execution

### Clone the repository
```bash
git clone https://github.com/<your_username>/velib-data-story.git
cd velib-data-story

----

### Create a virtual environment
```bash
python -m venv venv

Activate the environment

Windows PowerShell
```bash
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\activate

macOS / Linux:
```bash
source venv/bin/activate

### Install dependencies
```bash
pip install -r requirements.txt

### Launch the dashboard
```bash
streamlit run app.py


Minab Belmokhtar
EFREI Paris – Class of 2027
Data Storytelling Project — Supervised by the Data Visualization teaching team