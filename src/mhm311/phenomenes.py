import pandas as pd, numpy as np
from pathlib import Path

OUT = Path(r"C:\Dev\mhm311\output")
df = pd.read_parquet(r"C:\Dev\mhm311\data\processed\requetes311.parquet",
                     columns=["ACTI_NOM","ARRONDISSEMENT","LOC_LAT","LOC_LONG"])
df["ACTI_NOM"] = df.ACTI_NOM.fillna("(non classe)")
df = df[df.ARRONDISSEMENT.notna()].copy()
mhm = df.ARRONDISSEMENT.fillna("").str.contains("Mercier", case=False)
d = df[mhm].copy()
d["LAT"] = pd.to_numeric(d.LOC_LAT, errors="coerce")
d["LON"] = pd.to_numeric(d.LOC_LONG, errors="coerce")
d = d.dropna(subset=["LAT","LON"])
print(f"Signalements MHM geolocalises: {len(d):,} sur {int(mhm.sum()):,}")

CATEGORIES = {
 "Proprete et depots illegaux": ["Dépôt illégal - Déchets","Encombrants non ramassés","Dépôt Illégal - Neige"],
 "Voirie degradee": ["Nid-de-poule","Pavage - Réparation"],
 "Dependance (seringues)": ["Seringue"],
 "Itinerance et cohabitation": ["Itinérance et cohabitation sociale"],
 "Espaces clos et vacance": ["IRP - Espace clos"],
 "Occupation de l espace public": ["Occupation du domaine public"],
}

from datetime import date
EXTRACTION = date.today().isoformat()
PERIODE = "2022-01-01 au 2026-12-11"

tot_mtl, tot_mhm = len(df), int(mhm.sum())
gen = []
for nom, labels in CATEGORIES.items():
    n_mhm = int(d.ACTI_NOM.isin(labels).sum())
    n_mtl = int(df.ACTI_NOM.isin(labels).sum())
    part_mhm = n_mhm / tot_mhm if tot_mhm else np.nan
    part_mtl = n_mtl / tot_mtl if tot_mtl else np.nan
    indice = part_mhm / part_mtl if part_mtl else np.nan
    gen.append({"phenomene": nom, "n_mhm": n_mhm, "n_mtl": n_mtl,
                "part_mhm": part_mhm, "part_mtl": part_mtl,
                "indice_composition": indice,
                "periode": PERIODE, "extraction": EXTRACTION})
gen = pd.DataFrame(gen).sort_values("indice_composition", ascending=False)
gen.round({"part_mhm": 4, "part_mtl": 4, "indice_composition": 2}).to_csv(OUT / "phenomenes_general.csv", index=False)
print("\n=== MHM vs Montreal ===")
print(gen.round(2).to_string(index=False))

da = pd.read_csv(OUT / "mhm_carte_da.csv")[["DAUID","lat","lon","population","signalements"]]
lat0 = np.radians(da.lat.mean())
dx = np.radians(da.lon)*6371000*np.cos(lat0); dy = np.radians(da.lat)*6371000
px = np.radians(d.LON)*6371000*np.cos(lat0); py = np.radians(d.LAT)*6371000

idx = np.empty(len(d), dtype=int)
for i in range(0, len(d), 20000):
    cx, cy = px.values[i:i+20000], py.values[i:i+20000]
    dist = (cx[:,None]-dx.values[None,:])**2 + (cy[:,None]-dy.values[None,:])**2
    idx[i:i+20000] = dist.argmin(axis=1)

d["DAUID"] = da.DAUID.values[idx]
table = pd.crosstab(d.DAUID, d.ACTI_NOM)
table = pd.DataFrame({nom: table.reindex(columns=labels).fillna(0).sum(axis=1)
                      for nom, labels in CATEGORIES.items()})
table.insert(0, "total", table.sum(axis=1))
table = table.join(da.set_index("DAUID")[["lat","lon","population"]]).reset_index()
table.to_csv(OUT / "phenomenes_par_aire.csv", index=False)

print("\n=== Verification des totaux ===")
for nom in CATEGORIES:
    print(f"  {nom}: {int(table[nom].sum())}")
print("  Total affecte:", int(table.total.sum()))

