from pathlib import Path
import os
import duckdb
import folium
from folium.plugins import HeatMap

OUT = Path(r"C:\Dev\mhm311\output")
CLASSE = (OUT / "classe.parquet").as_posix()
CLE = os.environ["CARTO_KEY"]

con = duckdb.connect()
df = con.execute(f"""
    select try_cast(loc_lat as double) lat, try_cast(loc_long as double) lon
    from '{CLASSE}'
    where groupe='cohabitation_sociale'
      and try_cast(loc_lat as double) between 45.4 and 45.7
      and try_cast(loc_long as double) between -73.7 and -73.4
""").df()
print(f"{len(df):,} points geolocalises")

carte = folium.Map(
    location=[45.55, -73.54], zoom_start=13,
    tiles=f"https://basemaps.cartocdn.com/rastertiles/voyager/{{z}}/{{x}}/{{y}}.png?key={CLE}",
    attr="Carto",
)
HeatMap(df[["lat", "lon"]].values.tolist(), radius=11, blur=16).add_to(carte)
carte.save(str(OUT / "carte_cohabitation.html"))
print("Carte :", OUT / "carte_cohabitation.html")
