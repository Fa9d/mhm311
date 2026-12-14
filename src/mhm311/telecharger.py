from pathlib import Path
import sys
import requests

DEST = Path(r"C:\Dev\mhm311\data\externe")
DEST.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0"}

def tester(url):
    try:
        r = requests.head(url, headers=UA, allow_redirects=True, timeout=30)
        taille = r.headers.get("Content-Length")
        print(f"  {r.status_code}  {taille or '?'} octets  {url}")
        return r.status_code == 200
    except Exception as e:
        print(f"  ERREUR  {url}  {e}")
        return False

def lister_paquet(slug):
    api = f"https://donnees.montreal.ca/api/3/action/package_show?id={slug}"
    r = requests.get(api, headers=UA, timeout=30)
    if r.status_code != 200:
        print(f"API indisponible pour {slug} ({r.status_code})")
        return []
    data = r.json().get("result", {})
    print(f"\nPaquet: {data.get('title')}")
    for res in data.get("resources", []):
        print(f"  [{res.get('format')}] {res.get('name')}")
        print(f"       {res.get('url')}")
    return data.get("resources", [])

def telecharger(url, cible):
    with requests.get(url, headers=UA, stream=True, timeout=60) as r:
        r.raise_for_status()
        attendu = int(r.headers.get("Content-Length", 0))
        tmp = cible.with_suffix(cible.suffix + ".part")
        recu = 0
        with open(tmp, "wb") as f:
            for bloc in r.iter_content(1024 * 1024):
                f.write(bloc); recu += len(bloc)
        if attendu and recu != attendu:
            sys.exit(f"Taille incorrecte: {recu} / {attendu}")
        tmp.replace(cible)
        print(f"  OK  {cible.name}  {recu/1e6:.1f} Mo")

print("=== Verification des liens Statistique Canada ===")
DA_URL = ("https://www.download-telecharger.services.geo.ca/pub/statcan_statcan/"
          "Census_Recensement/dissemination_areas/dissemination_areas_fr.gdb.zip")
da_ok = tester(DA_URL)

print("\n=== Ressources du portail de Montreal ===")
res = lister_paquet("limites-administratives-agglomeration")

if da_ok:
    rep = input("\nTelecharger les aires de diffusion (48 Mo)? [o/n] ")
    if rep.lower() == "o":
        telecharger(DA_URL, DEST / "da_contours.gdb.zip")

print("\nTermine. Verifiez les fichiers dans:", DEST)
