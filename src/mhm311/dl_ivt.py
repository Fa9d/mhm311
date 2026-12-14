from pathlib import Path
import requests

DEST = Path(r"C:\Dev\mhm311\data\externe")
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
BASE = "https://donnees.montreal.ca/dataset/2628b421-db80-45ff-aad1-e3782a947c6a/resource/"

fichiers = {
    "pop_da.ivt":      "1ae866a0-3c97-41bb-9c96-bff4856b688b/download/profil-de-base-individus-perspective-locale-aires-de-diffusion.ivt",
    "faible_revenu_da.ivt": "80e9f649-9572-40d1-97ac-c48b808f484d/download/situation-faible-revenu-individu-perspective-locale-aires-diffusion.ivt",
    "logement_da.ivt": "811fd5a1-f279-453e-873f-17c82911c890/download/besoins-imperieux-en-matiere-logement-perspective-locale-aires-de-diffusion.ivt",
    "pop_arr.ivt":     "a6eb8d62-311c-4e2d-8e60-71a98354d743/download/profil-de-base-individus-perspective-ads-arrondissements.ivt",
}

for nom, chemin in fichiers.items():
    cible = DEST / nom
    with requests.get(BASE + chemin, headers=UA, stream=True, timeout=180) as r:
        r.raise_for_status()
        with open(cible, "wb") as f:
            for bloc in r.iter_content(1024 * 1024):
                f.write(bloc)
    print(f"OK  {nom}  {cible.stat().st_size/1e6:.2f} Mo")
