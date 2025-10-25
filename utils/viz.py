import plotly.express as px
import pandas as pd

def histogram_capacity(df: pd.DataFrame):
    return px.histogram(df, x='capacity', nbins=30, title='Répartition des capacités (bornes par station)')

def top_bottom_table(df: pd.DataFrame, n: int = 15):
    top = df.sort_values('capacity', ascending=False).head(n)[['stationcode','name','capacity']]
    bottom = df.sort_values('capacity', ascending=True).head(n)[['stationcode','name','capacity']]
    return top, bottom
