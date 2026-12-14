import time
from pathlib import Path

import duckdb

P = Path(r"C:\Dev\mhm311\data\processed\requetes311.parquet")
con = duckdb.connect()

t = time.time()
n = con.execute(f"select count(*) from '{P.as_posix()}'").fetchone()[0]
print(f"{n:,} lignes en {time.time() - t:.2f}s")

print("\nColonnes:")
df = con.execute(f"describe select * from '{P.as_posix()}'").df()
print(df[["column_name", "column_type"]].to_string(index=False))

print("\nMHM:")
q = f"""
    select arrondissement, count(*) as n
    from '{P.as_posix()}'
    where arrondissement ilike '%mercier%'
    group by 1 order by 2 desc
"""
print(con.execute(q).df().to_string(index=False))
