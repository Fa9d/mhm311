from pathlib import Path
import duckdb

OUT = Path(r"C:\Dev\mhm311\output")
MHM = (OUT / "mhm.parquet").as_posix()
con = duckdb.connect()

for col in ["acti_nom", "type_lieu_interv", "nature"]:
    df = con.execute(f"""
        select '{col}' as champ, {col} as valeur, count(*) n
        from '{MHM}'
        where {col} ilike '%itin%' or {col} ilike '%cohabit%' or {col} ilike '%marginal%'
        group by 1,2 order by 3 desc limit 15
    """).df()
    if len(df):
        print(df.to_string(index=False))
        print()
