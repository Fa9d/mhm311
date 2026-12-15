# ADR-0005 — Deux granularites spatiales assumees

## Contexte
La carte agrege les demandes en 229 secteurs, alors que la diapositive 8 parle de 2 265 points geocodes.

## Decision
On assume les deux niveaux et on le dit : les points servent a cibler le terrain, les secteurs servent a montrer la concentration. Aucun des deux n'est un quartier officiel.

## Alternatives ecartees
Recalculer avec des aires de diffusion (plus juste, trop long avant le 17) ; n'afficher que les points (perd la lecture d'ensemble).

## Consequences
Une pastille rouge peut contenir plusieurs points et depasser le maximum d'un point isole. Ce n'est pas une contradiction.

## Preuves
229 secteurs, 17 794 demandes, moyenne 78 par secteur, maximum 303. Points : maximum 99.
