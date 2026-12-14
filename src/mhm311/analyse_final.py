from pathlib import Path
import numpy as np
import pandas as pd

BASE = Path(r"C:\Dev\mhm311")
DEST = BASE / "data" / "externe"
OUT = BASE / "output"

da = pd.read_csv(DEST / "pop_da_mhm.csv")
lat = da["lat"].to_numpy(dtype=np.float32)
lon = da["lon"].to_numpy(dtype=np.float32)
codes = da["DAUID"].to_numpy()

sig = pd.read_parquet(BASE / "data" / "processed" / "requetes311.parquet",
                      columns=["ACTI_NOM", "ARRONDISSEMENT", "LOC_LAT", "LOC_LONG"])
sig = sig[sig["ARRONDISSEMENT"].str.contains("Mercier", case=False, na=False)].copy()
sig["lat"] = pd.to_numeric(sig["LOC_LAT"], errors="coerce").astype("float32")
sig["lon"] = pd.to_numeric(sig["LOC_LONG"], errors="coerce").astype("float32")
sig = sig.dropna(subset=["lat", "lon"]).reset_index(drop=True)
avant = len(sig)

compte = sig.groupby(["lat", "lon"])["lat"].transform("size")
sig = sig[compte <= 300].reset_index(drop=True)
print(f"Retire {avant - len(sig):,} requetes sur points de repli (>300 identiques)")
print(f"Conserve {len(sig):,} signalements")

facteur = np.float32(np.cos(np.radians(45.5)))
affect = np.empty(len(sig), dtype=np.int32)
for d in range(0, len(sig), 200_000):
    f = min(d + 200_000, len(sig))
    dlat = sig["lat"].to_numpy()[d:f, None] - lat[None, :]
    dlon = (sig["lon"].to_numpy()[d:f, None] - lon[None, :]) * facteur
    affect[d:f] = (dlat**2 + dlon**2).argmin(axis=1)
sig["DAUID"] = codes[affect]

total = sig.groupby("DAUID").size().rename("signalements")
social = (sig[sig["ACTI_NOM"] == "Itinérance et cohabitation sociale"]
          .groupby("DAUID").size().rename("social"))

res = (da.set_index("DAUID")
         .join(total).join(social)
         .fillna({"signalements": 0, "social": 0}))
res = res[res["population"] >= 50].copy()

res["taux_1000"] = res["signalements"] / res["population"] * 1000
res["taux_social_1000"] = res["social"] / res["population"] * 1000
med = res["taux_1000"].median()
res["indice"] = (res["taux_1000"] / med).round(2)
res["classe"] = pd.qcut(res["taux_1000"], 5, labels=[1, 2, 3, 4, 5]).astype(int)

res = res.reset_index().sort_values("taux_1000", ascending=False)
res.to_csv(OUT / "mhm_carte_da.csv", index=False)

print(f"\nAires retenues: {len(res)}  |  population: {res['population'].sum():,.0f}")
print(f"Mediane du taux: {med:.0f} pour 1000")
print(f"Signalements totaux: {int(res['signalements'].sum()):,}")
print(f"Signalements cohabitation sociale: {int(res['social'].sum()):,}")
print("\nRepartition des classes:")
print(res["classe"].value_counts().sort_index())
print("\nDix aires au taux le plus eleve:")
print(res.head(10)[["DAUID", "population", "signalements", "taux_1000", "indice"]].round(0))
