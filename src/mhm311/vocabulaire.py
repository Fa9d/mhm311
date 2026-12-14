from pathlib import Path
import duckdb

OUT = Path(r"C:\Dev\mhm311\output")
MHM = (OUT / "mhm.parquet").as_posix()
con = duckdb.connect()

df = con.execute(f"""
    select acti_nom, count(*) n
    from '{MHM}'
    group by 1 order by 2 desc
""").df()

print(f"{len(df)} libelles distincts\n")
print(df.to_string(index=False))
df.to_csv(OUT / "vocabulaire_acti.csv", index=False, encoding="utf-8-sig")
