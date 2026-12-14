from pathlib import Path
import numpy as np
import pandas as pd

BASE = Path(r"C:\Dev\mhm311")
OUT = BASE / "output"

sig = pd.read_parquet(BASE / "data" / "processed" / "requetes311.parquet",
                      columns=["ACTI_NOM", "ARRONDISSEMENT", "LOC_LAT", "LOC_LONG"])
sig = sig[sig["ARRONDISSEMENT"].str.contains("Mercier", case=False, na=False)].copy()
sig["lat"] = pd.to_numeric(sig["LOC_LAT"], errors="coerce")
sig["lon"] = pd.to_numeric(sig["LOC_LONG"], errors="coerce")
sig = sig.dropna(subset=["lat", "lon"])

# disque de 80 m autour du point administratif
LAT_P, LON_P = 45.585683, -73.541513
dlat = (sig["lat"] - LAT_P) * 111_320
dlon = (sig["lon"] - LON_P) * 111_320 * np.cos(np.radians(45.5))
dist = np.sqrt(dlat**2 + dlon**2)
masque = dist > 80
print(f"Retire du disque administratif: {int((~masque).sum()):,}")
sig = sig[masque].reset_index(drop=True)
print(f"Conserve: {len(sig):,}")
sig.to_parquet(OUT / "signalements_propres.parquet", index=False)
