from pathlib import Path
import numpy as np
import pandas as pd

BASE = Path(r"C:\Dev\mhm311")
OUT = BASE / "output"

sig = pd.read_parquet(BASE / "output" / "signalements_propres.parquet",
                      columns=["ACTI_NOM", "ARRONDISSEMENT", "LOC_LAT", "LOC_LONG"])
sig = sig[sig["ARRONDISSEMENT"].str.contains("Mercier", case=False, na=False)].copy()
sig["lat"] = pd.to_numeric(sig["LOC_LAT"], errors="coerce")
sig["lon"] = pd.to_numeric(sig["LOC_LONG"], errors="coerce")
sig = sig.dropna(subset=["lat", "lon"])
compte = sig.groupby(["lat", "lon"])["lat"].transform("size")
sig = sig[compte <= 300]

THEMES = {
    "cohabitation": ["Itinérance et cohabitation sociale"],
    "salubrite": ["Dépôt illégal - Déchets", "Nettoyage du domaine public"],
    "voirie": ["Nid-de-poule", "Pavage - Réparation"],
    "collecte": ["Collecte de déchets", "Collecte des matières recyclables"],
    "deneigement": ["Opération déneigement"],
    "parcs": ["Parc - Divers", "Parc - Propreté"],
}
sig["theme"] = "autre"
for nom, valeurs in THEMES.items():
    sig.loc[sig["ACTI_NOM"].isin(valeurs), "theme"] = nom

LAT0, LON0 = 45.55, -73.55
for taille in (250, 500, 1000):
    dy = taille / 111_320
    dx = taille / (111_320 * np.cos(np.radians(45.5)))
    sig["iy"] = ((sig["lat"] - LAT0) / dy).astype(int)
    sig["ix"] = ((sig["lon"] - LON0) / dx).astype(int)
    sig["clat"] = LAT0 + (sig["iy"] + 0.5) * dy
    sig["clon"] = LON0 + (sig["ix"] + 0.5) * dx
    g = (sig.groupby(["iy", "ix", "clat", "clon", "theme"]).size()
            .unstack(fill_value=0).reset_index())
    g["total"] = g.drop(columns=["iy", "ix", "clat", "clon"]).sum(axis=1)
    g["surface_km2"] = (taille / 1000) ** 2
    g["densite_km2"] = (g["total"] / g["surface_km2"]).round(0)
    g.to_csv(OUT / f"grille_{taille}.csv", index=False)
    print(f"{taille} m: {len(g)} cellules, max {int(g['total'].max())} signalements")
