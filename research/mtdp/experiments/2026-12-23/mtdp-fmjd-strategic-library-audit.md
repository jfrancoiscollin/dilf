# MTDP — exploitation du corpus FMJD/DILF (26 décembre 2026)

## Inventaire authentifié
DILF develop tree 1bed9879887b22146cbe4d27e99133443a276ba7 : 53 PDF dans docs/corpus (59 PDF dans le dépôt entier). README annonce ~6 100 pages. 19 modules de prose indexée effectivement lus, 11 436 identifiants de passage distincts à l'intérieur de leurs modules (dont les trois Dubois perfectionnement sens du jeu : 395/340/332). Ce sont des sources documentaires, non des labels moteur. Le consumer draught-master possède déjà une bibliothèque de diagrammes (backend/strategy/position_library.json blob 78bcaaa310d04b456864b833aca3216ec92f2c9c, générée 4 juillet) : 5 096 entrées, 4 737 valides déclarées, 14 familles sources. 22 identifiants de diagrammes répétés (Springer). Les trois tomes Dubois apportent 873 entrées (854 valides déclarées), couvrant 24 thèmes dans les métadonnées.

## Audit mécanique indépendant
4 737/4 737 entrées déclarées valides ont été rejouées en FEN avec le moteur natif RC2 ; égalité du FEN canonique, du nombre de coups légaux et de l'indicateur de prise obligatoire avec les métadonnées. 4 220 états canoniques uniques (rotation 180° + échange des couleurs/trait), 517 doublons excédentaires, 37 entrées recoupent les trajectoires des 12 parties documentaires antérieures. Les 359 entrées déclarées invalides n'ont pas été réhabilitées. Une conformité de légalité **ne garantit ni la transcription ni le trait original ni le thème**.

## Audit du trait à partir des PDF originaux
Téléchargements exacts du dépôt avec SHA Git vérifiés :
- tome 1 : 139 pages, 66bd5f182e0cdb935d1573d0fb56241073991c3a
- tome 2 : 120 pages, eea9c1a230848efb1a9238f8907fab9609d9f735
- tome 3 : 116 pages, fad3b5c9c96961e7b3b1d465d536dccc1f4b45e9

Les 873 diagrammes du reader dérivé sont tous trait W. PyMuPDF extraction des images intégrées carrées 330×330 et des légendes ; échantillonnage centre des 50 cases noires, patch 15×15, vide uniforme ~192, noir moyenne <130, blanc >200 avec contraste. On s'abstient sur pixels ambigus ; aucun verdict sur distinction dame/pion par cette étape. Rattachement uniquement si occupation noir/blanc exactement identique à une seule image sur la page source et une seule mention explicite « trait aux blancs/noirs » à droite de cette image, à moins de 45 points de son sommet, pas plus de 5 points au-dessus. Aucune inférence depuis un score moteur.
- 782/873 correspondances uniques de l'occupation ; 91 sans correspondance (non résolues, pas nécessairement erronées).
- 470 légendes explicites candidates, dont 195 incompatibles avec le trait W stocké : T1 64/180, T2 74/161, T3 57/129. 4 conflits revérifiés visuellement (T1 p14 diagramme 3, p25 d2, p38 d2, p75 d2). 195 FEN à trait corrigé sont rejouables en RC2, 189 étaient valides déclarés initialement, 162 changent le nombre de coups légaux. Ne pas promouvoir les 195 comme tous vérifiés humainement ni modifier la bibliothèque source. Tout le corpus non confirmé reste en quarantaine pour les labels stratégiques.
- Exemple de métadonnée thématique incohérente : T1 p25 d2 stocké « centre sur la 6e rangée » alors que la page source est consacrée aux temps de réserve. Le thème du reader n'est qu'un index approximatif.

## Pilote documentaire 48 diagrammes — diagnostic, pas un score humain
Préfixation avant calcul : 2 racines distinctes par groupe source/thème (24), pages distinctes, 773 candidates calmes sans dame avec ≥8 pions de chaque côté, exclusion des 12 historiques antérieurs, tri SHA256 seed 20261226-fmjd-theme-v1. Aucun humain annoté par cette règle. Jass RC2 et Scan 3.1 à 50k/200k nœuds, diagrammes à historique vide, Scan sans livre/BB, thread unique, new-game. Jass all children H4/H10/H12 cap 1.6B total. 48 racines, 1413 appels enfants (1 stop), 500 298 630 nœuds, 114 s écoulées. Accord racine Jass/Scan 28/48 et 26/48. Ces chiffres sont exclusivement descriptifs sur le trait W nominal : 13/48 ont une légende candidate B, 17 W, 14 inconnues malgré occupation correspondante, 4 sans match image. **Ne pas réutiliser ces 48 comme vérité stratégique humaine.**

## Cinq ancres vérifiées directement sur page publiée
Avant les évaluations au trait corrigé : lecture image et commentaire, même FEN sauf trait si besoin, tous coups annotés légaux. Tableau des coups favorisés :
| Source T1 | Trait authentique | Coup | Thème original |
|---|---|---|---|
| p11 d1 | W | 39–34 | force du centre |
| p14 d3 | B | 17–22 | contrôle du centre |
| p25 d2 | B | 23–29 | temps de réserve, immobilisation |
| p38 d2 | B | 14–20 | grand triangle latéral ; 7–12, 7–11, 6–11 déconseillés |
| p75 d2 | B | 4–9 | double kerkhof |

162 recherches enfants H4/H10/H12, 36 556 205 nœuds, aucun stop ; 108 recherches Scan all children avec fermeture forcée via moteur natif, 11 662 816 nœuds, 5/5 numériques. Exact choix racine 50k Jass 2/5, Scan 3/5 ; 200k 2/5 chacun. Échantillon de découverte, non inférentiel. 3/5 coups du livre dans les 10 cp du meilleur Jass simultanément H10/H12 ; 3/5 dans .1 pion du meilleur Scan aux deux budgets.
- Drost–Andreiko (p25 d2, 38B), 23–29 réduit l'espace des Blancs et contraint les pions 38/42 ; Scan le choisit aux deux budgets et son all-children lui donne +.29 pion aux deux. Jass choisit 8–13 aux deux, H4 23–29 −32cp contre −14cp pour 8–13, H10 23–29 co-meilleur −12cp, H12 −11cp (meilleur −5cp). Cas pour distinguer la réserve de temps du rôle concret du coup.
- Grand triangle latéral (p38 d2), 14–20 au lieu de 7–11 : H4 −86 vs +7cp, H10 +2 vs −114, H12 −68 vs −114. Renversement persistant, H12 ne classe toutefois pas 14–20 meilleur. Scan all-children confirme 14–20 +.09/−.09 pion vs 7–11 −2.16/−2.16, 6–11 −3.64/−4.15, 7–12 −.61/−.87. Root Scan 200k choisit pourtant 7–12, Jass 14–20. Ne pas confondre search root sous budget et comparaison indépendante des enfants à budget par branche.
- Les exemples tactiques au sein de thèmes stratégiques ne prouvent pas un plan à eux seuls. Les évaluations moteur ne sont pas un oracle absolu.

## Plan de suite
1. Fiabiliser sources, trait, dame/pion, légalité des variantes, rattachement de la prose et thème par page avant de produire un registre annoté. État de confiance: occupation seulement, trait explicite candidat, confirmé par page, variante rejouée, puis label humain. Traiter les erreurs de provenance séparément de la qualité intrinsèque.
2. Exploiter les 11 436 passages avec source/page ; produire des ancres positives et négatives stratifiées par plan (centre, classiques ouverts/fermés, temps de réserve, Ghestem, enchaînements, Roozenburg, Keller, etc.), puis des contre-exemples. Priorité aux plans et à leurs trajectoires, non à une somme uniforme de features. Séparer par partie/ouvrage et exclure duplicats canoniques avant test. Les 5 témoins sont consommés.
3. Évaluer les moteurs par décision annotée, regret certifié et trajectoire ; publier couverture et abstentions, puis score Q descriptif. Rien ne permet encore de calibrer un score global de qualité ou d'affirmer un gain Elo. Ne pas modifier le self-play V8 ni filtrer l’apprentissage avant le plateau convenu avec JF.

## Reproductibilité
Cloud research scratch `mtdp_quality_sources_20261226/fmjd_library`. PLAN SHA256 bd6e9b9d4fb80510dd9806db42e4d2d42c4fe0546cc41e579f02fa07d4ca1b33 ; audit.json 8311a9112e10f0b98cad7808faba7b45340e5c14ed4aeaaf40ee5c8c3ff9689c ; diagram-audit.json bcee9da14fd0c728f45296d1b717eeaa410ab06c2803e42d693f526b7b560450 ; corrected-candidates.json fbb949ef39553162cbe03448afd7882385c255aaeb367b6481fa07628e994874 ; bench.json a6777ab7a0718b0a82bbbe952eecfa42137d6d46bdb913a975ab1c3efb7dd81c ; human/selected.json ed49079c9557d00d5457a0f135eafc9e702361ec2431db367f8deec112dfadc2 ; human/bench.json 2dff6a6dd5a8c485234d885188650d57aa8ab8b84c6325b90942be6938738ad5 ; human/scan_children.json b441f4724ec8c7adc148ff35b5b51b1dbe07a60a1263557784184f38bd3d3f78. Scripts audit.py, diagram_audit.py, corrected_audit.py, bench.py, human/prepare.py, human/bench.py, human/scan_children.py. Aucune modification du champion/production/V8.
