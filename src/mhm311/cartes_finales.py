import json, pandas as pd, numpy as np
from pathlib import Path
import folium

OUT = Path(r"C:\Dev\mhm311\output")
tab = pd.read_csv(OUT / "phenomenes_par_aire.csv")
gen = pd.read_csv(OUT / "phenomenes_general.csv")
geo = json.load(open(r"C:\Dev\mhm311\data\externe\limites_agglomeration.geojson", encoding="utf-8"))
feat = next(f for f in geo["features"] if "Mercier" in json.dumps(f["properties"], ensure_ascii=False))

VERT, JAUNE, ROUGE = "#00FF00", "#FFFF00", "#FF0000"
POP = tab.population.fillna(0)
ANGLE = -40
CX, CY = tab.lon.mean(), tab.lat.mean()
TH = np.radians(ANGLE)
COSL = np.cos(np.radians(CY))

def rl(lat, lon):
    x = (lon - CX) * COSL
    y = lat - CY
    xr = x*np.cos(TH) - y*np.sin(TH)
    yr = x*np.sin(TH) + y*np.cos(TH)
    return [yr + CY, xr/COSL + CX]

def tourner(c):
    if isinstance(c[0], (int, float)):
        lat, lon = rl(c[1], c[0]); return [lon, lat]
    return [tourner(x) for x in c]

feat_r = json.loads(json.dumps(feat))
feat_r["geometry"]["coordinates"] = tourner(feat["geometry"]["coordinates"])

def coul(r):
    return VERT if r < 0.8 else (JAUNE if r <= 1.5 else ROUGE)

def coins(g):
    pts = []
    def plat(x):
        if isinstance(x[0], (int, float)): pts.append(x)
        else:
            for y in x: plat(y)
    plat(g["coordinates"]); return pts

pts = coins(feat_r["geometry"])
CADRE = [[min(p[1] for p in pts), min(p[0] for p in pts)],
         [max(p[1] for p in pts), max(p[0] for p in pts)]]

HUD = """<style>
#hud{position:fixed;left:0;bottom:0;z-index:9999;background:#fff;color:#111;
font:12px/1.5 system-ui,sans-serif;padding:2px 7px;border-radius:2px;max-width:340px;
opacity:.5;transition:opacity .12s}
.leaflet-tooltip{display:none!important}
.leaflet-container{background:#000}
.leaflet-limite-pane path{stroke:#fff;fill:none}
.leaflet-control-attribution{display:none}
</style>
<div id="hud">Survolez une pastille</div>"""

def base():
    m = folium.Map(location=[CY, CX], zoom_start=13, tiles=None)
    folium.map.CustomPane("limite", z_index=350).add_to(m)
    folium.GeoJson(feat_r, pane="limite",
        style_function=lambda f: {"color":"#fff","weight":0.7,"fill":False}).add_to(m)
    m.get_root().html.add_child(folium.Element(HUD))
    js = ("""<script>
window.addEventListener("load", function(){
  var mp = window["%s"];
  if(!mp) return;
  mp.options.zoomSnap = 0.05;
  mp.invalidateSize();
  mp.fitBounds(%s, {padding:[14,14], animate:false});
  mp.on("tooltipopen", function(e){
    var h = document.getElementById("hud");
    if(h){ h.innerHTML = e.tooltip.getContent(); h.style.opacity = 1; }
  });
  mp.on("tooltipclose", function(){
    var h = document.getElementById("hud"); if(h) h.style.opacity = .5;
  });
});
</script>""" % (m.get_name(), json.dumps(CADRE)))
    m.get_root().html.add_child(folium.Element(js))
    return m

PH = [
 ("c10_proprete.html","Proprete et depots illegaux","Proprete et depots illegaux"),
 ("c11_voirie.html","Voirie degradee","Voirie degradee"),
 ("c12_itinerance.html","Itinerance et cohabitation","Itinerance et cohabitation sociale"),
 ("c13_dependance.html","Dependance (seringues)","Dependance (seringues)"),
 ("c14_espaces.html","Espaces clos et vacance","Espaces clos et vacance"),
]

cartes = []
for fichier, titre, nom in PH:
    col = next((c for c in tab.columns if c.lower().startswith(nom[:13].lower())), None)
    if col is None:
        print("Colonne introuvable:", titre); continue
    vmax = tab[col].max() or 1
    exp = tab[col].sum() * POP / POP.sum()
    m = base()
    for i, r in tab.iterrows():
        if r[col] <= 0: continue
        ratio = r[col]/exp.iloc[i] if exp.iloc[i] > 0 else np.nan
        if pd.isna(ratio): continue
        folium.CircleMarker(rl(r.lat, r.lon), radius=2+9*np.sqrt(r[col]/vmax),
            color=coul(ratio), fill=True, fillColor=coul(ratio), fillOpacity=.75, weight=1,
            tooltip=f"{int(r[col])} cas &nbsp;|&nbsp; {ratio:.1f} x la moyenne MHM").add_to(m)
    m.save(OUT / fichier)
    cartes.append((fichier, titre))
    print("ok", fichier)

barres = ""
for _, r in gen.iterrows():
    w = min(r.lq/9*100, 100)
    c = "#00FF00" if r.lq < 0.8 else ("#FFFF00" if r.lq <= 1.5 else "#FF0000")
    barres += (f'<div class="ligne"><div class="nom">{r.phenomene}</div>'
               f'<div class="piste"><div class="barre" style="width:{w:.1f}%;background:{c}"></div></div>'
               f'<div class="val">{r.lq:.2f}</div></div>')

general = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">
<style>body{{background:#141414;color:#eee;font-family:system-ui,sans-serif;padding:34px 40px;margin:0}}
h1{{font-size:20px;margin-bottom:6px}}
.sub{{color:#999;font-size:13px;line-height:1.6;margin-bottom:28px;max-width:780px}}
.ligne{{display:flex;align-items:center;gap:14px;margin-bottom:13px}}
.nom{{width:260px;font-size:13px;color:#ccc}}
.piste{{flex:1;height:16px;background:#222;border-radius:3px;overflow:hidden}}
.barre{{height:100%}} .val{{width:52px;text-align:right;font-size:13px}}
table{{margin-top:26px;border-collapse:collapse;font-size:12.5px}}
td,th{{padding:7px 13px;border-bottom:1px solid #262626;text-align:right}}
th{{color:#888;font-weight:500}} td:first-child,th:first-child{{text-align:left}}</style></head><body>
<h1>MHM face aux autres arrondissements</h1>
<div class="sub">Quotient de localisation : part du phenomene a MHM divisee par sa part dans l'ensemble de Montreal.
1,0 signifie "comme le reste de la ville". Au-dela de 1,5, le phenomene est nettement surrepresente.</div>
{barres}
<table><tr><th>Phenomene</th><th>Cas MHM</th><th>Cas Montreal</th><th>Quotient</th></tr>
{"".join(f"<tr><td>{r.phenomene}</td><td>{r.n_mhm:,}</td><td>{r.n_mtl:,}</td><td>{r.lq:.2f}</td></tr>" for _, r in gen.iterrows())}
</table></body></html>"""
(OUT / "c0_general.html").write_text(general, encoding="utf-8")

menu = ('<button class="item" data-src="c0_general.html" onclick="show(this)">'
        '<b>Vue generale</b><span class="quoi">MHM face aux autres arrondissements</span>'
        '<span class="pourquoi">Quotient de localisation par phenomene.</span></button>'
        '<h2>Les phenomenes</h2>')
for f, t in cartes:
    menu += (f'<button class="item" data-src="{f}" onclick="show(this)"><b>{t}</b>'
             f'<span class="pourquoi">Taille = volume. Couleur = rapport a la moyenne.</span></button>')

html = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">
<title>Secteurs prioritaires - MHM</title><style>
*{{box-sizing:border-box;margin:0}}
body{{display:flex;height:100vh;font-family:system-ui,sans-serif;background:#0f0f0f;color:#eee}}
#menu{{width:390px;flex:none;padding:24px 20px 40px;overflow-y:auto;background:#161616;border-right:1px solid #262626}}
h1{{font-size:18px;margin-bottom:4px}}
.entete{{font-size:12px;color:#8a8a8a;line-height:1.55;margin-bottom:20px}}
h2{{font-size:11px;text-transform:uppercase;letter-spacing:.09em;color:#777;margin:22px 0 9px}}
.item{{display:block;width:100%;text-align:left;background:#1e1e1e;border:1px solid #2b2b2b;color:#eee;
padding:12px 14px;margin-bottom:8px;border-radius:7px;cursor:pointer;font-family:inherit}}
.item:hover{{background:#262626}} .item.on{{border-color:#FF0000;background:#241717}}
.item b{{display:block;font-size:13.5px;margin-bottom:4px}}
.quoi{{display:block;font-size:11.5px;color:#b9b9b9;line-height:1.45;margin-bottom:5px}}
.pourquoi{{display:block;font-size:11px;color:#7e7e7e;line-height:1.45}}
#vue{{flex:1;border:0;background:#141414}}
.pied{{font-size:11px;color:#777;line-height:1.55;border-top:1px solid #262626;padding-top:14px;margin-top:22px}}
</style></head><body><div id="menu"><h1>Secteurs prioritaires</h1>
<div class="entete">Mercier-Hochelaga-Maisonneuve. 178 023 signalements 311, soit 5,4 % du total montrealais.</div>
{menu}
<div class="pied">Source : requetes 311, Ville de Montreal. Rattachement des points
a l aire la plus proche.</div></div>
<iframe id="vue" src="c10_proprete.html"></iframe>
<script>
function show(b){{document.getElementById('vue').src=b.dataset.src;
document.querySelectorAll('.item').forEach(x=>x.classList.remove('on'));b.classList.add('on');}}
window.addEventListener('load',()=>{{var f=document.querySelector('.item[data-src="c10_proprete.html"]');if(f)f.classList.add('on');}});
</script></body></html>"""
(OUT / "index.html").write_text(html, encoding="utf-8")
print("Termine :", len(cartes)+1, "vues")
