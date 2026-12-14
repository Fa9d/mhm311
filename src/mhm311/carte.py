import json
from pathlib import Path
import pandas as pd

BASE = Path(r"C:\Dev\mhm311")
DEST = BASE / "data" / "externe"
OUT = BASE / "output"

da = pd.read_csv(OUT / "mhm_carte_da.csv")
lim = json.loads((DEST / "limites_agglomeration.geojson").read_text(encoding="utf-8"))
mhm = next(f for f in lim["features"]
           if f["properties"].get("NOM") == "Mercier-Hochelaga-Maisonneuve")

lignes = [[round(r.lat, 6), round(r.lon, 6), int(r.population),
           int(r.signalements), int(r.taux_1000), float(r.indice),
           int(r.classe), int(r.social)]
          for r in da.itertuples()]
data_json = json.dumps(lignes, separators=(",", ":"))
lim_json = json.dumps({"type": "Feature", "geometry": mhm["geometry"]}, separators=(",", ":"))

html = """<!DOCTYPE html>
<html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>MHM - Signalements 311</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<style>
body{margin:0;background:#101418;font-family:system-ui,sans-serif;color:#e6e6e6}
#map{height:100vh}
.panneau{position:absolute;top:14px;right:14px;z-index:1000;background:#1a2027;
 border:1px solid #2c3640;border-radius:10px;padding:14px 16px;width:230px;font-size:13px}
.panneau h3{margin:0 0 10px;font-size:13px;letter-spacing:.04em;text-transform:uppercase;color:#8fa3b5}
.panneau label{display:flex;gap:8px;align-items:center;margin:7px 0;cursor:pointer}
.legende{margin-top:12px;border-top:1px solid #2c3640;padding-top:10px;font-size:11px;color:#8fa3b5}
.pastille{width:14px;height:14px;border-radius:50%;display:inline-block;margin-right:6px}
</style></head>
<body><div id="map"></div>
<div class="panneau">
<h3>Couches</h3>
<label><input type="checkbox" id="c_taux" checked> Taux par aire</label>
<label><input type="checkbox" id="c_chaleur"> Chaleur</label>
<label><input type="checkbox" id="c_social"> Cohabitation sociale</label>
<label><input type="checkbox" id="c_limite" checked> Limite MHM</label>
<div class="legende">
<div><span class="pastille" style="background:#00FF00"></span>1 - sous la mediane</div>
<div><span class="pastille" style="background:#FFFF00"></span>3 - mediane</div>
<div><span class="pastille" style="background:#FF0000"></span>5 - tres au-dessus</div>
</div></div>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script src="https://unpkg.com/leaflet.heat@0.2.0/dist/leaflet-heat.js"></script>
<script>
const DATA = __DATA__;
const LIMITE = __LIMITE__;
const COULEURS = {1:"#00FF00",2:"#B7FF00",3:"#FFFF00",4:"#FF8000",5:"#FF0000"};

const map = L.map("map",{zoomControl:false,preferCanvas:true}).setView([45.565,-73.545],13);
L.control.zoom({position:"bottomright"}).addTo(map);
L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}",
 {attribution:"Esri, HERE, Garmin, OpenStreetMap",maxZoom:16}).addTo(map);

const maxSig = Math.max(...DATA.map(d=>d[3]));
const cercles = L.layerGroup();
DATA.forEach(d=>{
  const r = 3 + 15*Math.sqrt(d[3]/maxSig);
  L.circleMarker([d[0],d[1]],{radius:r,color:COULEURS[d[6]],weight:1,
    fillColor:COULEURS[d[6]],fillOpacity:0.55})
   .bindPopup(`<b>${d[3].toLocaleString("fr")} signalements</b><br>
     Population: ${d[2].toLocaleString("fr")}<br>
     Taux: ${d[4].toLocaleString("fr")} pour 1000<br>
     Indice: ${d[5].toFixed(1)}x la mediane<br>
     Cohabitation sociale: ${d[7]}`)
   .addTo(cercles);
});

const chaleur = L.layerGroup();
const maxTaux = Math.max(...DATA.map(d=>d[4]));
const points = [];
DATA.forEach(d=>{ const n = Math.min(12,1+Math.round(11*d[4]/maxTaux));
  for(let i=0;i<n;i++) points.push([d[0],d[1],d[4]/maxTaux]); });
L.heatLayer(points,{radius:26,blur:20,maxZoom:15,
  gradient:{0.2:"#00FF00",0.5:"#FFFF00",0.8:"#FF8000",1:"#FF0000"}}).addTo(chaleur);

const social = L.layerGroup();
DATA.filter(d=>d[7]>0).forEach(d=>{
  L.circleMarker([d[0],d[1]],{radius:2+5*Math.sqrt(d[7]),
    color:"#FF0000",weight:1,fillColor:"#FF0000",fillOpacity:0.4})
   .bindPopup(`${d[7]} signalements de cohabitation sociale`)
   .addTo(social);
});

const limite = L.geoJSON(LIMITE,{style:{color:"#8fa3b5",weight:2,fill:false,dashArray:"6 4"}}).addTo(map);

cercles.addTo(map);
document.getElementById("c_taux").onchange=e=>e.target.checked?cercles.addTo(map):map.removeLayer(cercles);
document.getElementById("c_chaleur").onchange=e=>e.target.checked?chaleur.addTo(map):map.removeLayer(chaleur);
document.getElementById("c_social").onchange=e=>e.target.checked?social.addTo(map):map.removeLayer(social);
document.getElementById("c_limite").onchange=e=>e.target.checked?limite.addTo(map):map.removeLayer(limite);
</script></body></html>"""

html = html.replace("__DATA__", data_json).replace("__LIMITE__", lim_json)
(OUT / "carte_mhm.html").write_text(html, encoding="utf-8")
print("Carte ecrite:", OUT / "carte_mhm.html")
