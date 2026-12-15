# ADR-0006 — Seuils de la carte : 0,8 et 1,5

## Contexte
Les pastilles sont colorees mais aucune legende n'expliquait la reference.

## Decision
Reference = moyenne de MHM (environ 78 demandes par secteur). Vert sous 0,8 fois, jaune de 0,8 a 1,5, rouge au-dela de 1,5. La legende est affichee dans la banniere de la diapositive 9.

## Alternatives ecartees
Quantiles (chaque couleur aurait le meme nombre de secteurs, mais le rouge perdrait son sens) ; reference Montreal (melange deux echelles).

## Consequences
50 secteurs rouges portent 44 % du volume. Un rouge signifie « au-dessus de la moyenne », pas « danger ».

## Preuves
Fichier de carte : 99 verts, 80 jaunes, 50 rouges ; 17 794 demandes au total.
