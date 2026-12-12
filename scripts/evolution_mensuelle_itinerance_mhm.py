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
    strftime(CAST(DDS_DATE_CREATION AS DATE), '%Y-%m') AS mois,
    ACTI_NOM AS categorie,
    COUNT(*) AS total_demandes,
    SUM(CASE WHEN NATURE = 'Requête' THEN 1 ELSE 0 END) AS requetes,
    SUM(CASE WHEN NATURE = 'Plainte' THEN 1 ELSE 0 END) AS plaintes,
    SUM(CASE WHEN NATURE = 'Commentaire' THEN 1 ELSE 0 END) AS commentaires
FROM read_csv_auto('{csv}')
WHERE (UPPER(ARRONDISSEMENT) LIKE '%MERCIER%'
       OR UPPER(ARRONDISSEMENT_GEO) LIKE '%MERCIER%')
  AND ({conditions})
GROUP BY mois, ACTI_NOM
ORDER BY mois, total_demandes DESC
"""

resultat = con.execute(requete).fetchdf()

fichier_resultat = OUT / "evolution_mensuelle_itinerance_mhm.csv"

resultat.to_csv(
    fichier_resultat,
    index=False,
    encoding="utf-8-sig"
)

print("Évolution mensuelle terminée.")
print(f"Fichier créé : {fichier_resultat}")
print(resultat.tail(40))