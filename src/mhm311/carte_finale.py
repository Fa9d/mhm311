from pathlib import Path
import json
import numpy as np
import pandas as pd

BASE = Path(r"C:\Dev\mhm311")
DEST = BASE / "data" / "externe"
OUT = BASE / "output"

sig = pd.read_parquet(OUT / "signalements_classes.parquet")
FAM = ["collecte","salubrite","voirie","arbres","eau","deneigement",
       "parcs","eclairage","administration","logement","domaine_public","cohabitation"]
SOCIAL = ["Itinérance et cohabitation sociale","SRRR","Seringue","Développement social"]

T = 250
LAT0, LON0 = 45.55, -73.55
dy = T / 111_320
dx = T / (111_320 * np.cos(np.radians(45.5)))
sig["iy"] = ((sig["lat"] - LAT0) / dy).astype(int)
sig["ix"] = ((sig["lon"] - LON0) / dx).astype(int)
sig["clat"] = (LAT0 + (sig["iy"] + 0.5) * dy).round(5)
sig["clon"] = (LON0 + (sig["ix"] + 0.5) * dx).round(5)
sig["social"] = sig["ACTI_NOM"].isin(SOCIAL).astype(int)

g = sig.groupby(["clat","clon"]).agg(
    total=("famille","size"),
    social=("social","sum"),
    **{f: ("famille", lambda s, f=f: int((s == f).sum())) for f in FAM}
).reset_index()
g["densite"] = (g["total"] / (T/1000)**2).round(0)
g.to_csv(OUT / "grille_250_familles.csv", index=False)
print(f"{len(g)} cellules, max {int(g['total'].max())}")

cols = ["clat","clon","total","densite","social"] + FAM
cells = g[cols].round(5).values.tolist()

def _dans(pt, geom):
    polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
    x, y = pt
    for poly in polys:
        for anneau in poly:
            dedans = False
            j = len(anneau) - 1
            for i in range(len(anneau)):
                xi, yi = anneau[i][0], anneau[i][1]
                xj, yj = anneau[j][0], anneau[j][1]
                if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
                    dedans = not dedans
                j = i
            if dedans:
                return True
    return False

avant = len(cells)
cells = [c for c in cells if _dans((c[1], c[0]), mhm["geometry"])]
print(f"Cellules: {avant} -> {len(cells)} dans MHM")

cells_json = json.dumps(cells, separators=(",", ":"))

da = pd.read_csv(OUT / "mhm_carte_da.csv")
da["classe"] = pd.qcut(da["taux_1000"], 3, labels=[1, 2, 3]).astype(int)
da = da[[_dans((r.lon, r.lat), mhm["geometry"]) for r in da.itertuples()]]
print("Aires dans MHM:", len(da))
da_json = json.dumps(da[["lat","lon","population","signalements",
                         "taux_1000","indice","classe","social"]]
                     .round(3).values.tolist(), separators=(",", ":"))

lim = json.loads((DEST / "limites_agglomeration.geojson").read_text(encoding="utf-8"))
mhm = next(f for f in lim["features"] if f["properties"].get("NOM") == "Mercier-Hochelaga-Maisonneuve")
lim_json = json.dumps(mhm["geometry"], separators=(",", ":"))

html = """<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MHM - Observatoire 311</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<style>
body{margin:0;background:#0f1419;font-family:system-ui,sans-serif;color:#e6edf3}
#map{height:100vh}
.panneau{position:absolute;top:14px;right:14px;z-index:1000;background:#161d26;
 border:1px solid #2a3542;border-radius:12px;padding:14px 16px;width:250px;
 font-size:12.5px;max-height:88vh;overflow:auto}
.panneau h3{margin:14px 0 8px;font-size:11px;letter-spacing:.08em;
 text-transform:uppercase;color:#7f93a8}
.panneau h3:first-child{margin-top:0}
.panneau label{display:flex;gap:7px;align-items:center;margin:5px 0;cursor:pointer}
.sw{width:11px;height:11px;border-radius:3px;flex:none}
</style></head><body><div id="map"></div>
<div class="panneau">
<h3>Maillages</h3>
<label><input type="checkbox" id="l_den" checked><span class="sw" style="background:#ff6b6b"></span>Densite 250 m</label>
<label><input type="checkbox" id="l_da"><span class="sw" style="background:#00d1b2"></span>Taux par aire</label>
<label><input type="checkbox" id="l_soc" checked><span class="sw" style="background:#ff2d55"></span>Cohabitation elargie</label>
<h3>Themes (250 m)</h3>
<div id="themes"></div>
</div>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
const CELLS=__CELLS__, DA=__DA__, LIM=__LIM__, FAM=__FAM__;
const COL={collecte:"#4dabf7",salubrite:"#ffd43b",voirie:"#ff922b",arbres:"#51cf66",
 eau:"#22b8cf",deneigement:"#a5d8ff",parcs:"#94d82d",eclairage:"#f783ac",
 administration:"#adb5bd",logement:"#e599f7",domaine_public:"#ced4da",cohabitation:"#ff2d55"};
const map=L.map("map",{preferCanvas:true,zoomControl:false}).setView([45.555,-73.545],13);
L.control.zoom({position:"bottomright"}).addTo(map);
L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/World_Dark_Gray_Base/MapServer/tile/{z}/{y}/{x}",
 {attribution:"Esri",maxZoom:16}).addTo(map);
L.geoJSON(LIM,{style:{color:"#5c6f85",weight:2,fill:false,dashArray:"7 5"}}).addTo(map);

const maxT=Math.max(...CELLS.map(c=>c[2]));
const den=L.layerGroup();
CELLS.forEach(c=>{const r=2+13*Math.sqrt(c[2]/maxT);
 L.circleMarker([c[0],c[1]],{radius:r,color:"#ff6b6b",weight:1,fillColor:"#ff6b6b",
  fillOpacity:.35}).bindPopup(`<b>${c[2]} signalements</b><br>${Math.round(c[3]).toLocaleString("fr")} / km2<br>Cohabitation elargie: ${c[4]}`).addTo(den);});
const soc=L.layerGroup();
CELLS.filter(c=>c[4]>0).forEach(c=>{const r=3+6*Math.sqrt(c[4]);
 L.circleMarker([c[0],c[1]],{radius:r,color:"#ff2d55",weight:1.5,fillColor:"#ff2d55",
  fillOpacity:.5}).bindPopup(`<b>${c[4]} signalements sociaux</b><br>${c[2]} au total`).addTo(soc);});
const dal=L.layerGroup();
const maxDA=Math.max(...DA.map(d=>d[4]));
const CL={1:"#00FF00",2:"#FFFF00",3:"#FF0000"};
DA.forEach(d=>{const r=3+12*Math.sqrt(d[3]/Math.max(...DA.map(x=>x[3])));
 L.circleMarker([d[0],d[1]],{radius:r,color:CL[d[6]],weight:1,fillColor:CL[d[6]],fillOpacity:.45})
 .bindPopup(`<b>${d[3]} signalements</b><br>Pop. ${d[2]}<br>Taux ${Math.round(d[4])}/1000<br>Indice ${d[5].toFixed(1)}x`).addTo(dal);});

den.addTo(map); soc.addTo(map);
const famLayers={};
FAM.forEach(f=>{famLayers[f]=L.layerGroup();});
CELLS.forEach(c=>{FAM.forEach((f,i)=>{const n=c[5+i]; if(n>0){
  const r=2+9*Math.sqrt(n/Math.max(...CELLS.map(x=>x[5+i])));
  L.circleMarker([c[0],c[1]],{radius:r,color:COL[f],weight:1,fillColor:COL[f],fillOpacity:.45})
   .bindPopup(`<b>${n} - ${f}</b>`).addTo(famLayers[f]);}});});

const box=document.getElementById("themes");
FAM.forEach(f=>{const l=document.createElement("label");
 l.innerHTML=`<input type="checkbox" data-f="${f}"><span class="sw" style="background:${COL[f]}"></span>${f}`;
 box.appendChild(l);});
box.addEventListener("change",e=>{const f=e.target.dataset.f;
 if(!f)return; e.target.checked?famLayers[f].addTo(map):map.removeLayer(famLayers[f]);});

document.getElementById("l_den").onchange=e=>e.target.checked?den.addTo(map):map.removeLayer(den);
document.getElementById("l_da").onchange=e=>e.target.checked?dal.addTo(map):map.removeLayer(dal);
document.getElementById("l_soc").onchange=e=>e.target.checked?soc.addTo(map):map.removeLayer(soc);
</script></body></html>"""

html = (html.replace("__CELLS__", cells_json).replace("__DA__", da_json)
            .replace("__LIM__", lim_json).replace("__FAM__", json.dumps(FAM)))
(OUT / "carte_v3.html").write_text(html, encoding="utf-8")
print("Carte:", OUT / "carte_v3.html")
