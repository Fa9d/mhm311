import pandas as pd
from pathlib import Path

OUT = Path(r"C:\Dev\mhm311\output")
df = pd.read_parquet(r"C:\Dev\mhm311\data\processed\requetes311.parquet",
                     columns=["ACTI_NOM","ARRONDISSEMENT"])

df["ACTI_NOM"] = df.ACTI_NOM.fillna("(non classe)")
mhm = df.ARRONDISSEMENT.fillna("").str.contains("Mercier", case=False)

tot_mtl = len(df)
tot_mhm = int(mhm.sum())

g = df.groupby("ACTI_NOM").size().rename("n_mtl").to_frame()
g["n_mhm"] = df[mhm].groupby("ACTI_NOM").size().reindex(g.index).fillna(0).astype(int)

g["part_mtl"] = g.n_mtl / tot_mtl * 100
g["part_mhm"] = g.n_mhm / tot_mhm * 100
g["lq"] = (g.n_mhm / tot_mhm) / (g.n_mtl / tot_mtl)

g = g.sort_values("n_mhm", ascending=False)
g.round(2).to_csv(OUT / "inventaire_activites.csv")

print(f"Montreal: {tot_mtl:,} signalements | MHM: {tot_mhm:,} ({tot_mhm/tot_mtl*100:.2f} %)")
print(f"Libelles distincts: {len(g)}\n")

print("=== 25 categories les plus frequentes a MHM ===")
print(g.head(25)[["n_mhm","part_mhm","n_mtl","lq"]].to_string())

print("\n=== Surrepresentation (LQ), minimum 100 cas a MHM ===")
haut = g[(g.n_mhm >= 100)].sort_values("lq", ascending=False)
print(haut.head(20)[["n_mhm","part_mhm","part_mtl","lq"]].round(2).to_string())
