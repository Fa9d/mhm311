import duckdb

con = duckdb.connect()

resultat = con.sql("""
SELECT
    COUNT(*) AS lignes,
    MIN(DDS_DATE_CREATION) AS premiere,
    MAX(DDS_DATE_CREATION) AS derniere
FROM read_csv_auto(
    'C:/Projets/MHM_311/donnees/requetes_311.csv',
    all_varchar = true
)
WHERE UPPER(ARRONDISSEMENT) LIKE '%MERCIER%'
""").df()

print(resultat.to_string(index=False))
