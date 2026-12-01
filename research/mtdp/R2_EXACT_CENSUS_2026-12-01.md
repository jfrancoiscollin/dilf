# Recensement exact des positions Jass du 1er décembre 2026

Les deux inventaires publiés au commit de données `4ae90c3932f7cb0a10b5df27cfbd73cd220b6139` contiennent 96 objets positionnels. Le traitement intégral a authentifié les deux manifestes et les objets, parcouru 30 160 183 lignes et accepté chacune au contrôle structurel. Une clé de 33 octets conserve quatre damiers de pièces typées et le joueur au trait. Le CRC distribue les écritures temporaires entre fichiers, puis la comparaison porte sur la clé complète. Aucune symétrie ni étiquette de score ne fusionne deux positions.

| Mesure | Compte |
|---|---:|
| Positions distinctes | 16 185 662 |
| Occurrences au-delà de la première | 13 974 521 |
| Occurrences excédentaires au sein des fichiers, sommées | 4 081 920 |
| Excédent restant entre fichiers après dédoublonnage interne | 9 892 601 |
| Clés présentes dans plusieurs fichiers | 5 103 774 |
| Clés communes aux deux inventaires | 27 122 |
| Clés qui disparaissent en retirant f2m.raw, turnover1to1 et m2.fit | 0 |

Les 6 000 000 de lignes de ces trois dérivés peuvent être écartées pour une étude de couverture exacte. Il reste 24 160 183 observations et 7 974 521 occurrences au-delà de la première. Leur origine (répétition de jeu, ouverture, extraction ou copie) reste à établir. Dédupliquer ou exclure des fichiers change la pondération et peut perdre des métadonnées et des étiquettes. Aucune mesure de force, de fréquence par partie ou d'équivalence de décisions.

## Sous-ensemble de couverture vérifié sur le reçu

Après retrait des trois dérivés, ordonner les 93 fichiers par nombre de clés distinctes décroissant, puis par nombre de lignes croissant, inventaire et chemin. Garder un fichier sauf si son intersection avec un fichier déjà gardé égale son nombre de clés distinctes. Les intersections sont exactes et comptent des clés. Avec les 61 fichiers gardés ci-dessous, 23 551 875 lignes suffisent pour retrouver les 16 185 662 clés. C'est un sous-ensemble suffisant, sans revendication de minimalité. Les fichiers sources restent archivés.

Indices gardés du JSON : 0, 2, 4, 5, 6, 8, 10, 11, 12, 14, 15, 18, 19, 20, 22, 27, 28, 29, 31, 36, 37, 39, 41, 42, 43, 44, 46, 49, 50, 52, 53, 54, 58, 59, 62, 64, 65, 66, 68, 69, 71, 72, 74, 75, 76, 77, 78, 79, 80, 82, 85, 86, 87, 88, 89, 90, 91, 92, 93, 94, 95.

| Fichier omis | Témoin gardé | Clés contenues |
|---:|---:|---:|
| 73 | 64 | 37026 |
| 16 | 39 | 37012 |
| 38 | 75 | 36972 |
| 45 | 29 | 36947 |
| 56 | 11 | 36927 |
| 7 | 80 | 36895 |
| 48 | 41 | 36891 |
| 17 | 69 | 36840 |
| 81 | 49 | 36840 |
| 24 | 19 | 36839 |
| 1 | 14 | 36833 |
| 26 | 50 | 36818 |
| 23 | 27 | 36813 |
| 33 | 53 | 36801 |
| 25 | 42 | 36764 |
| 67 | 46 | 36690 |
| 40 | 8 | 1215 |
| 51 | 8 | 1197 |
| 61 | 8 | 1196 |
| 55 | 8 | 1179 |
| 60 | 8 | 1173 |
| 34 | 8 | 1166 |
| 9 | 8 | 1150 |
| 57 | 8 | 1144 |
| 84 | 8 | 1144 |
| 32 | 8 | 1143 |
| 21 | 8 | 1140 |
| 63 | 8 | 1117 |
| 35 | 8 | 1116 |
| 83 | 8 | 1116 |
| 13 | 8 | 1113 |
| 70 | 8 | 1091 |

## Reproduction et suite

[Exécution](https://github.com/jfrancoiscollin/dilf/actions/runs/46740710844), code `755f8c85463091cb6e24d0a6d889edc35295eb41`, artefact 15538216107. ZIP téléchargé et contrôlé (SHA-256 `07116a23e46f11580a34319cd68ec646af5b01d6ad65e8085e1b8b80238b5ba5`). [Reçu JSON complet](validation/r2-exact-census-2026-12-01.json), SHA-256 `081cfa9bf32e413fd7819d7be1093d2c65489bf8229af0d72680315a17fb0757`. Les paires absentes du tableau des intersections ont une intersection nulle. Lancer `python -m research.mtdp.r2_exact_census snapshot-data/data/r2_positions exact-census.json` depuis la branche de recherche.

Prochaine question : après exclusion des trois dérivés, quelle part des répétitions est concentrée sur quelques clés très fréquentes, par nombre total de pièces ? Le nombre de pièces est observable et ne donne pas le numéro de coup. Conserver les fréquences et distinguer l'absence de provenance par partie. Toute comparaison de meilleurs coups reste un volet indépendant.
