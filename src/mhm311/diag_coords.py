from pathlib import Path
import pandas as pd

BASE = Path(r"C:\Dev\mhm311")
sig = pd.read_parquet(BASE / "data" / "processed" / "requetes311.parquet",
                      columns=["ACTI_NOM", "ARRONDISSEMENT", "LOC_LAT", "LOC_LONG",
                               "DDS_DATE_CREATION", "DERNIER_STATUT"])
sig = sig[sig["ARRONDISSEMENT"].str.contains("Mercier", case=False, na=False)]
sig["lat"] = pd.to_numeric(sig["LOC_LAT"], errors="coerce")
sig["lon"] = pd.to_numeric(sig["LOC_LONG"], errors="coerce")
sig = sig.dropna(subset=["lat", "lon"])

print("Coordonnees les plus frequentes:")
top = (sig.groupby(["lat", "lon"]).size().sort_values(ascending=False).head(10))
print(top)

print("\nAnnees:")
sig["annee"] = pd.to_datetime(sig["DDS_DATE_CREATION"], errors="coerce").dt.year
print(sig["annee"].value_counts().sort_index())

print("\nTop irritants:")
print(sig["ACTI_NOM"].value_counts().head(10))
