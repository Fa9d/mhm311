import duckdb
from pathlib import Path

CSV = Path(r"C:\Projets\MHM_311\donnees\requetes_311.csv")
OUT = Path(r"C:\Projets\MHM_311\03_analyses\itinerance")
OUT.mkdir(parents=True, exist_ok=True)

con = duckdb.connect()
csv = CSV.as_posix()

categories_cibles = [
    "ITINÉRANCE ET COHABITATION SOCIALE",
    "ITINÉRANCE",
    "CAMPEMENT",
    "ABRI DE FORTUNE",
    "SRRR",
    "SANTÉ MENTALE",
    "TOXICOMANIE",
    "DÉPENDANCE",
    "SERINGUE",
    "DROGUE",
    "PROSTITUTION",
    "VIOLENCE",
    "OCCUPATION DU DOMAINE PUBLIC",
    "NETTOYAGE DU DOMAINE PUBLIC",
    "DÉPÔT ILLÉGAL - DÉCHETS"
]

conditions = " OR ".join([
    f"UPPER(COALESCE(ACTI_NOM, '')) LIKE '%{categorie}%'"
    for categorie in categories_cibles
])

requete = f"""
SELECT
    ACTI_NOM AS categorie,
    NATURE,
    DERNIER_STATUT,
    COUNT(*) AS total_demandes,
    MIN(DDS_DATE_CREATION) AS premiere_demande,
    MAX(DDS_DATE_CREATION) AS derniere_demande
FROM read_csv_auto('{csv}')
WHERE (UPPER(ARRONDISSEMENT) LIKE '%MERCIER%'
       OR UPPER(ARRONDISSEMENT_GEO) LIKE '%MERCIER%')
  AND ({conditions})
GROUP BY ACTI_NOM, NATURE, DERNIER_STATUT
ORDER BY total_demandes DESC
"""

resultat = con.execute(requete).fetchdf()

fichier_resultat = OUT / "signaux_itinerance_mhm.csv"

resultat.to_csv(
    fichier_resultat,
    index=False,
    encoding="utf-8-sig"
)

print("Analyse terminée.")
print(f"Fichier créé : {fichier_resultat}")
print(resultat.head(50))