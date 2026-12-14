from pathlib import Path
import json
import requests

DEST = Path(r"C:\Dev\mhm311\data\externe")
DEST.mkdir(parents=True, exist_ok=True)
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

URL = ("https://donnees.montreal.ca/dataset/9797a946-9da8-41ec-8815-f6b276dec7e9/"
       "resource/e18bfd07-edc8-4ce8-8a5a-3b617662a794/download/"
       "limites-administratives-agglomeration.geojson")

cible = DEST / "limites_agglomeration.geojson"
r = requests.get(URL, headers=UA, timeout=120)
r.raise_for_status()
cible.write_bytes(r.content)
print(f"Telecharge: {cible.name} ({len(r.content)/1e6:.1f} Mo)")

gj = json.loads(r.content)
print(f"{len(gj['features'])} entites")
noms = sorted({f["properties"].get("NOM") for f in gj["features"] if f["properties"].get("NOM")})
for n in noms:
    print("  ", n)
