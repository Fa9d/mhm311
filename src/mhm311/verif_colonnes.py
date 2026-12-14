import pandas as pd, numpy as np
from pathlib import Path

OUT = Path(r"C:\Dev\mhm311\output")
da = pd.read_csv(OUT / "mhm_carte_da.csv")
print("Colonnes:", list(da.columns))
print(da.head())
