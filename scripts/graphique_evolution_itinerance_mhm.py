import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

ENTREE = Path(r"C:\Projets\MHM_311\03_analyses\itinerance\evolution_mensuelle_itinerance_mhm.csv")
SORTIE = Path(r"C:\Projets\MHM_311\04_livrables\maquette_observatoire")
SORTIE.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(ENTREE, encoding="utf-8-sig")

df["total_demandes"] = pd.to_numeric(df["total_demandes"], errors="coerce")
df["mois"] = pd.to_datetime(df["mois"], format="%Y-%m")

pivot = df.pivot_table(
    index="mois",
    columns="categorie",
    values="total_demandes",
    aggfunc="sum",
    fill_value=0
)

categories_prioritaires = [
    "Dépôt illégal - Déchets",
    "Nettoyage du domaine public",
    "Occupation du domaine public",
    "Itinérance et cohabitation sociale",
    "Seringue",
    "SRRR"
]

colonnes = [c for c in categories_prioritaires if c in pivot.columns]

pivot = pivot[colonnes]

plt.figure(figsize=(14, 7))

for colonne in colonnes:
    plt.plot(pivot.index, pivot[colonne], label=colonne, linewidth=2)

plt.title("Évolution mensuelle des signaux de précarité à Mercier–Hochelaga-Maisonneuve")
plt.xlabel("Mois")
plt.ylabel("Nombre de demandes 311")
plt.legend(loc="upper left", fontsize=9)
plt.grid(True, alpha=0.3)
plt.tight_layout()

fichier_graphique = SORTIE / "evolution_mensuelle_signaux_mhm.png"
plt.savefig(fichier_graphique, dpi=200)

print("Graphique créé.")
print(f"Fichier : {fichier_graphique}")
