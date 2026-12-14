import pandas as pd, time, requests
from pathlib import Path
OUT = Path(r"C:\Dev\mhm311\output")
da = pd.read_csv(OUT / "mhm_priorites.csv").head(10)
for _, r in da.iterrows():
    url = "https://nominatim.openstreetmap.org/reverse"
    p = {"lat": r.lat, "lon": r.lon, "format": "json", "zoom": 17}
    try:
        j = requests.get(url, params=p, headers={"User-Agent":"mhm311-analyse"}, timeout=15).json()
        print(f"{r.DAUID}  {j.get('display_name','?')[:90]}")
    except Exception as e:
        print(f"{r.DAUID}  erreur: {e}")
    time.sleep(1.2)
