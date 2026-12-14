from pathlib import Path
import os
import numpy as np
import duckdb
import folium
from folium.plugins import HeatMap
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm
from branca.element import Element

OUT = Path(r"C:\Dev\mhm311\output")
CLASSE = (OUT / "classe.parquet").as_posix()
CLE = os.environ["CARTO_KEY"]

# Palette exacte cartostat : vert pur -> jaune pur -> rouge pur
CMAP = LinearSegmentedColormap.from_list("cartostat", ["#00FF00", "#FFFF00", "#FF0000"])
GRADIENT_HEAT = {0.0: "#00FF00", 0.5: "#FFFF00", 1.0: "#FF0000"}

con = duckdb.connect()
df = con.execute(f"""
    select try_cast(loc_lat as double) lat, try_cast(loc_long as double) lon
    from '{CLASSE}' where groupe='cohabitation_sociale'
      and try_cast(loc_lat as double) between 45.4 and 45.7
      and try_cast(loc_long as double) between -73.7 and -73.4
""").df()

carte = folium.Map(location=[45.553, -73.545], zoom_start=13, tiles=None)
folium.TileLayer(
    tiles=f"https://basemaps.cartocdn.com/rastertiles/dark_all/{{z}}/{{x}}/{{y}}.png?key={CLE}",
    attr="Carto", name="Fond sombre"
).add_to(carte)

def hexc(v):
    r, g, b, _ = CMAP(v)
    return "#{:02x}{:02x}{:02x}".format(int(r*255), int(g*255), int(b*255))

for deg, label in [(0.0025, "250 m"), (0.005, "500 m"), (0.010, "1000 m")]:
    g = df.assign(gy=(df.lat/deg).astype(int), gx=(df.lon/deg).astype(int))
    agg = (g.groupby(["gy", "gx"])
             .agg(n=("lat", "size"), lat=("lat", "mean"), lon=("lon", "mean"))
             .reset_index())
    pivot = float(np.median(agg.n))
    norm = TwoSlopeNorm(vmin=max(1, agg.n.min()), vcenter=pivot, vmax=agg.n.max())
    nmax = float(agg.n.max())

    fg = folium.FeatureGroup(name=f"Cercles {label}", show=(deg == 0.005))
    for _, r in agg.iterrows():
        couleur = hexc(norm(r.n))
        rayon = 4 + 26 * (r.n / nmax) ** 0.5
        folium.CircleMarker(
            location=[r.lat, r.lon], radius=rayon,
            color=couleur, weight=1, fill=True,
            fill_color=couleur, fill_opacity=0.75,
            tooltip=f"{int(r.n)} signalements",
        ).add_to(fg)
    fg.add_to(carte)

fg_heat = folium.FeatureGroup(name="Chaleur lissee", show=False)
HeatMap(df[["lat", "lon"]].values.tolist(),
        radius=16, blur=20, min_opacity=0.4,
        gradient=GRADIENT_HEAT).add_to(fg_heat)
fg_heat.add_to(carte)

folium.LayerControl(collapsed=False, position="topright").add_to(carte)

carte.get_root().header.add_child(Element("""
<style>
.leaflet-control-layers{background:rgba(20,20,24,.9)!important;color:#eee!important;
  border-radius:10px!important;padding:10px 14px!important;font-size:13px!important;
  box-shadow:0 4px 18px rgba(0,0,0,.6)!important;max-height:80vh;overflow-y:auto;}
.leaflet-control-layers label{color:#eee!important;}
#legende{position:fixed;bottom:22px;left:22px;z-index:9999;
  background:rgba(20,20,24,.9);color:#eee;padding:12px 14px;border-radius:10px;
  font-family:sans-serif;font-size:12px;box-shadow:0 4px 18px rgba(0,0,0,.6);}
#legende .bar{height:12px;width:180px;border-radius:6px;margin:6px 0;
  background:linear-gradient(90deg,#00FF00,#FFFF00,#FF0000);}
#legende .ax{display:flex;justify-content:space-between;width:180px;}
</style>
"""))

carte.get_root().html.add_child(Element("""
<div id="legende">
  <b>Cohabitation sociale</b><br>
  Taille = nombre de signalements<br>
  Couleur = ecart au pivot<br>
  <div class="bar"></div>
  <div class="ax"><span>faible</span><span>pivot</span><span>fort</span></div>
</div>
"""))

carte.save(str(OUT / "observatoire_cohabitation.html"))
print("Carte :", OUT / "observatoire_cohabitation.html")
