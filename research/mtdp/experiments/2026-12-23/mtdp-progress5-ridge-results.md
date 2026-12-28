# 28 décembre 2026, 08h32 — Pénalité L2 : les deux extrêmes régressent

L2 module le compromis entre apprendre les configurations observées et limiter les valeurs extrêmes des poids. Même corpus autonome G5 LONG 389 302 positions, même point d'initialisation G5 propre, même cible WDL et configuration de recherche. Le centre du prior est zéro ; L2 est le seul paramètre volontairement changé. Référence 1e-4 convergée (RESTART400), variantes 1e-5 et 1e-3 ; critère gtol1e-4, max800 itérations, coûts observés.

| L2 | Itérations | Évaluations | Norme gradient | Durée additionnelle |
|---|---:|---:|---:|---:|
| 1e-4 | 103 | 113 | .00008410 | 246,67 s |
| 1e-5 | 800 (limite) | 882 | .00194963 | 1916,10 s |
| 1e-3 | 149 | 163 | .00009967 | 355,23 s |

À noter : la variante faible n'a pas convergé ; on teste les recettes à limite de calcul donnée, pas leur optimum mathématique. Les valeurs d'objectif pénalisé ne sont pas directement comparables entre coefficients.

## Validation scellée
11 147 positions de 567 parties, disjonction canonique du train et vérification source byte à byte, hashes du split et de la provenance vérifiés, score statique natif converti par sigmoid(score/100), WDL attendu, pas de test-set. Log-loss référence .207714595, faible .211408411, forte .211509431. Écart faible +.00369382 [+.00015016;+.00729400], forte +.00379484 [+.00229724;+.00533075] (bootstrap par partie). Brier .05750953/.05925105/.05838290 ; les deux se dégradent significativement à ce niveau de confiance. SHA rapport 774b4a2057cfd339b154a3cada18ac46e67112d9faa59d73d7c57e37fc9574f2, script 4760b1ce8880215cf48361374795b2b250aa2e5fca935858b61194684d8ef373.

## Matchs vérifiés
| Duel | V/N/D | Elo [IC95%] | Hors paires plafonnées |
|---|---:|---:|---:|
| L2 1e-5 vs 1e-4 | 160/45/195 | −30,48 [−52,51;−9,56] | −33,76 [−55,96;−12,74] |
| L2 1e-3 vs 1e-4 | 158/42/200 | −36,62 [−54,29;−20,00] | −36,71 [−54,38;−20,14] |
| L2 1e-5 vs 1e-3 | 180/43/177 | +2,61 [−19,13;+23,49] | −0,91 [−22,89;+21,05] |

1200 parties, 200 paires/contraste, 80k/D12 cap300, graine2027060726, pool9a2c224eeef370615830baf53f636d160e60c280b13663c6b6de8c149149bab4. Garde indépendante 18 806 492 traces, 36 pools, 120 185 positions annotées, 9 641 rollout. SHA vérifié 56b623a220ffee8198cd4425860cd08da29a4005a9a7a3891b59f9bd2b83538c ; fit bfe6a79b58f1603e716eb08f5e0875bf907bfae1abb9e789b7c33f283e7a01a7. Poids low aafd1963dd44e038a8feb5823651b389883940fe5aff6ec92e22cd19737165a0, high 41a6f1897f35963dbc4c4460d215abd49c3240125a1324e14cf74feb64b76c4d, référence cf9d2c3bd554362fa7abf4963417e9221c159c557d2a17174f272dfad8eb3da5.

Conclusion : conserver L2=1e-4 comme référence provisoire dans ce régime, sans prétendre qu'il est optimal. La baisse historique à 1e-5 de Curriculum ne se transpose pas automatiquement à notre corpus autonome. Le faible L2 coûte beaucoup plus de calcul. Pas de promotion. Réplication de convergence déclenchée ; 2 400 parties nouvelles.
