import pandas as pd
from pathlib import Path
OUT = Path(r"C:\Dev\mhm311\output")
df = pd.read_parquet(r"C:\Dev\mhm311\data\processed\requetes311.parquet",
                     columns=["ACTI_NOM","ARRONDISSEMENT"])
df["ACTI_NOM"] = df.ACTI_NOM.fillna("(non classe)")
mhm = df.ARRONDISSEMENT.fillna("").str.contains("Mercier", case=False)
tot_mtl, tot_mhm = len(df), int(mhm.sum())

g = df.groupby("ACTI_NOM").size().rename("n_mtl").to_frame()
g["n_mhm"] = df[mhm].groupby("ACTI_NOM").size().reindex(g.index).fillna(0).astype(int)
g["lq"] = (g.n_mhm/tot_mhm)/(g.n_mtl/tot_mtl)

mots = ["itinér","cohabit","seringue","campement","occupation","toxic","drogue",
        "mendic","rassemblement","social","hébergement","espace clos","squat",
        "santé mentale","précaire","urgence"]
masque = g.index.str.lower().str.contains("|".join(mots), regex=True)
res = g[masque].sort_values("n_mhm", ascending=False)
res.round(2).to_csv(OUT / "inventaire_social.csv")
print(res[["n_mhm","n_mtl","lq"]].round(2).to_string())
print("\nTotal MHM de ces libelles:", int(res.n_mhm.sum()))
