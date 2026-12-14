import json, re, urllib.request, zipfile
from pathlib import Path

OUT = Path(r"C:\Dev\mhm311\output")
DEST = Path.home() / "Desktop" / "mhm311_a_envoyer"
DEST.mkdir(parents=True, exist_ok=True)
cache = {}

import subprocess

def telecharger(url):
    if url in cache:
        return cache[url]
    r = subprocess.run(["curl.exe", "-sSL", "--fail", "--max-time", "40", url],
                       capture_output=True)
    if r.returncode == 0 and r.stdout:
        cache[url] = r.stdout.decode("utf-8")
        return cache[url]
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        cache[url] = urllib.request.urlopen(req, timeout=30).read().decode("utf-8")
        return cache[url]
    except Exception as e:
        raise SystemExit("Telechargement impossible : " + url + "\n"
                         + r.stderr.decode("utf-8", "ignore") + str(e))

def integrer(html):
    def js(m):
        code = telecharger(m.group(1)).replace("</script", "<\\/script")
        return "<script>" + code + "</script>"
    def css(m):
        return "<style>" + telecharger(m.group(1)) + "</style>"
    html = re.sub(r'<script[^>]*\bsrc="(https?://[^"]+)"[^>]*>\s*</script>', js, html)
    html = re.sub(r'<link[^>]*\bhref="(https?://[^"]+\.css[^"]*)"[^>]*>', css, html)
    return html

index = (OUT / "index.html").read_text(encoding="utf-8")
sources = list(dict.fromkeys(re.findall(r'data-src="([^"]+)"', index)))
pages = {}
for nom in sources:
    f = OUT / nom
    if not f.exists():
        print("Manquant :", nom); continue
    pages[nom] = integrer(f.read_text(encoding="utf-8"))
    print("integre", nom)

for nom, h in pages.items():
    if "cb1_" in h or "key=" in h:
        raise SystemExit("Cle detectee dans " + nom + " : envoi annule.")
    restes = re.findall(r'(?:src|href)="https?://[^"]+"', h)
    if restes:
        print("Ressource externe restante dans", nom, ":", restes[:3])

blob = json.dumps(pages, ensure_ascii=False).replace("</", "<\\/")
depart = "c10_proprete.html" if "c10_proprete.html" in pages else next(iter(pages))
index = re.sub(r'<iframe id="vue"[^>]*></iframe>', '<iframe id="vue"></iframe>', index)
js = ("<script>var PAGES=" + blob + ";"
      "function show(b){document.getElementById('vue').srcdoc=PAGES[b.dataset.src];"
      "document.querySelectorAll('.item').forEach(x=>x.classList.remove('on'));b.classList.add('on');}"
      "window.addEventListener('load',function(){"
      "document.getElementById('vue').srcdoc=PAGES['" + depart + "'];});"
      "</script></body>")
index = index.replace("</body>", js, 1)

cible = DEST / "mhm311_outil_cartes.html"
cible.write_text(index, encoding="utf-8")

zpath = DEST.parent / "mhm311_outil_cartes.zip"
with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as z:
    z.write(cible, cible.name)

print("Fichier a envoyer :", cible, round(cible.stat().st_size/1e6, 2), "Mo")
print("Version zip de secours :", zpath, round(zpath.stat().st_size/1e6, 2), "Mo")
