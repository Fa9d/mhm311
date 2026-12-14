from pathlib import Path
import io, zipfile
import pandas as pd
import requests

DEST = Path(r"C:\Dev\mhm311\data\externe")
DEST.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}

URLS = [
    "https://data.source.coop/dataforcanada/d4c-datapkg-statistical/archive/statcan/geographic_attribute_file/2021_92-151_X.zip",
]

blob = None
for u in URLS:
    try:
        r = requests.get(u, headers=UA, timeout=600)
        r.raise_for_status()
        blob = r.content
        print(f"OK  {len(blob)/1e6:.1f} Mo  {u}")
        break
    except Exception as e:
        print(f"Echec  {u}  {e}")

if blob is None:
    raise SystemExit("Aucune source accessible.")

z = zipfile.ZipFile(io.BytesIO(blob))
nom = [n for n in z.namelist() if n.lower().endswith(".csv")][0]
df = pd.read_csv(z.open(nom), encoding="latin-1", low_memory=False)
print("Colonnes:", list(df.columns))

col_da = next(c for c in df.columns if c.upper().startswith("DAUID"))
col_pop = next(c for c in df.columns if c.upper().startswith("POP"))
pop = df.groupby(col_da)[col_pop].sum().reset_index()
pop.columns = ["DAUID", "population"]
pop.to_csv(DEST / "pop_da.csv", index=False)
print(f"{len(pop)} aires, population totale {pop['population'].sum():,.0f}")
