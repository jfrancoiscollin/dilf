# 28 décembre 2026, 06h30 — Incertitude statique : pilote à volume égal

## Protocole et provenance
Lignée autonome G5 LONG gelée (aucun professeur, poids externes, partie Curriculum ou Scan). 143 321 nouvelles positions propres admissibles, même base de 389 302 positions. Deux sélections de 71 457 nouvelles positions (460 759 par modèle) à quotas identiques par matériel exact, nombre de dames, WDL du trait, prise/coup calme et exploration. RANDOM = hachage déterministe (graine 2027064904); UNCERTAIN = plus petite valeur absolue de l'évaluation statique native du parent. 35 622 positions communes. Labels WDL inchangés. Incertitude = proxy, non difficulté décisionnelle intrinsèque. Média de |score| en cp : moyenne 313,374 →157,660, médiane 248→118, <=100cp 16 144→29 839. Concentration différente : 5 928 vs 4 811 parties, Kish des comptes 4 991,59 vs 3 276,90 ; effet de la recette, pas identification causale d'une dimension.

Les deux ajustements utilisent L-BFGS logistique depuis poids nuls, L2=1e-4, maxcor20, 400 itérations, gtol1e-4. Limite d'itérations atteinte ; norme gradient RANDOM 0,000379947, UNCERTAIN 0,000275385. Pas de preuve de convergence. Poids RANDOM 0aab8d46fe4a52af58f150fb96ec2f78ae8beb554c969fdf1cc0c301180220eb ; UNCERTAIN 1e6ad683addb93642dd13fd8d6b99c262da050b87b29990f3cfdf4379c5f3b68.

## Validation indépendante, 1 200 parties
200 ouvertures appariées par contraste, couleurs inversées, 80k nœuds, D12, plafond 300 demi-coups, graine 2027060723. Intervalles bootstrap par paire à 95 %.

| Duel | V/N/D | Elo [IC95%] | Hors paires plafonnées |
|---|---:|---:|---:|
| UNCERTAIN–RANDOM | 174/58/168 | +5,21 [−13,03; +24,36] | +3,68 [−15,64; +23,01] |
| RANDOM–G5 | 171/65/164 | +6,08 [−13,03; +25,23] | 0 [−19,63; +19,63] |
| UNCERTAIN–G5 | 176/62/162 | +12,17 [−6,95; +30,48] | +11,09 [−8,32; +29,64] |

Pas de gain établi, ni promotion. Vérification des hachages, des deux couleurs, du budget et des résultats, séparation des ouvertures avec 18 806 492 lignes de traces, 33 pools antérieurs, 120 185 positions annotées, 9 641 traces rollout. Manifest vérifié SHA256 51c715717fd7ae8339d87eae2002a5b764781f61038b217b6ec3777bbf43eb2b ; données 50ef6331a59ee0e0aff1d5fdfc4bf89b4bc0cf38341a15bd1afd3808f6dfb379 ; fit 6e0490475471733f7966cf8cb9801623ca50afc141f17690a51dbb34795866c5.

## Relation à la valeur décisionnelle
Sur 12 parties diagnostiques distinctes, 676 positions choisies par méthode, quotas identiques par partie, phase, prise et WDL. RANDOM : 270 décisions pertinentes, 300 stables ; incertitude : 244/285 ; résidu WDL réalisé : 295/325 ; nombre de coups légaux élevé : 256/303. AUC pertinence, moyenne par partie (11 parties évaluables), respectivement incertitude .370, résidu .486, branchement .793 ; AUC pooled .247, .693, .532. Échantillon petit, descriptif, sans p-value ; inconnues non assimilées à négatives, et résidu dépendant de l'issue. Aucun proxy n'est encore validé par le jeu réel.

## Suite
Test apparié du résidu |WDL−sigmoid(score/100)| activé automatiquement après résultat non significatif. 40 279 nouvelles positions/429 581 au total par bras, quotas exactement égaux pour chacune des 5 912 parties, matériel par tranche de quatre, dames, WDL, prise et exploration. Kish identique 4 376,969. Résidu moyen 0,162552→0,184427 ; les labels sont inchangés. L-BFGS même configuration, 1 200 parties nouvelles à la suite (graine 2027060724). 06h30 : premier fit en cours ; aucun résultat disponible. Aucun nouveau filtre de production.
