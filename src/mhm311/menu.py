from pathlib import Path
OUT = Path(r"C:\Dev\mhm311\output")

blocs = [
 ("Le raisonnement", "Trois cartes suffisent a etablir ou concentrer l'action. Les deux suivantes servent de contexte et de verification.", [
  ("c1_volume.html", "1. La charge brute",
   "Ou les signalements sont les plus nombreux.",
   "Montre l'ampleur, mais ne discrimine pas : les secteurs populeux dominent mecaniquement. C'est le point de depart, pas la conclusion."),
  ("c2_indice.html", "2. La tension reelle",
   "Chaque aire comparee a ses voisines dans 800 m.",
   "La carte maitresse. Elle repond a la question posee : l'importance du phenomene selon son quartier, non selon l'arrondissement. Le noyau d'Orleans apparait."),
  ("c5_exces.html", "3. Ce qui resiste au test",
   "Seules les aires ou l'ecart est statistiquement significatif.",
   "La carte de rigueur. Elle ecarte les faux positifs, comme l'aire a 7 cas et indice de 38. C'est elle qui rend les deux precedentes credibles."),
 ]),
 ("Contexte", "Pour situer les ordres de grandeur, sans changer la conclusion.", [
  ("c3_taux.html", "Taux pour 1 000 residents",
   "Volume rapporte a la population de l'aire.",
   "Corrige l'effet de taille. A lire comme un cumul de la periode, jamais comme un taux annuel."),
  ("c4_social.html", "Cas de cohabitation sociale",
   "Les 495 signalements du theme itinerance et cohabitation.",
   "Le lien direct avec la premiere ligne. Volumes observes uniquement : les ratios sur petits effectifs sont instables et ne sont pas cartographies."),
 ]),
]

cartes_existantes = {p.name for p in OUT.glob("c*.html")}
sections = ""
n = 0
for titre, intro, items in blocs:
    boutons = ""
    for f, t, quoi, pourquoi in items:
        if f not in cartes_existantes:
            continue
        n += 1
        boutons += f"""<button class="item" data-src="{f}" onclick="show(this)">
<b>{t}</b>
<span class="quoi">{quoi}</span>
<span class="pourquoi">{pourquoi}</span></button>"""
    sections += f"""<div class="bloc"><h2>{titre}</h2><p class="intro">{intro}</p>{boutons}</div>"""

premier = next((f for f in cartes_existantes if f.startswith("c1")), sorted(cartes_existantes)[0])

html = f"""<!DOCTYPE html><html lang="fr"><head><meta charset="utf-8">
<title>Secteurs prioritaires - MHM</title>
<style>
*{{box-sizing:border-box;margin:0}}
body{{display:flex;height:100vh;font-family:system-ui,-apple-system,sans-serif;background:#0f0f0f;color:#eee}}
#menu{{width:390px;flex:none;padding:24px 20px 40px;overflow-y:auto;background:#161616;border-right:1px solid #262626}}
h1{{font-size:18px;margin-bottom:2px}}
.entete{{font-size:12px;color:#8a8a8a;line-height:1.55;margin-bottom:22px}}
h2{{font-size:11px;text-transform:uppercase;letter-spacing:.09em;color:#777;margin:22px 0 8px}}
.intro{{font-size:11.5px;color:#8f8f8f;line-height:1.5;margin-bottom:10px}}
.item{{display:block;width:100%;text-align:left;background:#1e1e1e;border:1px solid #2b2b2b;
color:#eee;padding:12px 14px;margin-bottom:8px;border-radius:7px;cursor:pointer;font-family:inherit}}
.item:hover{{background:#262626;border-color:#3a3a3a}}
.item.on{{border-color:#FF0000;background:#241717}}
.item b{{display:block;font-size:13.5px;margin-bottom:4px}}
.quoi{{display:block;font-size:11.5px;color:#b9b9b9;line-height:1.45;margin-bottom:5px}}
.pourquoi{{display:block;font-size:11px;color:#7e7e7e;line-height:1.45}}
#vue{{flex:1;border:0;background:#111}}
.pied{{font-size:11px;color:#777;line-height:1.5;border-top:1px solid #262626;padding-top:14px;margin-top:24px}}
</style></head><body>
<div id="menu">
<h1>Secteurs prioritaires</h1>
<div class="entete">Mercier-Hochelaga-Maisonneuve. 178 023 signalements 311.
Reference : le voisinage de chaque aire a 800 m, non l'arrondissement.</div>
{sections}
<div class="pied"><b>Cercle blanc</b> : noyau prioritaire, av. d'Orleans et Ste-Catherine Est.
86 cas sur 5 aires contigues, toutes a moins de 410 m l'une de l'autre.<br><br>
Un signalement n'est pas une mesure de prevalence. Le denominateur est residentiel,
alors que certains secteurs accueillent une population de passage.</div>
</div>
<iframe id="vue" src="{premier}"></iframe>
<script>
function show(btn){{
  document.getElementById('vue').src = btn.dataset.src;
  document.querySelectorAll('.item').forEach(b=>b.classList.remove('on'));
  btn.classList.add('on');
}}
window.addEventListener('load',()=>{{
  var f=document.querySelector('.item'); if(f) f.classList.add('on');
}});
</script></body></html>"""

(OUT / "index.html").write_text(html, encoding="utf-8")
print("Menu reconstruit avec", n, "cartes")
