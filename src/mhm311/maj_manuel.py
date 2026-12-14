from pathlib import Path
p = Path(r"C:\Dev\mhm311\docs\METHODOLOGIE.md")
p.parent.mkdir(exist_ok=True)
texte = p.read_text(encoding="utf-8") if p.exists() else "# Methodologie - Observatoire MHM\n"
texte += """

## Nettoyage des points de geocodage
- Les requetes situees dans un rayon de 80 m autour de l'hotel de ville
  (45.585683, -73.541513) sont retirees: adresse de repli, non un lieu reel.
- Un second point dense reste a verifier au sud-ouest (45.5511, -73.5484).

## Grilles et densite
- Cellules de 250, 500 et 1000 m, ancrees sur 45.55 N, 73.55 O.
- Densite exprimee en signalements par km2, jamais par m2.
- Les cellules en bordure sont legerement sous-estimees (surface non corrigee).

## Themes
- Sept familles couvrant 36 % des signalements; 64 % en 'autre'.
- La cohabitation sociale (0,3 %) ne domine jamais par le volume:
  elle se lit en compte absolu et en concentration, pas en part relative.

## Limites d'interpretation
- Signalements, non prevalence.
- Sous-signalement plus fort dans les populations precaires.
- Aucune causalite avec sante mentale ou dependance.
"""
p.write_text(texte, encoding="utf-8")
print("Manuel mis a jour:", p)
