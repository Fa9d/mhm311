from pathlib import Path
import pandas as pd

BASE = Path(r"C:\Dev\mhm311")
OUT = BASE / "output"

FAMILLES = {
    "Dépôt illégal - Déchets": "salubrite",
    "Collecte de déchets": "collecte",
    "Collecte des matières recyclables": "collecte",
    "Nid-de-poule": "voirie",
    "Nettoyage du domaine public": "salubrite",
    "Collecte de résidus alimentaires": "collecte",
    "Opération déneigement": "deneigement",
    "Pavage - Réparation": "voirie",
    "Bac roulant - Matières recyclables": "collecte",
    "Signalisation - Circulation - Études": "voirie",
    "Éclairage existant - Entretien": "eclairage",
    "Élagage": "arbres",
    "Bac roulant": "collecte",
    "Collecte de résidus verts": "collecte",
    "Encombrants non ramassés": "collecte",
    "Feux de circulation - Entretien": "voirie",
    "Fermeture d'entrée d'eau": "eau",
    "Voirie - Divers": "voirie",
    "Collecte des encombrants": "collecte",
    "Balai mécanique": "salubrite",
    "Bac roulant - Résidus alimentaires": "collecte",
    "Branche tombée": "arbres",
    "Puisard/TH-Première intervention": "eau",
    "Info-travaux - Service central": "administration",
    "Retour DDS": "collecte",
    "Services Techniques - Varia": "administration",
    "Signalisation écrite -  Entretien": "voirie",
    "Changement d'adresse - Taxes foncières": "administration",
    "Occupation du domaine public": "domaine_public",
    "Danger potentiel - Arbre": "arbres",
    "Terrain insalubre - Domaine privé": "salubrite",
    "Parc - Propreté": "parcs",
    "Logement - Inspection": "logement",
    "Débris sur la voie publique": "salubrite",
    "Parc - Divers": "parcs",
    "Fuite d'eau": "eau",
    "Info-travaux - Arrondissement": "administration",
    "Ouverture d'entrée d'eau": "eau",
    "Signalisation - Neige": "deneigement",
    "Abattage d'arbre": "arbres",
    "Itinérance et cohabitation sociale": "cohabitation",
}

inv = pd.read_csv(OUT / "libelles_a_classer.csv")
inv["famille"] = inv["ACTI_NOM"].map(FAMILLES).fillna(inv["famille"]).fillna("")
inv.to_csv(OUT / "libelles_a_classer.csv", index=False)
print(f"Libelles classes: {(inv['famille'] != '').sum()} / {len(inv)}")
print(inv[inv["famille"] != ""]["famille"].value_counts())
