# ADR-0001 — Séparer l'archive de référence du dépôt de travail

## Contexte
Plusieurs versions du même fichier HTML ont circulé, et une regeneration a ecrase une version que David voulait conserver.

## Decision
`C:\Users\PC\Desktop\David\Entreprise\PRES MHM` devient une archive gelee, avec son propre depot Git et le tag `v0-reference`. Le travail se fait dans `C:\Dev\mhm311`.

## Alternatives ecartees
Tout garder dans un seul dossier (simple, mais on reecrase encore) ; suffixes de dates dans les noms de fichiers (illisible, pas de diff).

## Consequences
Deux depots a connaitre. L'archive ne sert qu'a prouver l'etat initial.

## Preuves
Commits `90beb95` (archive), tag `v0-reference`.
