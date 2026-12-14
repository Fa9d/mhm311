import json, pandas as pd, numpy as np
from pathlib import Path
import folium

OUT = Path(r"C:\Dev\mhm311\output")
da = pd.read_csv(OUT / "mhm_carte_da.csv")

geo = json.load(open(r"C:\Dev\mhm311\data\externe\limites_agglomeration.geojson", encoding="utf-8"))
feat = next(f for f in geo["features"] if "Mercier" in json.dumps(f["properties"], ensure_ascii=False))

VERT, JAUNE, ROUGE = "#00FF00", "#FFFF00", "#FF0000"

def tertiles(v):
    q1, q2 = np.nanquantile(v, [1/3, 2/3])
    return lambda x: VERT if x <= q1 else (JAUNE if x <= q2 else ROUGE)

m = folium.Map(location=[45.555, -73.535], zoom_start=13, tiles="CartoDB dark_matter")
folium.GeoJson(feat, style_function=lambda f: {"color":"#888888","weight":2,"fill":False}).add_to(m)

gvol = folium.FeatureGroup(name="volume").add_to(m)
gind = folium.FeatureGroup(name="indice")
gsoc = folium.FeatureGroup(name="social")

dn = da.signalements.fillna(0)
cv = tertiles(dn)
maxn = dn.max()
for _, r in da.iterrows():
    folium.CircleMarker([r.lat, r.lon], radius=2+9*np.sqrt(r.signalements/maxn),
        color=cv(r.signalements), fill=True, fillColor=cv(r.signalements),
        fillOpacity=.55, weight=1).add_to(gvol)

ci = lambda x: VERT if x < 0.8 else (JAUNE if x <= 1.5 else ROUGE)
for _, r in da.iterrows():
    if pd.notna(r.indice):
        folium.CircleMarker([r.lat, r.lon], radius=2.5+8*np.sqrt(r.signalements/maxn),
            color=ci(r.indice), fill=True, fillColor=ci(r.indice), fillOpacity=.55,
            weight=1, tooltip=f"Aire {int(r.DAUID)} : indice {r.indice:.2f}").add_to(gind)

soc = da[da.social >= 5].copy()
if len(soc):
    cs = tertiles(soc.social)
    for _, r in soc.iterrows():
        folium.CircleMarker([r.lat, r.lon], radius=3+7*np.sqrt(r.social/soc.social.max()),
            color=cs(r.social), fill=True, fillColor=cs(r.social), fillOpacity=.7,
            weight=1, tooltip=f"Aire {int(r.DAUID)} : {int(r.social)} cas").add_to(gsoc)

folium.Circle([45.54692, -73.53601], radius=450, color="#FFFFFF", weight=2,
    dash_array="6", fill=False, tooltip="Noyau prioritaire : av. d Orleans / Ste-Catherine Est").add_to(m)

leg = """
<div style="position:fixed;bottom:24px;left:24px;z-index:9999;background:#1a1a1a;
padding:14px 18px;border-radius:6px;color:#eee;font:13px sans-serif;min-width:230px">
<b>Secteurs prioritaires</b><br><br>
<label><input type="radio" name="ind" checked onchange="solo('%s','leg_vol')"> Volume de signalements</label><br>
<label><input type="radio" name="ind" onchange="solo('%s','leg_ind')"> Indice local vs voisinage</label><br>
<label><input type="radio" name="ind" onchange="solo('%s','leg_soc')"> Cas de cohabitation sociale</label>
<div id="leg_vol" style="margin-top:10px">Taille = nombre de signalements<br>
<span style="color:#00FF00">&#9679;</span> faible &nbsp;
<span style="color:#FFFF00">&#9679;</span> moyen &nbsp;
<span style="color:#FF0000">&#9679;</span> eleve</div>
<div id="leg_ind" style="margin-top:10px;display:none">1,0 = comme le voisinage (800 m)<br>
<span style="color:#00FF00">&#9679;</span> &lt; 0,8 &nbsp;
<span style="color:#FFFF00">&#9679;</span> 0,8 a 1,5 &nbsp;
<span style="color:#FF0000">&#9679;</span> &gt; 1,5</div>
<div id="leg_soc" style="margin-top:10px;display:none">Cas observes (aires de 5 cas et plus)<br>
<span style="color:#00FF00">&#9679;</span> peu &nbsp;
<span style="color:#FFFF00">&#9679;</span> moyen &nbsp;
<span style="color:#FF0000">&#9679;</span> beaucoup</div>
</div>
""" % (gvol.get_name(), gind.get_name(), gsoc.get_name())

js = """
<script>
function solo(id, leg){
  var mp = %s;
  ['%s','%s','%s'].forEach(function(k){ var l=window[k]; if(l) mp.removeLayer(l); });
  var t = window[id]; if(t) mp.addLayer(t);
  ['leg_vol','leg_ind','leg_soc'].forEach(function(k){
    var e=document.getElementById(k); if(e) e.style.display = (k===leg)?'block':'none';
  });
}
</script>
""" % (m.get_name(), gvol.get_name(), gind.get_name(), gsoc.get_name())

m.get_root().html.add_child(folium.Element(leg + js))
m.save(OUT / "carte_unique.html")
print("Carte ecrite:", OUT / "carte_unique.html")
