import pandas as pd, numpy as np
from pathlib import Path

OUT = Path(r"C:\Dev\mhm311\output")
da = pd.read_csv(OUT / "mhm_carte_da.csv")

lat0 = np.radians(da.lat.mean())
da["x"] = np.radians(da.lon) * 6371000 * np.cos(lat0)
da["y"] = np.radians(da.lat) * 6371000

R = 800.0
ind, ind_soc, voisins = [], [], []
for _, r in da.iterrows():
    d2 = (da.x - r.x)**2 + (da.y - r.y)**2
    proches = da[(d2 <= R*R) & (d2 > 0)]
    if len(proches) >= 3:
        base = np.average(proches.taux_1000, weights=proches.signalements)
        base_s = np.average(proches.taux_social_1000, weights=proches.population)
        ind.append(r.taux_1000 / base if base > 0 else np.nan)
        ind_soc.append(r.taux_social_1000 / base_s if base_s > 0 else np.nan)
    else:
        ind.append(np.nan); ind_soc.append(np.nan)
    voisins.append(len(proches))

da["indice_local"] = ind
da["indice_social_local"] = ind_soc
da["voisins"] = voisins
da = da.dropna(subset=["indice_local"])

med = da.indice_local.median()
da["niveau"] = np.where(da.indice_local >= med*1.5, 3,
                np.where(da.indice_local >= med, 2, 1))
da["score"] = da.indice_local * np.sqrt(da.signalements)

cols = ["DAUID","lat","lon","population","signalements","taux_1000",
        "indice_local","indice_social_local","niveau","score"]
res = da.sort_values("score", ascending=False)[cols]
res.head(30).round(2).to_csv(OUT / "mhm_priorites.csv", index=False)

print(f"Mediane locale: {med:.2f} | Aires: {len(da)} | Signalements couverts: {int(da.signalements.sum())}/{int(pd.read_csv(OUT/'mhm_carte_da.csv').signalements.sum())}")
print(res.head(15).round(2).to_string(index=False))
