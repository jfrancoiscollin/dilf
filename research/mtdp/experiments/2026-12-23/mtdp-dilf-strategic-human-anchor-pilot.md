# MTDP — premier étalon humain stratégique DILF

26 décembre 23h07–23h13, avec accord de JF. Sur ordinateur cloud, sans interrompre V8 PC. Source S3.Strategy.pdf blob Git 1c232200b8a961454baba4d4d0bbbf9749533041, extrait textuel local vérifié. Référence RC2 conservative driver_label_snapshot SHA256 562d216953f67a4cc0a5487ac2f0b696a07e93f86adeb5602d3deff0aa90a721, CURRICULUM SHA256 319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1. Jass driver native génération FMJD, max capture, masque capturé, promotion; historique exact à partir de la position initiale. À partir du PDN imprimé, seules transitions légales uniques par départ/arrivée/type/masque sont admises (PDN abrégé n'identifie pas chaque trajet alternatif vers un même état). Arrêt si ambiguïté. Toutes les valeurs des enfants comparées à la même profondeur, signe racine inversé, TT enfant vidée et paramètres prudents. Il s'agit de référence de recherche sélective prudente à profondeur finie, pas de minimax certifié, ni vérité de l'annotation humaine.

## Échantillon humain gelé avant scores
Source pages physiques PDF 2,13,16,27,30,38. Six jeux complets publiés (674 demi-coups, 104/105/125/112/97/131), 17 coups commentés : 13 appréciations positives, 3 négatives, 1 descriptive, 16 calmes. Aucun score extrait de source comme donnée moteur. Annotation paraphrasée et numéros de décision ci-dessous, sans publication des parties complètes.

| PDF | Tour côté | Thème | Annotation | Regrets cp H4/6/8 | H10/12 |
|---|---|---|---|---|---|
|2|8 W|semi-fourchette|négatif|0/3/9|12/7|
|2|12 B|semi-fourchette|positif|0/0/0|0/0|
|2|26 B|semi-fourchette|positif|13/14/7|4/9|
|2|32 W|semi-fourchette|négatif|0/0/6|0/0|
|13|12 W|centre|positif|5/4/4|3/4|
|13|17 W|centre|positif|9/4/2|7/6|
|13|22 W|centre|positif|18/5/15|12/16|
|13|36 W|centre|positif|0/0/2|0/0|
|16|5 B|centre/aile|négatif|11/24/20|14/13|
|16|29 W|centre/aile|positif|19/3/3|0/0|
|27|14 B|attaque aile|positif|34/24/19|12/11|
|27|33 B|attaque aile|descriptif|64/26/14|7/6|
|30|11 W|Roozenburg|positif|40/0/1|40/6|
|30|23 W|Roozenburg|positif|20/3/0|0/0|
|38|24 W|bande|positif|0/0/0|0/0|
|38|26 W|bande|positif|10/1/0|0/0|
|38|30 W|bande|positif|54/43/33|18/21|

H4/6/8 : 495 recherches complètes numériques, 8 660 184 nœuds, temps CPU 1,453 s, 9/13 positifs à ≤10cp aux deux grandes profondeurs, 2/3 négatifs aussi. Classe C4≤10cp et séparation robuste ≥30cp au même couple H6/8 : 0/16 racines calmes. Le critère de séparation ne suffit pas à ce budget. Suivi diagnostique même cohorte (consommée), protocole gelé C4 ≤10cp et mêmes 30cp à H10/12 : 330 recherches, 247 855 175 nœuds, CPU 45,357 s, aucune profondeur incomplète ni mate, stderr uniquement 330 lignes MTDPHINT instrumentées. 9/13 positifs near-best aux deux, 1/3 négatifs near-best, aucun négatif ≥30cp persistant. Uniquement 1/16 calme atteint séparation persistante ≥30cp. Aucun renversement de rang fort de ≥30cp aux trois horizons. Ne pas retuner seuils sur ce petit pilote. Ces valeurs cp non calibrées ne donnent pas Q score espéré.

## Témoin concret
PDF38 Baljakin–Bobkov (2011), 26e blanc, après préparation de l'occupation de case 27. État (trait blanc, historique reconstitué) W:W28,32,33,35,37,38,39,43,44,45,47,48:B3,6,9,10,12,13,14,17,18,19,24,36. Matériel 12 vs 12, 12 choix. Trois alternatives dans C4 : 39–34 et 44–40 score -7, 32–27 score -17. H10 : -43,-43,-9 ; H12 : -52,-52,-11. Donc gain relatif 34/41 cp de la décision documentée, meilleure légale aux deux profondeurs. Pas de preuve gain final ni indication que toutes les alternatives humaines sont mauvaises ; ceci est un témoin concret d'une classe apparemment équivalente à horizon court qui se sépare à plus long horizon. Préparation 24→26W décrite par l'auteur, 32–27 occupe le centre de l'aile.
 
## Contrôle des descripteurs DILF sur les mêmes trajectoires
8 modules exacts de develop authentifiés, import local sans modification : pedagogy/game.py blob f86e31d7b2e89ce0cc6a5f62db6c2728702e832e, types.py fb44de3de62ba88b209f9141ce49efc0181a91f3, protocols.py 7d3b051bf78e9d940b1726ade2d50661d11e1e0d, material 1c507ce91a6b7e3894fce2946f2d751544ca03aa, geometry 8c78756e448c00b12f740cc962ea6ff61250aa05, mobility abe9b49a0b045b4a325bc2e992f16cb324fb549f, structure 3151c166ce079d4ae9958ff47689418741875df1, formations 447ff7cab0540b64cd8c6bd48404d297e1751c1d. 17 couples snapshots avant/après 5 demi-coups, trajectoires 674. Fonctions sans moteur : mobilité absente (0 placeholder, ne pas interpréter). Cas intéressant : S3 PDF30 décrit attaque Roozenburg achevée après 12W avec avant-poste 24. DILF identifie outpost24 mais fonctions formations retournent classique_blancs et ghestem_blancs, pas roozenburg_blancs, parce que signature {28,32,37} manque28. Inversement signature roozenburg peut apparaître dans partie centre (PDF13). Il faut stratifier reconnaissance de plan par occupation + soutiens + restrictions des réponses et évolution, puis valider sur exemples indépendants ; ne jamais compter présence d'un triplet comme qualité du jeu. PDF38 contrôle case27 après 26W, le détecteur d'avant-postes ne le classe pas outpost (important de distinguer contrôle/occupation stratégique vs définition étroite de pion avancé). Code DILF inchangé.
 
## Suite 
Holdout de nouvelles parties DILF (ne pas réutiliser ces 6 et leurs positions en confirmation), thèmes classique/wing control/défense plus positifs et négatifs explicitement commentés, ancrer motifs sur des transitions descriptives et même référence H4/10/12, calibration train-only ou pas de note Q globale. Sélection de cas score-blind. Mesurer aussi descripteurs robustes couleur et contre-exemples, coût/coverage. Si H12 n'est pas discriminant pour stratégies fines, tester une référence indépendante Scan à budget borné et comparer, ne pas gonfler aveuglément profondeur. V8 PC continue. Aucun entraînement/filtrage avant plateau selon JF.

Reproduction : local mtdp_quality_sources_20261226/pilot; PLAN SHA d161175f3dc142a8ccf727b3d595f299ea2edf9713dcfa0ec14be2713d62043b ; replay.py c062069fe051a89bb8d2f1c4064b839d8e0675d9d153080699c923c7183a2445 ; label.py 7e8f0921a9b613f3c80cc9f42ef8511d64b58e99fa8568770ae8bedb3705c03a ; labels.json 741e2cb1be3ebddbad5b363c59d9bf175648bcfd6d0132de6c584ae6d01bf9a1 ; summary.json eb3122a38421ab4eb0a97cb0ab5b4f4e52f302a7107470eaaaa9bb7bdff1dd31 ; DEEP_PLAN 977ec7e7c7547a9650fb05d62c9998b7a871d1cb70bcb8fb7e26ea0f9f958eab ; deep.py 73bcfb6a4de6a9d29ceff2e32df969fa462a59a4d4b58d7289ed56f8ef15ba23 ; deep.json 18b0bedb3ee9f6f5e7f4fd9e144ac055373edd8921811da87aaf0cf0f002b162 ; deep-summary.json 68b95048f02f3c2281729c454549612b2e4216af24c2b8bb319e5a3daa802543 ; trajectories.json 0048dc9a15866dd375872b8c6affc4076ce5ebe888e1497fb6999210d3b48a6e ; dilf_features.json e47b4e83e60d0829f6ebd0111aa9846faa429309ddc675bacd873250b66cf08b.
