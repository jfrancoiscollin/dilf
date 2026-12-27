# G5 — premier duel WDL et contrôle dense

WDL513 vs G04 : 180V/64N/156D sur 400 parties, +20.87 Elo IC95 [0;+41.89], 50 771 plies, 2 035 370 196 nœuds. Sans 7 paires plafonnées, +21.63 [+0.90;+43.43]. Gain encourageant mais borne principale touche zéro. Vérification des huit logs, hash modèles/binaire, paires/couleurs, 4 542 051 clés historiques G0–G4 et six fichiers d'ouvertures antérieurs sans collision canonique. SHA vérification e8b92fd2cb66034f4bc3d861bcef938e007781eca6f1f85ad5080ae4466fc995. Réplication de 400 parties seed2027060522 lancée, même poids, nouvelles ouvertures, compiler ensuite résultat groupé par paires. Aucun G05 officiel à ce stade.

## Valeur dense
6 900 racines, 5 279 train +768 val numériques (853 écartées du signal auxiliaire, pas du train WDL). 438 567 350 nœuds de labellisation. Toutes traces/hashs, sélection et absence intersection parties 780 précédentes vérifiées. 8k vs 80k : accord du meilleur coup 62.15% train, 62.63% val ; écart absolu moyen 26.41/28.90cp, médiane 10/11 ; >50cp 821/129. Une recherche dix fois plus longue change donc le choix dans environ 37–38% sur ce panel, sans préjuger qu'elle est toujours meilleure. Alpha calibré sur train=1.31902, CE réelle WDL .285187 vs .292727 à alpha1. SHA vérifié labels c24f36b5ec2c853d9d7895e91ca26b0d06c526f419a098e7ae7f1432d961417e.

| seed | WDL regret brut/clip/NLL/CE | DENSE25 |
|---|---|---|
| 531 | 4.672 / 2.045 / .226948 / .263539 | 2.373 / 1.687 / .228383 / .262685 |
| 532 | 4.866 / 2.060 / .227812 / .264262 | 3.478 / 1.746 / .228594 / .262977 |
| 533 | 3.896 / 2.000 / .227506 / .263728 | 4.015 / 1.672 / .228806 / .262842 |

Deux candidats qualifiés selon le critère annoncé, 531 retenu (regret −49.2%, tronqué −17.5%, CE valeur −0.324%, NLL +0.632% par rapport au jumeau). G04 regret 2.463, 1.687 clip, NLL .232649, CE valeur .262860 ; le gain relatif au jumeau est très supérieur au gain contre G04. Attention : les 67 racines conservatrices déjà utilisées sont du **développement**, pas de test neuf. Les 768 racines denses val sont distinctes des 780 parties précédentes. Les six hashes modèles/parité et 7×67 traces native et regrets recalculés ; vérification SHA 926ecca16718986e3dabd10167fcdb94e7a310e7197ece181635ec0f833856ab.

Triangle 3×400 parties avec 200 nouvelles paires, seed 2027060540, DENSE531/WDL531/G04 à 80k profondeur max12. Lancement automatiquement après la réplication WDL afin de ne pas multiplier les workers. Exclusion directe des historiques G0–G4, toutes ouvertures antérieures, racines et alternatives des labels propres épars et racines denses. Aucune conclusion Elo avant résultat. Aucun filtrage qualité ou professeur externe ; champion inchangé.
