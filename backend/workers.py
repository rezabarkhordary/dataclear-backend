import pandas as pd, os
from dataclean_core import clean_dataframe

async def process_file_job(path):
    if path.lower().endswith('.csv'):
        df = pd.read_csv(path)
    else:
        try:
            df = pd.read_excel(path)
        except Exception:
            df = pd.read_csv(path)
    cleaned = clean_dataframe(df)
    out_path = path + '_cleaned.csv'
    cleaned.to_csv(out_path, index=False)
    return out_path
