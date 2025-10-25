import pandas as pd
import numpy as np

def split_coords(df: pd.DataFrame) -> pd.DataFrame:
    if 'coordonnees_geo' not in df.columns:
        return df
    def to_lat_lon(val):
        if pd.isna(val):
            return np.nan, np.nan
        s = str(val).strip().replace(',,', ',').replace('\xa0', ' ')
        parts = [p.strip() for p in s.split(',') if p.strip()]
        if len(parts) >= 2:
            try:
                lat = float(parts[0].replace(',', '.'))
                lon = float(parts[1].replace(',', '.'))
                return lat, lon
            except ValueError:
                return np.nan, np.nan
        return np.nan, np.nan
    latlon = df['coordonnees_geo'].map(lambda v: to_lat_lon(v))
    df[['lat','lon']] = pd.DataFrame(latlon.tolist(), index=df.index)
    return df

def clean_velib(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df.columns = [c.strip().lower() for c in df.columns]
    if 'capacity' in df.columns:
        df['capacity'] = pd.to_numeric(df['capacity'], errors='coerce')
    df = split_coords(df)
    df = df.dropna(subset=['lat','lon'])
    df = df[df['capacity'].fillna(0) >= 0]
    df['name_clean'] = df.get('name', '').astype(str).str.strip()
    df['has_hours'] = df.get('station_opening_hours', '').astype(str).str.len().gt(0)
    return df

def kpis(df: pd.DataFrame) -> dict:
    return {
        'n_stations': int(df.shape[0]),
        'capacity_total': int(df['capacity'].fillna(0).sum()),
        'capacity_median': float(df['capacity'].median() if 'capacity' in df.columns else float('nan')),
        'with_hours': int(df['has_hours'].sum()) if 'has_hours' in df.columns else 0,
    }

def simulate_capacity_increase(df: pd.DataFrame, percent: float) -> int:
    base = df['capacity'].fillna(0).sum()
    return int(round(base * (1 + percent/100.0)))
