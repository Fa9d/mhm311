import json
import urllib.request
import duckdb
import numpy as np
import pandas as pd
import folium
import branca.colormap as bcm
from pathlib import Path

CSV = Path(r"C:\Projets\MHM_311\donnees\requetes_311.csv").as_posix()
SORTIE = Path(r"C:\Projets\MHM_311\04_livrables\maquette_observatoire")
SORTIE.mkdir(parents=True, exist_ok=True)
GEOJSON = Path(r"C:\Projets\MHM_311\donnees\limites_arrondissements.geojson")
URL_LIMITES = ("https://donnees.montreal.ca/dataset/9797a946-9da8-41ec-8815-f6b276dec7e9/"
               "resource/e18bfd07-edc8-4ce8-8a5a-3b617662a794/download/"
               "limites-administratives-agglomeration.geojson")
URL_TUILES = ("https://server.arcgisonline.com/arcgis/rest/services/canvas/"
              "world_light_gray_base/mapserver/tile/{z}/{y}/{x}")

if not GEOJSON.exists():
    req = urllib.request.Request(URL_LIMITES, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        GEOJSON.write_bytes(r.read())
    print("Limites téléchargées.")

with open(GEOJSON, encoding="utf-8") as f:
    limites = json.load(f)

champs = list(limites["features"][0]["properties"].keys())
print("Champs des limites :", champs)

def champ_contenant(texte):
    for c in champs:
        for ft in limites["features"]:
            v = ft["properties"].get(c)
            if isinstance(v, str) and texte in v.lower():
                return c
    return None

champ_nom = champ_contenant("mercier")
champ_type = champ_contenant("arrondissement")

if champ_type:
    limites["features"] = [
        ft for ft in limites["features"]
        if "arrondissement" in str(ft["properties"].get(champ_type, "")).lower()
    ]
else:
    print("Attention : champ de type introuvable, toutes les limites sont tracées.")
print("Polygones tracés :", len(limites["features"]))

CATEGORIES = ["Itinérance et cohabitation sociale", "Seringue", "SRRR",
              "Occupation du domaine public"]
liste_sql = ", ".join("'" + c.replace("'", "''") + "'" for c in CATEGORIES)

con = duckdb.connect()
df = con.execute(f"""
SELECT ACTI_NOM AS categorie,
       TRY_CAST(REPLACE(CAST(LOC_LAT AS VARCHAR), ',', '.') AS DOUBLE) AS lat,
       TRY_CAST(REPLACE(CAST(LOC_LONG AS VARCHAR), ',', '.') AS DOUBLE) AS lon
FROM read_csv_auto('{CSV}', all_varchar=true)
WHERE UPPER(ARRONDISSEMENT) LIKE '%MERCIER%'
  AND ACTI_NOM IN ({liste_sql})
""").fetchdf()

print("Lignes avant filtre :", len(df))
df = df[df.lat.between(45.4, 45.7) & df.lon.between(-74.0, -73.4)]
print("Lignes valides :", len(df))

df["cell_lat"] = (df.lat / 0.0023).round() * 0.0023
df["cell_lon"] = (df.lon / 0.0032).round() * 0.0032

def agreger(data):
    g = data.groupby(["cell_lat", "cell_lon"]).size().reset_index(name="n")
    moy, ecart = g.n.mean(), g.n.std(ddof=0)
    g["moyenne"] = moy
    g["z"] = (g.n - moy) / ecart if ecart > 0 else 0.0
    return g.sort_values("n", ascending=False).reset_index(drop=True)

couches = {"Toutes catégories": agreger(df)}
for c in CATEGORIES:
    couches[c] = agreger(df[df.categorie == c])

export = []
for nom, g in couches.items():
    t = g.copy()
    t.insert(0, "couche", nom)
    export.append(t)
pd.concat(export).to_csv(SORTIE / "zones_prioritaires_mhm.csv",
                         index=False, encoding="utf-8-sig")

m = folium.Map(location=[45.55, -73.70], zoom_start=11, max_zoom=16, tiles=None)

folium.TileLayer(tiles=URL_TUILES, attr="Tiles © Esri", name="Fond",
                 max_zoom=16, control=False).add_to(m)

def style(ft):
    est_mhm = champ_nom and "mercier" in str(ft["properties"].get(champ_nom, "")).lower()
    return {"fillOpacity": 0,
            "color": "#1f3a93" if est_mhm else "#777777",
            "weight": 3 if est_mhm else 1}

folium.GeoJson(
    limites, name="Arrondissements", style_function=style,
    tooltip=folium.GeoJsonTooltip(fields=[champ_nom]) if champ_nom else None,
).add_to(m)

palette = bcm.LinearColormap(["green", "yellow", "red"], vmin=-2, vmax=2)

noms_groupes = []
for i, (nom, g) in enumerate(couches.items()):
    groupe = folium.FeatureGroup(name=nom, show=(i == 0))
    for _, r in g.iterrows():
        z = float(np.clip(r.z, -2, 2))
        folium.CircleMarker(
            location=[r.cell_lat, r.cell_lon],
            radius=3 + 2.2 * np.sqrt(r.n),
            color="black",
            weight=0.5,
            fill=True,
            fill_color=palette(z),
            fill_opacity=0.65,
            tooltip=(f"{nom}<br>{int(r.n)} demandes "
                     f"(moy. {r.moyenne:.1f})<br>écart : {r.z:+.2f}"),
        ).add_to(groupe)
    groupe.add_to(m)
    noms_groupes.append(groupe.get_name())

options = []
for i, (nom, g) in enumerate(couches.items()):
    coche = " checked" if i == 0 else ""
    options.append(
        f'<label class="opt"><input type="radio" name="couche" value="{i}"{coche}>'
        f'<span class="nom">{nom}</span>'
        f'<span class="stat">{int(g.n.sum()):,} demandes · {len(g)} cellules · '
        f'moy. {g.n.mean():.1f}/cellule</span></label>'.replace(",", " ")
    )

CSS = """
<style>
:root { --pw: max(24vw, 270px); }
html, body { margin: 0; height: 100%; overflow: hidden; }
.folium-map {
    position: absolute !important; top: 0; left: 0;
    width: calc(100vw - var(--pw)) !important; height: 100vh !important;
}
#panneau {
    position: absolute; top: 0; right: 0; width: var(--pw); height: 100vh;
    box-sizing: border-box; overflow-y: auto; background: #f4f6f9;
    border-left: 1px solid #c9d1dc; z-index: 1000;
    font-family: "Segoe UI", system-ui, Arial, sans-serif; font-size: 12px; color: #1d2733;
}
#panneau header {
    background: linear-gradient(135deg, #1f3a93, #2e6bc6); color: #fff; padding: 14px 16px;
}
#panneau header h1 { font-size: 15px; margin: 0 0 3px 0; font-weight: 600; }
#panneau header span { font-size: 11px; opacity: 0.85; }
#panneau section {
    background: #fff; margin: 10px; padding: 10px 12px;
    border-radius: 8px; box-shadow: 0 1px 3px rgba(0,0,0,0.12);
}
#panneau h2 {
    font-size: 11px; text-transform: uppercase; letter-spacing: 0.05em;
    color: #5b6b7e; margin: 0 0 8px 0; font-weight: 600;
}
.opt {
    display: block; padding: 7px 9px; margin-bottom: 6px; cursor: pointer;
    border: 1px solid #d5dce6; border-radius: 6px; background: #fafbfc;
}
.opt:hover { border-color: #2e6bc6; }
.opt input { display: none; }
.opt .nom { display: block; font-weight: 600; font-size: 12px; }
.opt .stat { display: block; font-size: 10.5px; color: #5b6b7e; margin-top: 1px; }
.opt.actif { border-color: #1f3a93; background: #e8efff; box-shadow: inset 3px 0 0 #1f3a93; }
.degrade { height: 12px; border-radius: 6px; border: 1px solid #9aa5b3;
           background: linear-gradient(to right, green, yellow, red); }
.reperes { display: flex; justify-content: space-between; margin-top: 3px; font-size: 10.5px; }
.reperes.petit { color: #5b6b7e; }
#panneau p { margin: 5px 0; line-height: 1.4; font-size: 11px; }
.avert { color: #7a4b00; background: #fff4e0; border-radius: 6px; padding: 6px 8px; }
.leaflet-tooltip { font-size: 11px; }
</style>
"""

HTML = f"""
<div id="panneau">
  <header><h1>Signaux 311 – Mercier–Hochelaga-Maisonneuve</h1>
  <span>Cellules d'environ 250 m</span></header>
  <section><h2>Couche affichée</h2>{''.join(options)}</section>
  <section><h2>Écart à la moyenne</h2>
    <div class="degrade"></div>
    <div class="reperes"><span>-2</span><span>0</span><span>+2</span></div>
    <div class="reperes petit"><span>sous la moyenne</span><span>moyenne</span><span>au-dessus</span></div>
  </section>
  <section><h2>Lecture</h2>
    <p><b>Taille</b> : nombre de demandes dans la cellule.</p>
    <p><b>Couleur</b> : écart à la moyenne de la couche choisie.</p>
    <p class="avert">Ces données reflètent les demandes citoyennes au 311, pas la prévalence des problèmes sociaux.</p>
  </section>
</div>
"""

JS = """
<script>
window.addEventListener("load", function () {
  var carte = window["__CARTE__"];
  var noms = __GROUPES__;
  var groupes = noms.map(function (n) { return window[n]; });
  carte.invalidateSize();
  carte.fitBounds([[45.40, -74.03], [45.72, -73.47]]);
  var radios = document.querySelectorAll('input[name="couche"]');
  function maj() {
    radios.forEach(function (r) {
      var i = parseInt(r.value);
      r.parentElement.classList.toggle("actif", r.checked);
      if (r.checked) { if (!carte.hasLayer(groupes[i])) carte.addLayer(groupes[i]); }
      else { if (carte.hasLayer(groupes[i])) carte.removeLayer(groupes[i]); }
    });
  }
  radios.forEach(function (r) { r.addEventListener("change", maj); });
  maj();
});
</script>
""".replace("__CARTE__", m.get_name()).replace("__GROUPES__", json.dumps(noms_groupes))

m.get_root().html.add_child(folium.Element(CSS + HTML + JS))
m.fit_bounds([[45.40, -74.03], [45.72, -73.47]])
m.save(str(SORTIE / "carte_zones_prioritaires_mhm.html"))

print("Carte HTML créée.")
print(couches["Toutes catégories"].head(10)[["cell_lat", "cell_lon", "n", "z"]])