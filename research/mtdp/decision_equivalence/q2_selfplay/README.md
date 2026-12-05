# MTDP Q2 : corpus autojoué original, figé avant scores

- 256 parties, 30 292 demi-coups, 128 ouvertures jouées dans les deux sens.
- 128 parties en référence (1 500 positions retenues), 128 en test (1 497).
  Familles d’ouverture disjointes : 54 en référence et 55 en test.
- Aucun recouvrement sur ces 2 997 cibles avec les 30 160 183 observations
  des 96 fichiers R2 et le registre conservateur des 455 582 FEN connus.
  Aucune trajectoire complète identique aux 4 468 trajectoires du registre.
  Aucun FEN cible présent dans une partie de la partition opposée.
- Export PDN relu de bout en bout pour les 256 parties. 45 atteignent le
  plafond de 160 demi-coups : leurs résultats ne sont pas assimilés à des nulles.
  `games.jsonl` est le format de référence et contient le motif d’arrêt,
  la graine, les chemins de prise, les FEN et l’empreinte de chaque partie.
- Aucun score Scan/Jass de référence, aucune preuve d’équivalence.
  Le corpus est autojoué, pas un échantillon de parties humaines.

## Fichiers

`reference.pdn` et `test.pdn` sont lisibles dans les logiciels de dames.
`targets.jsonl` fixe les cibles de Q2. `exclusions.jsonl` journalise chaque
décision d’inclusion. `receipt.json` donne les empreintes exactes, la couverture
et les limites. `PROTOCOL.md` et `prescore.sha256` fixent la génération.

Pour reproduire, depuis une copie du dépôt dilf épinglée à
`f58b272193824f54d46a12d29f788b178133f4cf` (ou branche descendante), ajouter la
racine à PYTHONPATH. Télécharger `backend/game_engine.py` de draught-master à
`0e5189fbb251bf5eaf2e613d0f878bb17c740311` ; le générateur vérifie les empreintes
et applique le correctif de recherche king-origin-v1. Depuis le répertoire
des scripts, vers un répertoire de sortie neuf :

```sh
python generate.py /path/to/game_engine.py out/games.jsonl
python export_pdn.py out /path/to/game_engine.py
python filter.py out /path/to/r2_positions /path/to/conservative-historical-supplement-2026-11-26.jsonl
```

Placer dans `out` le fichier `PROTOCOL.md`, `generate.py`, `filter.py` et le
cache `historical-cache.json`, extrait sous son nom original
`four-reserved-events-exclusions.json` de l’artefact 15093162588 du run
GitHub Actions 45768699809. Le filtre vérifie l’empreinte du cache, du supplément
et des deux inventaires R2. La génération reproduit exactement le même JSONL
avec les graines de hachage Python par défaut et 731.
