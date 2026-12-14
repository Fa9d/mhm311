from pathlib import Path
import numpy as np
import pandas as pd

BASE = Path(r"C:\Dev\mhm311")
DEST = BASE / "data" / "externe"
OUT = BASE / "output"
OUT.mkdir(exist_ok=True)

da = pd.read_csv(DEST / "pop_da_mhm.csv")
lat = da["lat"].to_numpy(dtype=np.float32)
lon = da["lon"].to_numpy(dtype=np.float32)
codes = da["DAUID"].to_numpy()

sig = pd.read_parquet(BASE / "data" / "processed" / "requetes311.parquet",
                      columns=["ACTI_NOM", "ARRONDISSEMENT",
                               "LOC_LAT", "LOC_LONG", "DDS_DATE_CREATION"])
sig = sig[sig["ARRONDISSEMENT"].str.contains("Mercier", case=False, na=False)]
sig["lat"] = pd.to_numeric(sig["LOC_LAT"], errors="coerce").astype("float32")
sig["lon"] = pd.to_numeric(sig["LOC_LONG"], errors="coerce").astype("float32")
sig = sig.dropna(subset=["lat", "lon"]).reset_index(drop=True)
print(f"Signalements MHM geolocalises: {len(sig):,}")

facteur = np.float32(np.cos(np.radians(45.5)))
affect = np.empty(len(sig), dtype=np.int32)
for debut in range(0, len(sig), 200_000):
    fin = min(debut + 200_000, len(sig))
    dlat = sig["lat"].to_numpy()[debut:fin, None] - lat[None, :]
    dlon = (sig["lon"].to_numpy()[debut:fin, None] - lon[None, :]) * facteur
    affect[debut:fin] = (dlat**2 + dlon**2).argmin(axis=1)
sig["DAUID"] = codes[affect]

res = (sig.groupby("DAUID").size().rename("signalements")
          .to_frame().join(da.set_index("DAUID"), how="right")
          .fillna({"signalements": 0}))
res["taux_pour_1000"] = res["signalements"] / res["population"] * 1000
res = res.sort_values("taux_pour_1000", ascending=False)
res.to_csv(OUT / "mhm_taux_da.csv")

print(f"Aires couvertes: {int((res['signalements'] > 0).sum())} / {len(res)}")
print(f"Mediane: {res['taux_pour_1000'].median():.1f} pour 1000")
print(f"Total: {int(res['signalements'].sum()):,}")
print(res.head(10)[["population", "signalements", "taux_pour_1000"]].round(2))
