import pandas as pd, requests, time
from pathlib import Path
OUT = Path(r"C:\Dev\mhm311\output")
da = pd.read_csv(OUT / "mhm_carte_da.csv")
soc = pd.read_csv(OUT / "mhm_priorites_social.csv")
g = soc[soc.DAUID.astype(str).str.startswith("246619")].merge(
    da[["DAUID","lat","lon"]], on="DAUID")
lat, lon = g.lat.mean(), g.lon.mean()
print(f"Centre de la grappe: {lat:.5f}, {lon:.5f}  |  cas: {int(g.social.sum())}")
j = requests.get("https://nominatim.openstreetmap.org/reverse",
    params={"lat":lat,"lon":lon,"format":"json","zoom":16},
    headers={"User-Agent":"mhm311-analyse"}, timeout=15).json()
print("Lieu:", j.get("display_name","?"))
