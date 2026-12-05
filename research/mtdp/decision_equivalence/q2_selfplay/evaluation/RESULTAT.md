# Q2 · le transfert complet ne passe pas

Sur 256 parties autojouées originales, **aucune des 780 positions de test
admissibles** ne retrouve dans la référence le même catalogue complet de
coups sous un motif local (rayons 1, 2 ou 3). Les contrôles L, LCB et Q
n'en retrouvent pas non plus. Cette réponse négative est structurelle :
elle était déjà observable avant le calcul des scores. Le minimum
préenregistré était 5 % et 30 familles d'ouverture effectives parmi les
transferts. Le simple fait que deux coups se ressemblent n'établit pas
l'équivalence des décisions ni celle des positions.

## Le signal coup par coup

La règle exploratoire apprend chaque coup séparément sur le seul lot de
référence, à partir de deux familles d'ouverture ou plus. Elle n'exige
pas que tous les coups proviennent d'une même position. Le rayon 1 a
une estimation pour 7 706 / 8 181 coups admissibles, et au moins un coup
dans les 780 positions admissibles. Les rayons 2 et 3 sont beaucoup plus
clairsemés : 486 coups sur 299 positions et 11 coups sur 10 positions.

Résultats sur les **776 positions calmes avec plus de trois coups** :

| Classement | Premier choix optimal Scan | Un optimal dans les trois premiers | Rappel des trois meilleurs, borne basse | Regret moyen du premier coup |
|---|---:|---:|---:|---:|
| Ordre légal (chemin numérique) | 12,2 % | 36,5 % | 29,3 % | 310,8 |
| Aléatoire déterministe | 10,6 % | 32,9 % | 32,0 % | 314,1 |
| Cases de départ et d'arrivée | 17,0 % | 42,8 % | 39,5 % | 238,1 |
| Motif local à rayon 1 | 16,6 % | 41,1 % | 38,2 % | 209,4 |

Le rayon 1 remonte plus de bons coups que l'ordre légal (+8,84 points
de rappel, IC95 +6,03 à +11,47 points). Face au contrôle départ/arrivée,
il n'établit aucun avantage : −1,31 point de rappel (IC95 −3,71 à +1,03),
−0,39 point d'optimal en tête (−4,77 à +3,61) et −28,75 unités de regret
(−79,39 à +15,91). Pour les scores ordinaires seulement, les regrets moyens
sont respectivement de 178,4 (rayon 1) et 162,5 (cases). Ce sous-ensemble
dépend de la méthode. Il y a 2 contre 4 choix classés perte forcée par
Scan alors que le meilleur ne l'est pas, des événements trop rares pour
conclure. Une unité vaut 0,01 unité affichée par Scan, **pas** 0,01 pion.
Le rappel et « un optimal dans le top 3 » mesurent des choses différentes.

## Périmètre et décision

- 1 500 positions de référence, 1 497 de test. 25 688 actions évaluées
  intégralement, dont 7 victoires immédiates et 25 681 scores Scan 3.1
  à profondeur 8 ; aucun score manquant ni résultat accepté à profondeur
  inférieure. Toutes les cibles sont au trait blanc (demi-coups pairs).
- 717 positions de test à laisser au moteur (prise, dame, promotion
  ou coup unique) ; elles n'ont pas servi à créditer une réussite au motif.
  Sur les 776 positions principales : 55 familles, 42,50 effectives,
  la plus grande à 5,93 %. Bootstrap apparié par famille, 5 000 tirages.
- **Pas d'intégration ni d'élagage dans Jass.** La géométrie locale
  approchée a du signal face à un ordre naïf, pas de valeur ajoutée
  établie face au contrôle simple. Un prochain essai devrait garder
  départ/arrivée comme référence, tester la valeur *additionnelle* du
  motif et réserver d'autres ouvertures et les deux traits. Ce test
  synthétique n'établit ni l'équivalence minimax ni un gain de calcul.

## Reproduction

Le paquet d'évaluation contient protocole, scores par action, classements
figés, résultats détaillés et sommes. Il s'utilise avec les parties et
cibles originales de la cohorte (branche research/mtdp-q2-selfplay-cohort)
et le moteur de règles corrigé au SHA prescrit dans `prospective/generate.py`.
Arborescence d'exécution : `repo` = dilf au commit
f58b272193824f54d46a12d29f788b178133f4cf ; `rules/backend/game_engine.py` =
draught-master au commit 0e5189fbb251bf5eaf2e613d0f878bb17c740311 ;
`scan` = Scan au commit 7aae17e7b7bfc47744601afb1ee7655e18983ce5.

```bash
export PYTHONPATH="$PWD/repo:$PWD/rules"
python evaluation/rank.py structure evaluation/catalogue.jsonl > evaluation/coverage.json
sha256sum -c evaluation/pre-score.sha256
python evaluation/score.py reference evaluation/reference.scores.jsonl
python evaluation/rank.py rank evaluation/catalogue.jsonl evaluation/reference.scores.jsonl evaluation/predictions.jsonl
sha256sum -c evaluation/predictions.sha256
python evaluation/score.py test evaluation/test.scores.jsonl
python evaluation/measure.py evaluation/predictions.jsonl evaluation/predictions.sha256 evaluation/test.scores.jsonl evaluation/reference.scores.jsonl evaluation/results.json
```

Le protocole et le catalogue ont été figés localement avant la collecte
des scores de la cohorte ; aucun score de test n'entre dans le classement.
Le seul essai technique précédant la collecte utilisait la position initiale,
hors des données de l'expérience.
