# RC2 contre Scan 3.1 : diagnostic des 300 défaites (25 décembre 2026)

## Conclusion
Les erreurs selon Scan se concentrent sur les coups tranquilles du milieu et de la fin de partie. La comparaison avec les 100 parties non perdues confirme l'association, même après stratification par phase. Cela ne démontre ni causalité, ni mauvaise évaluation statique : les deux moteurs peuvent encore manquer des variantes, et leurs échelles ne sont pas strictement identiques.

### Balayage complet
Moteurs, ouvertures et poids CURRICULUM du tournoi RC2–Scan 400 (48V/52N/300D) gelés ; manifeste vérifié. 300 défaites et 100 témoins exactement rejoués, tous les coups légaux avec historique et état final identique. Scan racine 100 ms et deux enfants forcés 100 ms en cas de désaccord, new-game à chaque recherche. Coup forcé exclu, pas de score exclu, score de mat (abs >=90) exclu. Une différence >=0,50 pion est un signal exploratoire, pas une erreur vraie certifiée. CPU AMD EPYC 7763, quatre cœurs séparés.

| Phase (coups tranquilles) | Défaites | Non-défaites | Différence pp | IC95 bootstrap par ouverture |
|---|---:|---:|---:|---:|
| >=25 pièces | 49/4542 (1,08%) | 5/1400 (0,36%) | +0,72 | [+0,30 ; +1,12] |
| 13–24 | 274/3864 (7,09%) | 56/1476 (3,79%) | +3,30 | [+1,90 ; +4,63] |
| <=12 | 199/3098 (6,42%) | 55/3110 (1,77%) | +4,66 | [+3,39 ; +6,02] |
| Toutes | 522/11504 (4,54%) | 116/5986 (1,94%) | +2,60 | [+1,96 ; +3,20] |

Captures non forcées et comparables : 2/595 vs 0/221. Toutes décisions comparables : 524/12099 vs 116/6207, +2,46 pp, IC95 [+1,85 ; +3,04]. Les captures sont majoritairement forcées : ne pas comparer 522/524 à une fréquence brute sans l'exposition. Les témoins comprennent 48 victoires et 52 nulles ; échantillonnage conditionné par résultat et longueur des parties. Pas de preuve causale. 

### Approfondissement
463 cas sélectionnés selon protocole préfixé (premier écart >=0,50, maximum positif, premier >=0,50 sans score de mat et racine Scan >=-1,50), 300 parties couvertes. Deux enfants, chaînes de réponses uniques déroulées, parité signée, Scan 400/1200 ms et Jass 1200 ms, mêmes poids. 179 cas contaminés par scores de mat, 95 écarts non stables ; 189 écarts >=0,50 aux deux budgets, sur des scores non mate :
- 70 : Jass préfère également l'autre coup de >=0,50 (médiane delta Scan1200 +1,72 ; Jass +0,985). Compatible avec insuffisance de recherche à la cadence du tournoi, sans la prouver.
- 111 : marge Jass entre -0,50 et +0,50 (médiane Scan +1,09, Jass +0,05). Possibilité d'échelle différente, de recherche sélective ou d'évaluation insuffisante.
- 8 : Jass préfère le coup joué de >=0,50 (médiane Scan +0,995, Jass -0,76). Désaccord persistant, bons exemples pour isoler les défauts de recherche/évaluation.
- Sous-groupe premier non-mate en position encore jouable : 104 cas, 73 stables (32 même préférence, 40 petite marge, 1 opposée ; plus 31 non-stables). Les étiquettes se recouvrent, ne pas sommer les sous-groupes.

Exemples complets dans la sortie ci-dessous. Cas 130 noirs 15–20 vs 7–11 : Scan +5,36 pions de différence, Jass +4,30 ; PV Scan fait apparaître une combinaison après 47–41. Cas 54 blancs 39–34 vs 43–38 : Scan +5,25, Jass −0,03 ; menace après 18–22, puis 22–28. Cas 52 blancs 34–30 vs 34–29 : Scan +0,95, Jass −0,76. Ces variantes sont les PV de recherche, non une tablebase.

### Suite recommandée
1. Corpus dur : 189 positions et leurs deux coups, PV, historique, budgets et degrés de confiance. Apprendre les préférences relatives (perte de regret), conserver des témoins et séparer par ouverture. Réévaluer avec le moteur corrigé PR1098 avant labels d'entraînement ; pas de mélange entre versions.
2. Examiner en priorité les 111 petites marges et 8 préférences opposées ; même budget nœuds, élargissement de recherche sélective, contrôle sans NMP ou extensions ciblées sur menaces tranquilles. Vérifier la menace par PV légales et recherche indépendante. Ne pas surajuster les 189 : ils sont diagnostiques, pas un holdout final.
3. En self-play PC, comparer valeur classique, regret, regret persistant et hybride à budget égal ; échantillonner milieu/finale et coups tranquilles, sans oublier les positions ordinaires. Vérifier WDL, Elo et vitesse sur ouvertures inédites ; aucun changement de poids/production dans ce diagnostic.

### Incident du moteur de contrôle
Scan a renvoyé dix fois "done" sans champ move lors de comparaisons d'enfants témoins. Le wrapper initial levait KeyError. Reprise des mêmes partitions, mêmes paramètres ; gestion explicite "no score", pas de zéro numérique imputé. Aucune perte de résultat précédent, aucune partie ignorée. Le script modifié est archivé ci-dessous.

## Sortie intégrale du rapport phase / témoins

```text
LOSSES
GAMES 300 TURNS 18621
STATUS {'agree': 7221, 'forced': 3406, 'compared': 6238, 'no_score': 1756}
all {'all': 18621, 'agree': 7221, 'eligible': 12099, 'gap': 524, 'forced': 3406, 'compared': 6238, 'no_score': 1756, 'mate_excluded': 1360} RATE 4.331
capture {'all': 4035, 'forced': 3290, 'agree': 563, 'eligible': 595, 'gap': 2, 'compared': 124, 'mate_excluded': 92, 'no_score': 58} RATE 0.336
end <=12 {'all': 5512, 'agree': 2534, 'mate_excluded': 1274, 'no_score': 389, 'forced': 666, 'eligible': 3183, 'gap': 199, 'compared': 1923} RATE 6.252
end <=12 capture {'all': 730, 'forced': 550, 'compared': 49, 'eligible': 85, 'gap': 0, 'mate_excluded': 90, 'agree': 126, 'no_score': 5} RATE 0.0
end <=12 quiet {'all': 4782, 'agree': 2408, 'mate_excluded': 1184, 'no_score': 384, 'forced': 116, 'eligible': 3098, 'gap': 199, 'compared': 1874} RATE 6.423
middle 13-24 {'all': 5960, 'forced': 1245, 'compared': 1743, 'eligible': 4017, 'gap': 275, 'agree': 2360, 'no_score': 612, 'mate_excluded': 86} RATE 6.846
middle 13-24 capture {'all': 1413, 'forced': 1245, 'agree': 137, 'eligible': 153, 'gap': 1, 'compared': 18, 'no_score': 13, 'mate_excluded': 2} RATE 0.654
middle 13-24 quiet {'all': 4547, 'compared': 1725, 'eligible': 3864, 'gap': 274, 'agree': 2223, 'no_score': 599, 'mate_excluded': 84} RATE 7.091
opening >=25 {'all': 7149, 'agree': 2327, 'eligible': 4899, 'gap': 50, 'forced': 1495, 'compared': 2572, 'no_score': 755} RATE 1.021
opening >=25 capture {'all': 1892, 'forced': 1495, 'agree': 300, 'eligible': 357, 'gap': 1, 'compared': 57, 'no_score': 40} RATE 0.28
opening >=25 quiet {'all': 5257, 'agree': 2027, 'eligible': 4542, 'gap': 49, 'compared': 2515, 'no_score': 715} RATE 1.079
quiet {'all': 14586, 'agree': 6658, 'eligible': 11504, 'gap': 522, 'compared': 6114, 'no_score': 1698, 'mate_excluded': 1268, 'forced': 116} RATE 4.538
CONTROLS
GAMES 100 TURNS 8143
STATUS {'forced': 1195, 'agree': 2780, 'compared': 3701, 'no_score': 467}
all {'all': 8143, 'forced': 1195, 'agree': 2780, 'eligible': 6207, 'gap': 116, 'compared': 3701, 'no_score': 467, 'mate_excluded': 274} RATE 1.869
capture {'all': 1489, 'forced': 1193, 'no_score': 34, 'agree': 224, 'eligible': 221, 'gap': 0, 'compared': 38, 'mate_excluded': 41} RATE 0.0
end <=12 {'all': 3768, 'agree': 1272, 'eligible': 3167, 'gap': 55, 'no_score': 107, 'forced': 240, 'compared': 2149, 'mate_excluded': 254} RATE 1.737
end <=12 capture {'all': 342, 'forced': 238, 'agree': 75, 'eligible': 57, 'gap': 0, 'compared': 18, 'mate_excluded': 36, 'no_score': 11} RATE 0.0
end <=12 quiet {'all': 3426, 'agree': 1197, 'eligible': 3110, 'gap': 55, 'no_score': 96, 'compared': 2131, 'mate_excluded': 218, 'forced': 2} RATE 1.768
middle 13-24 {'all': 2197, 'agree': 847, 'eligible': 1543, 'gap': 56, 'compared': 716, 'forced': 464, 'no_score': 170, 'mate_excluded': 20} RATE 3.629
middle 13-24 capture {'all': 543, 'forced': 464, 'agree': 68, 'eligible': 67, 'gap': 0, 'compared': 4, 'no_score': 7, 'mate_excluded': 5} RATE 0.0
middle 13-24 quiet {'all': 1654, 'agree': 779, 'eligible': 1476, 'gap': 56, 'compared': 712, 'no_score': 163, 'mate_excluded': 15} RATE 3.794
opening >=25 {'all': 2178, 'forced': 491, 'agree': 661, 'eligible': 1497, 'gap': 5, 'compared': 836, 'no_score': 190} RATE 0.334
opening >=25 capture {'all': 604, 'forced': 491, 'no_score': 16, 'agree': 81, 'eligible': 97, 'gap': 0, 'compared': 16} RATE 0.0
opening >=25 quiet {'all': 1574, 'agree': 580, 'eligible': 1400, 'gap': 5, 'compared': 820, 'no_score': 174} RATE 0.357
quiet {'all': 6654, 'agree': 2556, 'eligible': 5986, 'gap': 116, 'compared': 3663, 'no_score': 433, 'mate_excluded': 233, 'forced': 2} RATE 1.938
RISK DIFFERENCE LOSS-CONTROL all CI95(pp) 1.85 3.04
RISK DIFFERENCE LOSS-CONTROL capture CI95(pp) 0.0 0.87
RISK DIFFERENCE LOSS-CONTROL end <=12 CI95(pp) 3.29 5.83
RISK DIFFERENCE LOSS-CONTROL end <=12 capture CI95(pp) 0.0 0.0
RISK DIFFERENCE LOSS-CONTROL end <=12 quiet CI95(pp) 3.39 6.02
RISK DIFFERENCE LOSS-CONTROL middle 13-24 CI95(pp) 1.88 4.49
RISK DIFFERENCE LOSS-CONTROL middle 13-24 capture CI95(pp) 0.0 2.16
RISK DIFFERENCE LOSS-CONTROL middle 13-24 quiet CI95(pp) 1.9 4.63
RISK DIFFERENCE LOSS-CONTROL opening >=25 CI95(pp) 0.29 1.05
RISK DIFFERENCE LOSS-CONTROL opening >=25 capture CI95(pp) 0.0 0.89
RISK DIFFERENCE LOSS-CONTROL opening >=25 quiet CI95(pp) 0.3 1.12
RISK DIFFERENCE LOSS-CONTROL quiet CI95(pp) 1.96 3.2
```

## Sortie intégrale du rapport approfondi

```text
cases 463 games 300
all Counter({'mate': 179, 'stable_small_jass_margin': 111, 'not_stable_half_pawn': 95, 'stable_same_preference': 70, 'stable_opposed': 8})
first_half_pawn Counter({'stable_small_jass_margin': 92, 'not_stable_half_pawn': 72, 'stable_same_preference': 57, 'mate': 53, 'stable_opposed': 5})
maximum Counter({'mate': 172, 'stable_same_preference': 43, 'stable_small_jass_margin': 42, 'not_stable_half_pawn': 38, 'stable_opposed': 5})
first_nonmate_playable Counter({'stable_small_jass_margin': 40, 'stable_same_preference': 32, 'not_stable_half_pawn': 31, 'stable_opposed': 1})
end <=12 Counter({'mate': 158, 'not_stable_half_pawn': 27, 'stable_small_jass_margin': 23, 'stable_same_preference': 9, 'stable_opposed': 3})
middle 13-24 Counter({'stable_small_jass_margin': 70, 'not_stable_half_pawn': 52, 'stable_same_preference': 42, 'mate': 21, 'stable_opposed': 5})
opening >=25 Counter({'stable_same_preference': 19, 'stable_small_jass_margin': 18, 'not_stable_half_pawn': 16})
stable_same_preference N 70 unique games 66 median delta 1.42 1.72 0.985
EXAMPLE 130 False 37 B:W27,28,32,33,34,39,43,44,45,46,47,48,49:B1,3,7,8,9,10,14,15,16,18,19,25,36 15 20 0 0 0 7 11 0 0 0 -0.21 (-5.24, -0.23) (-5.54, -0.18) (-4.47, -0.17)
PV 47-41 36x47x41 28-22 47x40x33x34 22x11x7x8x9x10x18x19x20 16x7x11 45x34x40 7-12 32-28 1-7 39-33 7-11 46-41 11-16 44-39 14-20 34-30 25x34x30 39x30x34 12-17 33-29 17-21 27-22 3-9 22-18 20-25 30-24 21-26 41-37  /  43-38 19-23 28x19x23 14x23x19 46-41 11-17 41-37 9-13 33-28 17-21 28x19x23 13x24x19 38-33 10-14 45-40 24-30 33-28 1-7 48-42 8-13 28-23 18x29x23 34x23x29 30-35 40-34 7-12
EXAMPLE 50 False 77 B:W24,26,31,32,34,36,38,50:B6,11,13,14,15,16,17,45 17 22 0 0 0 13 18 0 0 0 -0.86 (-4.84, -1.3) (-5.36, -1.37) (-1.61, -0.92)
PV 31-27 22x31x27 36x27x31 14-19 34-30 19-23 30-25 13-18 26-21 11-17 21x12x17 18x7x12 38-33 7-12 33-28 23-29 24x33x29 6-11 33-29 11-17 29-23 17-21 23-19 21-26 19-14 15-20 14-9 20-24 28-23 12-17 9-4 17-22 27x18x22 24-30  /  31-27 18-22 27x18x22 17-21 26x17x21 11x13x17x18 32-28 6-11 28-23 11-17 34-29 16-21 38-33 13-18 23x12x18 17x8x12 36-31 8-13 29-23 14-20 33-29 20-25 31-26 25-30 24x35x30 21-27 29-24 27-32 23-19 13-18 19-14 32-37 14-9 18-23 9-4 37-41 4-31 41-46 31-22 46-37 22-33 37-41
EXAMPLE 23 False 85 B:W22,25,27,28,31,32,35,37,38,39,40:B10,13,14,16,18,19,20,21,23,26 23 29 0 0 0 20 24 0 0 0 -0.91 (-4.24, -0.95) (-4.73, -1.04) (-2.29, -0.7)
PV 40-34 29x40x34 35x44x40 20-24 39-34 24-30 34-29 10-15 25x34x30 14-20 44-40 19-24 29-23 18x29x23 34x23x29 24-30 38-33 30-35 40-34 20-25 22-18 13x22x18 27x18x22 25-30 34x25x30 35-40 18-12 40-44 31-27 44-49 23-18 49-35 12-7 35-2 7-1 2-19 18-12 19-24 28-22 24x31x33x37 27x36x31 21-27 22x31x27 26x28x31x32 12-7 28-33 7-2 33-38 1-40  /  40-34 10-15 38-33 15-20 34-30 23-29 28-23 19x17x22x23 30x8x13x24 29x38x33 32x43x38 21x41x27x37 8-3 26x37x31 3x15x17x20x37 41-46 15-20 14-19 20-47 16-21 25-20 19-24 20x29x24 46-10 39-34 10-4 34-30 18-23 29x18x23 4x49x18x43 47-29
EXAMPLE 107 True 60 W:W26,34,35,36,37,38,42,43,45,47:B2,9,11,12,13,19,20,22,23,27 37 32 0 0 0 43 39 0 0 0 -0.87 (-3.69, -0.89) (-4.13, -1.01) (-2.27, -0.28)
PV 9-14 32x21x27 22-27 21x32x27 23-29 34x23x29 19x39x23x32x42x43 45-40 20-24 47-42 13-18 42-37 18-23 26-21 14-20 40-34 39x30x34 38-33 11-17 37-32 17x26x21 32-28 23x32x28 33-29 24x33x29 35x15x20x30 32-38 15-10 38-43 10-5 43-49 36-31 26x37x31 5x41x37 33-39 41-23 2-7 23-28 39-43 28-33  /  12-18 34-30 20-24 39-33 23-28 45-40 28x39x33 38-32 27x38x32 42x44x38x39 22-27 44-39 18-22 47-42 13-18 39-33 18-23 26-21
EXAMPLE 16 False 85 B:W22,27,28,29,32,37,45,47:B3,4,12,13,14,16,21,26 3 9 0 0 0 14 19 0 0 0 -1.02 (-3.34, -1.25) (-3.74, -0.99) (-1.18, -0.61)
PV 45-40 13-19 29-23 19-24 23-18 12x23x18 28x10x14x23 4x15x10 22-18 24-30 18-12 30-35 40-34 9-14 12-7 14-19 7-1 19-24 27-22 35-40 34x45x40 15-20 1-23 24-30  /  29-23 4-9 23x14x19 9x20x14 28-23 20-25 45-40 25-30 47-42 3-9 42-38 9-14 38-33 13-19 33-28 12-17 22x11x17 16x7x11 27x16x21 19-24 32-27 14-20 28-22 30-34 40x29x34 24x33x29 22-17 33-39 17-11 7-12 11-6 39-43 27-22 43-49 6-1 49-44 1x18x12 44x17x22 18-13 20-25 23-18
stable_opposed N 8 unique games 8 median delta 0.865 0.995 -0.76
EXAMPLE 52 True 62 W:W25,26,33,34,36,37,38,39,42,43,48:B1,8,11,14,17,18,19,20,22,27,28 34 30 0 0 0 34 29 0 0 0 -0.82 (-1.89, -1.0) (-1.94, -0.99) (-0.28, -1.04)
PV 8-13 39-34 28x39x33 37-32 19-23 32x12x17x27 18x7x12 38-33  /  19-24 36-31 27x36x31 38-32 8-12 32x23x28 24-30 25x34x30 20-24 29x9x14x24 18x49x23x33x43 34-30 22-27 30-25 11-16 25-20 27-31 20-15 49-40 9-4 17-22 4x27x22 31x22x27 15-10 40-23 10-4 23x46x37 4x27x22 46-23 27-22 23-29 39-34 29x47x42 34-30
stable_small_jass_margin N 111 unique games 103 median delta 0.92 1.09 0.05
EXAMPLE 54 True 92 W:W25,35,36,37,39,43:B14,18,23,24,26,27 39 34 0 0 0 43 38 0 0 0 -0.9 (-5.18, -1.64) (-6.1, -0.85) (-0.65, -0.68)
PV 18-22 43-39 22-28 34-30 24-29 39-34 29x40x34 35x44x40 23-29 44-40 27-32 37-31 26x37x31 40-34 29x40x34 30-24 37-42 24-20 14-19 20-15 42-47 15-10 32-37 10-4 40-45 4-18 28-32 18-34 32-38 25-20 19-24 20x29x24 37-41 29-24 41-46 24-20 45-50 20-15 46-14 34-48  /  23-28 38-33 18-22 35-30 24x35x30 33-29 35-40 29-24 40-45 24-20 14-19 20-15 45-50 15-10 50x33x39 10-5
EXAMPLE 179 True 90 W:W16,21,26,35,38,40:B7,12,17,18,20,24 38 32 0 0 0 38 33 0 0 0 -0.31 (-2.81, -0.29) (-3.02, -0.35) (-0.08, -0.17)
PV 18-22 40-34 20-25 35-30 24x35x30 34-29 35-40 29-24 40-44 24-19 22-27 19-13 27x38x32 13-8 12x3x8 21x1x7x17 44-50 1-6 38-42 26-21 50-45 6-50 42-47 16-11 25-30 11-6 45-1 50-44 30-35 44-49 47-24 21-17 24-2 17-12 1x23x12 6-1 23-45 1-6 45-12 6-22  /  18-23 40-34 20-25 35-30 24x35x30 33-29 25-30 29x18x23 30x39x34 18-13 17-22 13-9 39-44 21-17 22x11x17 9-3 12-18 3-12 18-22 12x1x7 11-17 1-34 44-49 34-39 35-40 26-21 17x26x21 39x6x22 40-45 6-50 26-31 16-11 31-36 11-7 36-41 7-1 41-46 1-29 49-27
EXAMPLE 59 True 72 W:W15,25,30,36,37,43,46,47:B3,4,9,11,12,14,22,27 43 38 0 0 0 46 41 0 0 0 -0.98 (-3.53, -1.21) (-3.9, -1.3) (-0.24, -0.28)
PV 22-28 47-41 27-32 38x27x32 28-33 37-31 33-39 27-21 11-16 41-37 16x27x21 31x22x27 39-44 36-31 44-49 31-26 49-44 30-24 44x11x22 24-20 12-17 37-31 11-2 46-41 2-35 15-10 4x24x10x20 41-36 14-20 25x14x20 9x20x14 31-27  /  12-18 37-31 18-23 47-42 23-28 42-38 11-17 31-26 3-8 43-39 8-13 38-33 13-19 41-37 19-23 37-31 9-13 39-34 28x39x33 34x43x39 14-19 43-39 13-18 30-24 19x30x24 25x34x30 27-32 34-30 22-28 30-24 32-38
EXAMPLE 36 False 81 B:W27,32,33,34,35,37,39,47:B9,12,14,15,16,19,21,26 14 20 0 0 0 9 13 0 0 0 -0.95 (-2.36, -1.6) (-2.58, -0.45) (-0.64, -0.6)
PV 34-30 20-24 30-25 9-14 47-41 12-18 39-34 18-23 33-28 24-29 35-30 29x40x34 30-24 19x30x24 28x10x14x23 15x4x10 25x45x30x40 4-9 27-22 9-13 45-40 21-27 22x31x27 13-19 31-27 19-24 32-28 24-30 37-32 26-31 27x36x31 30-35  /  34-29 15-20 33-28 19-24 39-33 12-17 29-23 13-19 47-41 20-25 41-36 14-20 23x14x19 20x9x14 27-22 25-30 22x11x17 16x7x11 28-23 30-34 23-18 21-27 32x21x27 26x17x21 37-32 24-29 33x24x29 34-39 24-19 17-22 18x27x22 39-43 27-22
EXAMPLE 184 False 67 B:W25,26,32,33,38,45,47,50,K35:B1,6,10,14,15,16,17,21,22,23,27,34 6 11 0 0 0 1 7 0 0 0 -0.99 (-2.69, -0.86) (-3.01, -1.18) (-0.55, -0.77)
PV 33-29 34-39 29x18x23 22x13x18 35x2x13 39-43 38x49x43 27x38x32 2-8 1-7 8-24 7-12 24x42x38 12-18 42-29 18-22 29-23 21-27 23-41 27-31 26x37x31 22-27 45-40 17-22 40-34 11-17 41-46 27-32 37x28x32 22x33x28 46-23 16-21 23-32  /  35-13 7-12 33-28 22x42x28x38 13x30x27x34x42 21-27 32x21x27 16x27x21 50-44 27-32 44-39 32-38 30-35 6-11 35-2 11-16 2-13 23-28 45-40 28-33 39x28x33
```

## Code : controls.py

```python
"""Equivalent 100ms first-pass analysis of all 100 non-loss controls."""
import analyze as a
import match as m
import json,random,os,fcntl
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
P=a.P
# Some non-losing games produce a Hub "done" without a move, e.g. terminal child.
# Keep the exact timing/history protocol; treat this as no score, not a zero value.
# Original stage1 had no such exceptions. Record the raw output to audit.
import shlex,time
def eval_scan_safe(b,initial,hist):
    b.send('new-game');t0=time.monotonic();c0=b.cpu()
    b.send('pos pos='+initial+(' moves="'+ ' '.join(hist)+'"' if hist else ''))
    b.send('level depth=64 move-time=0.1');b.send('go think');lines=b.wait('done')
    wall=1000*(time.monotonic()-t0);cpu=b.cpu()-c0
    final=dict(t.split('=',1) for t in shlex.split(lines[-1])[1:] if '=' in t);info={}
    for l in lines[:-1]:
        if l.startswith('info '):info.update(t.split('=',1) for t in shlex.split(l)[1:] if '=' in t)
    if 'move' not in final:
        return dict(move='',nodes=0,depth=0,score=0,wall=wall,cpu=cpu,pv='',no_move_raw=lines)
    return dict(move=final['move'],nodes=int(info.get('nodes',0)),depth=int(info.get('depth',0)),score=float(info.get('score',0)),wall=wall,cpu=cpu,pv=next((x for x in reversed(lines) if ' pv=' in x),''))
a.eval_scan=eval_scan_safe
def worker(core,gs,oo):
    j=m.Jass(core);s=m.Scan(core)
    try:
        path=P/f'controls_{core}.jsonl';done=set()
        if path.exists():
            for line in path.read_text().splitlines():
                r=json.loads(line);done.add((r['id'],r['white']))
        with path.open('a',buffering=1) as f:
            for g in gs:
                if (g['id'],g['opt_white']) in done:continue
                r=a.scan_game(j,s,g,oo[g['id']]);r['score']=g['score']
                f.write(json.dumps(r,separators=(',',':'))+'\n');f.flush();os.fsync(f.fileno())
                done.add((g['id'],g['opt_white']));print('CTRL',core,len(done),len(gs),g['id'],g['opt_white'],flush=True)
    finally:j.close();s.close()
if __name__=='__main__':
    gs=[json.loads(l) for f in ('games_2.jsonl','games_3.jsonl') for l in open(f)]
    gs=[g for g in gs if g['score']!=0];assert len(gs)==100
    random.Random(20261227).shuffle(gs)
    oo={o['id']:o for o in json.load(open('openings.json'))}
    lock=open(P/'controls.lock','w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    with ThreadPoolExecutor(4) as ex:
        fs=[ex.submit(worker,c,gs[i::4],oo) for i,c in enumerate(a.CORES)]
        for f in fs:f.result()
    print('CONTROL COMPLETE',flush=True)
```

## Code : deep_report.py

```python
"""Stage 2 diagnostic: descriptive selected-case contrasts, not causal inference."""
import collections as c, statistics as st
from report import read,phase
def qpair(r,k):
    p,b=(r['results'][a].get(k,{}).get('q') for a in ('played','best'))
    return (p,b) if p is not None and b is not None else None
def cat(r):
    if any(v['terminal']!='-' for v in r['results'].values()):return 'terminal'
    ps=[qpair(r,k) for k in ('scan400','scan1200','jass1200')]
    if any(p is None for p in ps):return 'missing'
    if any(abs(q)>=90 for p in ps for q in p):return 'mate'
    d=[b-p for p,b in ps]
    if min(d[:2])>=.5:
        return 'stable_same_preference' if d[2]>=.5 else 'stable_opposed' if d[2]<=-.5 else 'stable_small_jass_margin'
    return 'not_stable_half_pawn'
R=read('deep')
assert len(R)==len({(r['id'],r['white'],r['ply']) for r in R})
print('cases',len(R),'games',len({(r['id'],r['white']) for r in R}))
print('all',c.Counter(map(cat,R)))
for label in ['first_half_pawn','maximum','first_nonmate_playable']:
    print(label,c.Counter(cat(r) for r in R if label in r['labels']))
for ph in sorted(set(map(phase,R))):
    print(ph,c.Counter(cat(r) for r in R if phase(r)==ph))
for group in ('stable_same_preference','stable_opposed','stable_small_jass_margin'):
    rr=[r for r in R if cat(r)==group]
    if not rr:continue
    print(group,'N',len(rr),'unique games',len({(r['id'],r['white']) for r in rr}),'median delta',*[round(st.median(b-p for p,b in (qpair(r,k) for r in rr)),3) for k in ('scan400','scan1200','jass1200')])
    # Illustrate playable cases, most serious deep Scan contrast first.
    rr=sorted([r for r in rr if r['root100']>=-1.5],key=lambda r:qpair(r,'scan1200')[1]-qpair(r,'scan1200')[0],reverse=True)
    for r in rr[:5]:
        print('EXAMPLE',r['id'],r['white'],r['ply'],r['fen'],r['played'],r['best'],r['root100'],*[qpair(r,k) for k in ('scan400','scan1200','jass1200')])
        print('PV',r['results']['played']['scan1200']['pv'],' / ',r['results']['best']['scan1200']['pv'])
```
