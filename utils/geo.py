# utils/geo.py
import numpy as np
import pandas as pd

EARTH_KM_PER_DEG_LAT = 111.320  # ~ km / deg latitude
def km_per_deg_lon_at_lat(lat_deg: float) -> float:
    return EARTH_KM_PER_DEG_LAT * np.cos(np.deg2rad(lat_deg))

def _latlon_to_km(df: pd.DataFrame, lat_col="lat", lon_col="lon"):
    """
    Convertit lat/lon en coordonnées en km (approx locales) centrées sur la médiane.
    Retourne x_km, y_km + facteurs de conversion pour pouvoir revenir en lat/lon.
    """
    lat0 = float(df[lat_col].median()) if not df.empty else 48.8566
    lon0 = float(df[lon_col].median()) if not df.empty else 2.3522
    kx = km_per_deg_lon_at_lat(lat0)
    ky = EARTH_KM_PER_DEG_LAT
    x_km = (df[lon_col] - lon0) * kx
    y_km = (df[lat_col] - lat0) * ky
    return x_km, y_km, lat0, lon0, kx, ky

def _km_to_latlon(x_km, y_km, lat0, lon0, kx, ky):
    lat = y_km / ky + lat0
    lon = x_km / kx + lon0
    return lat, lon

def make_grid_density(df: pd.DataFrame, cell_km: float = 0.5) -> pd.DataFrame:
    """
    Crée une grille carrée (cell_km x cell_km).
    Calcule densité de stations (/km²) et densité de capacité (/km²) par cellule.
    Retourne un DataFrame 'grid' avec : cell_i, cell_j, cx_km, cy_km, lat, lon, 
    n_stations, capacity_sum, area_km2, dens_st, dens_cap.
    """
    if df.empty:
        return pd.DataFrame(columns=["cell_i","cell_j","cx_km","cy_km","lat","lon",
                                     "n_stations","capacity_sum","area_km2","dens_st","dens_cap"])

    x_km, y_km, lat0, lon0, kx, ky = _latlon_to_km(df)
    # indices de cellule
    i = np.floor(x_km / cell_km).astype(int)
    j = np.floor(y_km / cell_km).astype(int)
    tmp = df.copy()
    tmp["_i"] = i
    tmp["_j"] = j

    agg = tmp.groupby(["_i","_j"]).agg(
        n_stations=("name", "count"),
        capacity_sum=("capacity", "sum")
    ).reset_index().rename(columns={"_i":"cell_i","_j":"cell_j"})

    # centre de chaque cellule en km
    agg["cx_km"] = (agg["cell_i"] + 0.5) * cell_km
    agg["cy_km"] = (agg["cell_j"] + 0.5) * cell_km

    # retour lat/lon
    agg["lat"], agg["lon"] = _km_to_latlon(agg["cx_km"], agg["cy_km"], lat0, lon0, kx, ky)

    agg["area_km2"] = cell_km * cell_km
    agg["capacity_sum"] = agg["capacity_sum"].fillna(0)
    agg["dens_st"] = agg["n_stations"] / agg["area_km2"]
    agg["dens_cap"] = agg["capacity_sum"] / agg["area_km2"]
    return agg

def find_underserved_cells(grid: pd.DataFrame, metric="dens_st", frac_of_city_avg=0.5, min_stations=0):
    """
    Repère les cellules sous-équipées: densité < frac * moyenne_city
    et contenant au plus 'min_stations' (par défaut 0).
    """
    if grid.empty:
        return grid.copy()
    city_avg = grid[metric].mean()
    mask = (grid[metric] < frac_of_city_avg * city_avg) & (grid["n_stations"] <= min_stations)
    out = grid.loc[mask].copy()
    out["gap"] = (frac_of_city_avg * city_avg) - out[metric]
    # priorité = manque relatif
    out["priority"] = out["gap"].rank(ascending=False, method="first")
    return out.sort_values(["gap"], ascending=False)

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0088
    dlat = np.deg2rad(lat2 - lat1)
    dlon = np.deg2rad(lon2 - lon1)
    a = np.sin(dlat/2)**2 + np.cos(np.deg2rad(lat1)) * np.cos(np.deg2rad(lat2)) * np.sin(dlon/2)**2
    return 2 * R * np.arcsin(np.sqrt(a))

def suggest_new_stations(df_stations: pd.DataFrame,
                         underserved_cells: pd.DataFrame,
                         k: int = 20,
                         min_distance_m: int = 300):
    """
    Propose jusqu'à k nouveaux emplacements aux centres des cellules sous-équipées,
    en imposant une distance minimale aux stations existantes.
    """
    if underserved_cells.empty:
        return underserved_cells.head(0)

    cand = underserved_cells.copy()
    cand = cand.sort_values("gap", ascending=False)
    picks = []
    min_km = min_distance_m / 1000.0

    # matrice pour accélérer la distance au plus proche existant
    st_lat = df_stations["lat"].to_numpy()
    st_lon = df_stations["lon"].to_numpy()

    for _, row in cand.iterrows():
        lat_c, lon_c = float(row["lat"]), float(row["lon"])
        # distance au plus proche existant
        d_exist = haversine_km(lat_c, lon_c, st_lat, st_lon).min() if len(st_lat) else 1e9
        if d_exist >= min_km:
            picks.append(row)
        if len(picks) >= k:
            break

    if not picks:
        return cand.head(0)

    picks = pd.DataFrame(picks).reset_index(drop=True)
    picks["suggested_name"] = [f"Suggérée #{i+1}" for i in range(len(picks))]
    return picks[["lat","lon","gap","priority","suggested_name"]]
