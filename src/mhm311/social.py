from pathlib import Path
import duckdb

OUT = Path(r"C:\Dev\mhm311\output")
MHM = (OUT / "mhm.parquet").as_posix()
con = duckdb.connect()

con.execute(f"""
    create or replace view social as
    select * from '{MHM}'
    where acti_nom ilike '%itinér%'
       or acti_nom ilike '%seringue%'
       or acti_nom ilike '%srrr%'
       or nature ilike '%itinér%'
""")

print(con.execute("""
    select acti_nom, count(*) n
    from social group by 1 order by 2 desc
""").df().to_string(index=False))

print("\nTotal :", con.execute("select count(*) from social").fetchone()[0])
print("Termines :", con.execute("""
    select count(*) from social where dernier_statut ilike '%termin%'
""").fetchone()[0])

con.execute(f"copy (select * from social) to '{(OUT / 'social.parquet').as_posix()}' (format parquet, compression zstd)")
con.execute(f"""
    copy (
        select date_trunc('month', try_cast(dds_date_creation as timestamp)) mois, count(*) n
        from social where try_cast(dds_date_creation as timestamp) is not null
        group by 1 order by 1
    ) to '{(OUT / 'evolution_social.csv').as_posix()}' (header, delimiter ',')
""")
