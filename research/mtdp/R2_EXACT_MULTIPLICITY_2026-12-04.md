# Q1 · Multiplicités exactes des positions Jass

Le calcul porte sur les deux manifestes publiés au commit de données
`4ae90c3932f7cb0a10b5df27cfbd73cd220b6139`. Les 96 fichiers positionnels
ont été authentifiés ; les trois dérivés ont été exclus du comptage des fréquences.
L'histogramme réconcilie **24 160 183 observations, 16 185 662 clés distinctes
et 7 974 521 répétitions excédentaires** sur les 93 fichiers retenus.

Les **161 857 clés qui forment le 1 % le plus fréquent** concentrent
**4 096 684 répétitions excédentaires (51,37 %)**.
Le seuil est de 9 observations ; 5 312 clés ex æquo à ce seuil
sont comptées. Le résultat agrégé ne dépend pas de celles retenues.
13 795 098 clés n'apparaissent qu'une fois.

Le reçu historique, recalculé en excluant les mêmes dérivés, permet un autre
découpage : 3 977 846 excédents à l'intérieur des fichiers ; 3 996 675
entre fichiers après dédoublonnage interne. Cette décomposition ne dit pas
si des fichiers partagent la même partie ou la même chaîne de génération.

## Répartition par nombre de pièces

| Pièces | Clés distinctes | Excédent | Part de l'excédent total |
|---:|---:|---:|---:|
| 38 | 142 826 | 592 200 | 7,43 % |
| 36 | 281 504 | 553 687 | 6,94 % |
| 34 | 356 496 | 520 959 | 6,53 % |
| 32 | 398 086 | 451 476 | 5,66 % |
| 4 | 667 024 | 413 162 | 5,18 % |
| 30 | 428 092 | 376 740 | 4,72 % |
| 28 | 449 444 | 322 466 | 4,04 % |
| 35 | 195 729 | 284 280 | 3,56 % |
| 26 | 474 021 | 283 006 | 3,55 % |
| 40 | 27 345 | 254 669 | 3,19 % |
| 33 | 246 851 | 242 440 | 3,04 % |
| 24 | 495 728 | 236 931 | 2,97 % |
| 31 | 275 607 | 215 951 | 2,71 % |
| 37 | 115 856 | 211 209 | 2,65 % |
| 29 | 300 262 | 195 372 | 2,45 % |
| 22 | 511 826 | 187 054 | 2,35 % |
| 27 | 319 164 | 180 803 | 2,27 % |
| 39 | 25 458 | 171 607 | 2,15 % |
| 20 | 530 565 | 170 558 | 2,14 % |
| 25 | 341 945 | 156 524 | 1,96 % |
| 23 | 374 605 | 145 630 | 1,83 % |
| 18 | 550 940 | 141 216 | 1,77 % |
| 21 | 405 348 | 137 609 | 1,73 % |
| 19 | 439 876 | 132 372 | 1,66 % |
| 16 | 572 000 | 129 924 | 1,63 % |
| 17 | 476 324 | 118 186 | 1,48 % |
| 5 | 797 776 | 115 518 | 1,45 % |
| 14 | 586 788 | 112 043 | 1,41 % |
| 15 | 518 392 | 111 380 | 1,40 % |
| 13 | 551 619 | 105 779 | 1,33 % |
| 12 | 601 661 | 105 705 | 1,33 % |
| 3 | 125 968 | 101 698 | 1,28 % |
| 11 | 580 097 | 96 534 | 1,21 % |
| 10 | 618 520 | 93 677 | 1,17 % |
| 9 | 613 162 | 89 344 | 1,12 % |
| 8 | 615 780 | 70 922 | 0,89 % |
| 7 | 546 155 | 63 820 | 0,80 % |
| 6 | 619 879 | 60 400 | 0,76 % |
| 2 | 6 943 | 21 670 | 0,27 % |

Une clé complète conserve les quatre damiers de pièces typées et le joueur au
trait. Pas de regroupement par symétrie ni de score moteur. Le nombre de pièces
n'est ni un numéro de coup ni une preuve de stade de jeu. Ces fréquences décrivent
le corpus assemblé, pas des probabilités par partie ou une équivalence décisionnelle.

## Reproduire

Depuis la branche de recherche avec les snapshots authentifiés :
```sh
python -m unittest discover -s research/mtdp/tests -p 'test_r2_exact_multiplicity.py'
python -m research.mtdp.r2_exact_census snapshot-data/data/r2_positions multiplicity.json --multiplicity
```

[Reçu JSON et histogrammes](validation/r2-exact-multiplicity-2026-12-04.json),
SHA-256 `e739f98c31f89cb0285bf549695f1807e5eb11ee814a09a3e01b4f3286512aa7`. Le recensement historique reste reproductible sans
`--multiplicity` et ses résultats ne sont pas modifiés.
