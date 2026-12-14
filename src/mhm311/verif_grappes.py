import pandas as pd, numpy as np
from pathlib import Path
OUT = Path(r"C:\Dev\mhm311\output")
da = pd.read_csv(OUT / "mhm_carte_da.csv")
soc = pd.read_csv(OUT / "mhm_priorites_social.csv")

lat0 = np.radians(da.lat.mean())
da["x"] = np.radians(da.lon)*6371000*np.cos(lat0)
da["y"] = np.radians(da.lat)*6371000

for prefixe in ("246619", "246617", "246632"):
    g = soc[soc.DAUID.astype(str).str.startswith(prefixe)].merge(
        da[["DAUID","x","y"]], on="DAUID")
    if len(g) > 1:
        d = np.sqrt((g.x.values[:,None]-g.x.values)**2 + (g.y.values[:,None]-g.y.values)**2)
        np.fill_diagonal(d, np.inf)
        print(f"{prefixe}: {len(g)} aires, distance max entre voisines {d.min(axis=1).max():.0f} m, "
              f"cas cumules {int(g.social.sum())}")
