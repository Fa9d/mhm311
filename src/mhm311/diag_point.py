from pathlib import Path
import pandas as pd

BASE = Path(r"C:\Dev\mhm311")
sig = pd.read_parquet(BASE / "data" / "processed" / "requetes311.parquet",
                      columns=["ACTI_NOM", "ARRONDISSEMENT", "LOC_LAT", "LOC_LONG",
                               "DDS_DATE_CREATION"])
sig = sig[sig["ARRONDISSEMENT"].str.contains("Mercier", case=False, na=False)]
sig["lat"] = pd.to_numeric(sig["LOC_LAT"], errors="coerce")
sig["lon"] = pd.to_numeric(sig["LOC_LONG"], errors="coerce")

proche = sig[(sig["lat"].sub(45.585683).abs() < 0.0005) &
             (sig["lon"].add(73.541513).abs() < 0.0005)]
print(f"{len(proche):,} requetes dans un rayon d'environ 50 m")
print(proche["ACTI_NOM"].value_counts().head(8))
proche["annee"] = pd.to_datetime(proche["DDS_DATE_CREATION"], errors="coerce").dt.year
print(proche["annee"].value_counts().sort_index())
