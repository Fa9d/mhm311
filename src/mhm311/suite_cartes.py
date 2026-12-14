import json, pandas as pd, numpy as np
from pathlib import Path
import folium

OUT = Path(r"C:\Dev\mhm311\output")
da = pd.read_csv(OUT / "mhm_carte_da.csv")
geo = json.load(open(r"C:\Dev\mhm311\data\externe\limites_agglomeration.geojson", encoding="utf-8"))
feat = next(f for f in geo["features"] if "Mercier" in json.dumps(f["properties"], ensure_ascii=False))

VERT, JAUNE, ROUGE = "#00FF00", "#FFFF00", "#FF0000"
NOYAU = [45.54692, -73.53601]

def tertiles(v):
    q1, q2 = np.nanquantile(v, [1/3, 2/3])
    return lambda x: VERT if x <= q1 else (JAUNE if x <= q2 else ROUGE)

def base(titre):
    m = folium.Map(location=[45.555, -73.535], zoom_start=13,
                   tiles="CartoDB dark_matter", zoom_control=True)
    folium.GeoJson(feat, style_function=lambda f: {"color":"#888888","weight":2,"fill":False}).add_to(m)
    folium.Circle(NOYAU, radius=450, color="#FFFFFF", weight=2, dash_array="6", fill=False,
        tooltip="Noyau prioritaire : av. d Orleans / Ste-Catherine Est").add_to(m)
    folium.Element = None
    html = f"""<div style="position:fixed;top:14px;right:14px;z-index:9999;background:#1a1a1a;
    padding:10px 14px;border-radius:6px;color:#eee;font:14px sans-serif">
    <b>{titre}</b></div>"""
    m.get_root().html.add_child(folium.Element(html))
    return m

def cercles(m, df, val, coul, rmax=11, opac=.55, tip=None):
    vmax = df[val].max() or 1
    for _, r in df.iterrows():
        folium.CircleMarker([r.lat, r.lon], radius=2+ (rmax-2)*np.sqrt(r[val]/vmax),
            color=coul(r[val]) if callable(coul) else coul, fill=True,
            fillColor=coul(r[val]) if callable(coul) else coul, fillOpacity=opac,
            weight=1, tooltip=tip(r) if tip else None).add_to(m)

# 1 volume
m = base("Volume de signalements par aire de diffusion")
cercles(m, da, "signalements", tertiles(da.signalements.fillna(0)))
m.save(OUT / "c1_volume.html")

# 2 indice local
m = base("Indice local : comparaison au voisinage de 800 m")
ci = lambda x: VERT if x < 0.8 else (JAUNE if x <= 1.5 else ROUGE)
d = da.dropna(subset=["indice"])
d2 = d.assign(_v=d.indice)
for _, r in d2.iterrows():
    folium.CircleMarker([r.lat, r.lon], radius=2.5+8*np.sqrt(r.signalements/(da.signalements.max() or 1)),
        color=ci(r.indice), fill=True, fillColor=ci(r.indice), fillOpacity=.55, weight=1,
        tooltip=f"Indice {r.indice:.2f}").add_to(m)
m.save(OUT / "c2_indice.html")

# 3 taux par 1000
m = base("Signalements pour 1 000 residents (cumul de la periode)")
cercles(m, da.dropna(subset=["taux_1000"]), "taux_1000", tertiles(da.taux_1000.dropna()))
m.save(OUT / "c3_taux.html")

# 4 cas sociaux
m = base("Cas de cohabitation sociale (aires de 5 cas et plus)")
soc = da[da.social >= 5].copy()
if len(soc):
    cercles(m, soc, "social", tertiles(soc.social), rmax=10, opac=.7,
            tip=lambda r: f"{int(r.social)} cas")
m.save(OUT / "c4_social.html")

# 5 exces social
p = OUT / "mhm_priorites_social.csv"
if p.exists():
    pr = pd.read_csv(p).merge(da[["DAUID","lat","lon"]], on="DAUID", suffixes=("","_y"))
    m = base("Exces de cas sociaux : risque relatif au voisinage")
    cs = tertiles(pr.rr_social)
    for _, r in pr.iterrows():
        folium.CircleMarker([r.lat, r.lon], radius=4+7*np.sqrt(r.rr_social/pr.rr_social.max()),
            color=cs(r.rr_social), fill=True, fillColor=cs(r.rr_social), fillOpacity=.7, weight=1,
            tooltip=f"RR {r.rr_social:.1f} sur {int(r.social)} cas").add_to(m)
    m.save(OUT / "c5_exces.html")

cartes = [
 ("c1_volume.html","1. Volume de signalements","Nombre brut par aire. Montre la charge, pas la tension."),
 ("c2_indice.html","2. Indice local","Chaque aire comparee a ses voisines a 800 m. Le coeur de l'analyse."),
 ("c3_taux.html","3. Taux pour 1 000 residents","Cumul de la periode, a ne pas confondre avec un taux annuel."),
 ("c4_social.html","4. Cas de cohabitation sociale","Volumes observes, aires de 5 cas et plus."),
 ("c5_exces.html","5. Exces social","Risque relatif teste, aires significatives seulement."),
]
cartes = [c for c in cartes if (OUT / c[0]).exists()]

menu = "".join(
 f'<button class="item" onclick="show(\'{f}\',this)"><b>{t}</b><span>{d}</span></button>'
 for f, t, d in cartes)

html = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">
<title>Secteurs prioritaires - MHM</title>
<style>
*{{box-sizing:border-box;margin:0}}
body{{display:flex;height:100vh;font-family:system-ui,sans-serif;background:#111;color:#eee}}
#menu{{width:340px;flex:none;padding:22px 18px;overflow-y:auto;background:#181818;border-right:1px solid #2a2a2a}}
h1{{font-size:17px;margin-bottom:4px}}
.sub{{font-size:12px;color:#999;margin-bottom:20px;line-height:1.5}}
.item{{display:block;width:100%;text-align:left;background:#222;border:1px solid #2e2e2e;color:#eee;
padding:11px 13px;margin-bottom:8px;border-radius:6px;cursor:pointer;font-size:13px}}
.item:hover{{background:#2a2a2a}}
.item.on{{border-color:#FF0000;background:#2b1a1a}}
.item b{{display:block;margin-bottom:3px}}
.item span{{color:#999;font-size:11.5px;line-height:1.4}}
#vue{{flex:1;border:0}}
</style></head><body>
<div id="menu">
<h1>Secteurs prioritaires</h1>
<div class="sub">Mercier-Hochelaga-Maisonneuve. 178 023 signalements 311.
Chaque carte compare les aires a leur propre voisinage (800 m), non a l'arrondissement.</div>
{menu}
<div class="sub" style="margin-top:18px">Cercle blanc : noyau prioritaire,
av. d'Orleans et Ste-Catherine Est, 86 cas sur 5 aires contigues.</div>
</div>
<iframe id="vue" src="{cartes[0][0] if cartes else ''}"></iframe>
<script>
function show(f, btn){{
  document.getElementById('vue').src = f;
  document.querySelectorAll('.item').forEach(b=>b.classList.remove('on'));
  btn.classList.add('on');
}}
window.addEventListener('load',()=>{{
  var first=document.querySelector('.item'); if(first) first.classList.add('on');
}});
</script></body></html>"""

(OUT / "index.html").write_text(html, encoding="utf-8")
print("Cartes generees:", len(cartes))
print("Menu:", OUT / "index.html")
