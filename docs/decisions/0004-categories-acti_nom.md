# ADR-0004 — Les phenomenes sont definis sur ACTI_NOM

## Contexte
La colonne NATURE ne contient que Requete, Commentaire, Plainte. Un filtre sur NATURE pour les depots renvoie zero.

## Decision
Les categories viennent de `phenomenes.CATEGORIES`, definies sur ACTI_NOM. Exemple, proprete : Depot illegal - Dechets, Encombrants non ramasses, Depot Illegal - Neige.

## Alternatives ecartees
Filtrer sur le texte de NATURE (impossible) ; utiliser les codes UNITE_RESP (melange les services).

## Consequences
Toute nouvelle categorie doit etre ajoutee dans `phenomenes.py`, pas dans un script ad hoc.

## Preuves
Sortie du 2026-12-15 : 6 categories, 32 977 demandes affectees a MHM.
