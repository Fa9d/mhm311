from pathlib import Path
import pandas as pd

BASE = Path(r"C:\Dev\mhm311")
OUT = BASE / "output"
sig = pd.read_parquet(OUT / "signalements_propres.parquet")
mapping = pd.read_csv(OUT / "libelles_a_classer.csv", dtype={"famille": "string"})
mapping["famille"] = mapping["famille"].fillna("autre").replace("", "autre")

sig = sig.merge(mapping[["ACTI_NOM", "famille"]], on="ACTI_NOM", how="left")
sig["famille"] = sig["famille"].fillna("autre")

vol = sig["famille"].value_counts()
part = (vol / vol.sum() * 100).round(1)
print("Couverture thematique (volume):",
      f"{(sig['famille'] != 'autre').mean() * 100:.1f} %")
print(pd.DataFrame({"n": vol, "pct": part}).to_string())

sig.to_parquet(OUT / "signalements_classes.parquet", index=False)
print("\nEcrit:", OUT / "signalements_classes.parquet")
