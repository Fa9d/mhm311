from pathlib import Path

import duckdb

RACINE = Path(r"C:\Dev\mhm311")
P = (RACINE / "data/processed/requetes311.parquet").as_posix()
OUT = RACINE / "output"
OUT.mkdir(exist_ok=True)

con = duckdb.connect()
con.execute(f"""
    create or replace view mhm as
    select * from '{P}' where arrondissement ilike '%mercier%'
""")

# 1. Extraire MHM en Parquet pour aller vite ensuite
con.execute(f"copy (select * from mhm) to '{(OUT / 'mhm.parquet').as_posix()}' (format parquet, compression zstd)")

# 2. Top irritants
con.execute(f"copy (select acti_nom, count(*) n from mhm group by 1 order by 2 desc limit 25) to '{(OUT / 'top_irritants.csv').as_posix()}' (header, delimiter ',')")

# 3. Enjeux sociaux : mots-clés prudents
con.execute("""
    create or replace view social as
    select * from mhm
    where acti_nom ilike '%itiner%'
       or acti_nom ilike '%seringue%'
       or acti_nom ilike '%srrr%'
       or acti_nom ilike '%toxicoman%'
       or acti_nom ilike '%sante mentale%'
       or nature ilike '%itiner%'
""")

con.execute(f"copy (select acti_nom, count(*) n from social group by 1 order by 2 desc) to '{(OUT / 'enjeux_sociaux.csv').as_posix()}' (header, delimiter ',')")

# 4. Evolution mensuelle des enjeux sociaux
con.execute(f"""
    copy (
        select date_trunc('month', try_cast(dds_date_creation as timestamp)) mois,
               count(*) n
        from social
        where try_cast(dds_date_creation as timestamp) is not null
        group by 1 order by 1
    ) to '{(OUT / 'evolution_social.csv').as_posix()}' (header, delimiter ',')
""")

# 5. Statuts
con.execute(f"copy (select dernier_statut, count(*) n from mhm group by 1 order by 2 desc) to '{(OUT / 'statuts.csv').as_posix()}' (header, delimiter ',')")

print("Total MHM      :", con.execute("select count(*) from mhm").fetchone()[0])
print("Enjeux sociaux :", con.execute("select count(*) from social").fetchone()[0])
print("\nTop 10 irritants:")
print(con.execute("select acti_nom, n from read_csv_auto('" + (OUT / 'top_irritants.csv').as_posix() + "') limit 10").df().to_string(index=False))
