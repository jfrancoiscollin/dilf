# Pilote NMP globalement désactivé : 200/200 parties
25 décembre 2026. **+8,69 Elo, IC95 [−26,11 ; +41,89]**. 76 V / 53 N / 71 D, 51,25% du score. Pas de preuve de gain au niveau jeu, ni de raison de promouvoir le bras global off sur ce seul test. Le diagnostic de préférence (59→93/119) ne se traduit pas automatiquement en Elo.

Référence RC2 corrigé PR1098, poids CURRICULUM inchangés, même binaire sauf paramètre nmp_min_depth=99 (NMP désactivé). 100 ouvertures inédites, paires de couleurs, 4 strates équilibrées, 100ms/coup, TT16 MiB, 1 thread, AMD EPYC7763, 4 cœurs séparés. Tous les états et coups légaux confirmés au fil du jeu par les deux moteurs ; 200 clés uniques, 100 paires. Préchauffage explicite avant chronométrage. Treize parties du premier démarrage (préchauffage incomplet) conservées séparément et exclues avant tournoi, nouveau pool. 
- Base : NPS 3,188M, profondeur moyenne 19,045, wall moyen 73,76ms. NMP off : NPS 3,224M (+1,1%), profondeur moyenne 18,717, wall moyen 73,23ms. Comparaison CPU/effort à cadence égale, pas à profondeur égale.
- Dépassement >150ms : un base, zéro opt. Sensibilité first violation >150ms : +10,43 Elo, IC95 [−24,36 ; +45,42]. Résultat stable en direction, non significatif.
- Ne pas extrapoler à 200ms ou à Scan. Sur 200 parties, intervalle assez large ; confirmation indépendante nécessaire si bras prometteur.
- Les investigations de cutoffs montrent 8 contradictions confirmées à profondeur+2 parmi 164 coupures échantillonnées, concentrées en finale ; le NMP est un outil d'approximation et ne doit pas servir de certificat sans validation. Poursuivre les gates par phase et vérification sur vrai coup / alternative Scan, sans déployer avant validation. 

## Sortie intégrale

```text
GAMES 200 PAIRS 100 UNPAIRED 0
PAIRED WDL 76 53 71 score 0.5125 elo 8.687699877294484 pair boot95 -26.106692605036592 41.89414020800522
PENTANOMIAL {0.0: 9, 0.25: 14, 0.5: 48, 0.75: 21, 1.0: 8}
TERMINATION {'B': 78, 'D25': 11, 'D3': 32, 'W': 69, 'DCAP': 10}
COLOR OPT_W 0.49 OPT_B 0.535
base {'nodes': 3602974787, 'depth': 291763, 'wall': 1130064.4685180117, 'cpu': 1128047.024, 'plies': 15320, 'late_120': 2, 'late_150': 1} avg depth 19.04458224543081 NPS 3188291.365115665 avg wall 73.76399925052296 max_wall 156.0956260000239
opt {'nodes': 3618135817, 'depth': 286840, 'wall': 1122321.1887679775, 'cpu': 1120334.013, 'plies': 15325, 'late_120': 0, 'late_150': 0} avg depth 18.717128874388255 NPS 3223797.1208329326 avg wall 73.23466158355481 max_wall 116.05609799994454
STRATUM 0 pairs 25 score 0.48 elo -13.904842503684788
STRATUM 1 pairs 25 score 0.57 elo 48.96256003716191
STRATUM 2 pairs 25 score 0.48 elo -13.904842503684788
STRATUM 3 pairs 25 score 0.52 elo 13.904842503684801
SHADOW first violation limit_ms 120 WDL 78 51 71 score 0.5175 elo 12.165214579657565 pair boot95 -22.615198760895478 47.191901625730914 violations {'base': 2} changed 2
SHADOW first violation limit_ms 150 WDL 77 52 71 score 0.515 elo 10.426196175570942 pair boot95 -24.360331652509768 45.42367634592043 violations {'base': 1} changed 1
OVERSHOOT base over100 count 3192 excess_ms 1449.5461929889643 over120 2 over150 1
OVERSHOOT opt over100 count 2852 excess_ms 1261.9548290020248 over120 0 over150 0
```
