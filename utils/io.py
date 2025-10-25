import pandas as pd
from pathlib import Path

DATA_PATH = Path('data') / 'Velib_raw' / '2-csv' / 'stations.csv'

def load_velib_stations(path: Path = DATA_PATH) -> pd.DataFrame:
    if not path.exists():
        raise FileNotFoundError(f"Dataset not found at {path}. Place your CSV there.")
    for enc in ('utf-8', 'utf-8-sig', 'cp1252'):
        try:
            df = pd.read_csv(path, sep=';', encoding=enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        df = pd.read_csv(path, sep=';')
    return df
