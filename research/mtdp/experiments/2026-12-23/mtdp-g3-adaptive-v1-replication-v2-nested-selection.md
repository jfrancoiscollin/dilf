# MTDP — G3 contexte adaptatif : réplication V1 et sélection imbriquée V2 (27 décembre 2026)

## Conclusion

Sur 3 600 parties appariées, le G3 adaptatif V1 dépasse le G3 historique de **+35,74 Elo [23,49 ; 48,37]**, mais ne dépasse pas statistiquement les témoins à corpus identique. Ce gain historique ne peut donc pas être attribué au seul contexte. Le V2 sélectionne les familles de critères sur le self-play, séparément par génération et phase ; il améliore l'erreur de prédiction hors-partie de 3,27 % par rapport au V1. La force en jeu réel reste à établir.

## 1. Réplication contrôlée V1

Même corpus propre 175 454 positions, 7 022 parties, zéro poids initiaux, L-BFGS 400 itérations, alpha .30, même moteur, contreparties à 80k nœuds et profondeur12, plafond 300 demi-coups, couleurs inversées pour chaque ouverture. Les deux pools sont séparés et absents des historiques de self-play. Première vague 200 paires/contraste, deuxième vague 400 paires/contraste ; 600 paires, 1 200 parties par contraste. IC95 par bootstrap apparié d'ouvertures (20 000 rééchantillonnages).

| Comparaison V1 | V/N/D | Elo | IC95 | Sans paires plafonnées |
|---|---:|---:|---:|---:|
| CTX30 fixe | 521/174/505 | +4,63 | [-7,24 ; +16,81] | +5,22 [-7,06 ; +17,82] |
| WDL pur même corpus | 514/171/515 | -0,29 | [-12,17 ; +11,59] | +0,31 [-12,02 ; +12,63] |
| G3 historique | 582/159/459 | +35,74 | [+23,49 ; +48,37] | +36,77 [+24,16 ; +49,80] |

Seconde vague seule : +0,434 (338/125/337), +2,172 (344/117/339), +38,373 (388/112/300). Une erreur de reporting (multiplicateur Elo 800 au lieu de 400 dans le générateur de réplication) a été détectée par la vérification indépendante ; scores, WDL, intervalles de score et ouvertures étaient exacts. Le vérificateur corrigé a calculé Elo = 400 log10(score/(1-score)) à partir des enregistrements bruts, conservant les manifestes originaux sans les modifier. Le rapport consolidé donne les seuls Elo corrects. 14 966 039 traces, 25 autres pools, 88 739 positions de labels et 9 641 traces de rollout examinés sans collision des ouvertures de réplication. Aucun changement de production.

Provenance :
- Modèle V1 56635512828f647d885e5210b9c0b42b35b0a013d42c1a30aa89733f976a3751.
- Modèles fixe 8b5cb103d92b6e88e99cce573b0cda8d264b69443fa869cf7ae8eddec92c742d, WDL e6bdf8fa90d0d22df6011d5c9256d3937fc53789f62aa12db4de8aab2e0ecb5a.
- Rapport natif consolidé SHA256 0c8a65c2d2c90cb1a37104e5d9031f5298e41acd0e24a1ebe74eca19d9c847ee.
- Seeds 2027060712 et 2027060713, pools b76dcafa0d063e90440060e765ee673cf6926b54db17c23a6566344c03f8233e et 5867b02db00043a0ed86de24b457e4baefa3cd358c92cfad08078c498011687c.
- Vérificateur corrigé SHA e0b8e8d62cc6b96bf46c2cd67ee88bdfdd776766e5bd5e485684eb8f5d417ea8.

## 2. Sélection adaptative des familles V2

Le V1 ajuste le contexte local CTX1 par génération et phase (fin <=12 pièces, milieu <=24, début >24), mélangé au contexte global avec lambda = n/(n+200) si au moins 100 parties d'ajustement, sinon global. Le V2 conserve le même contexte global, alpha=.30 et shrinkage, mais choisit le sous-ensemble local des composantes CTX2 à ajouter aux 11 de CTX1 : structure/promotion/centre/aile/blocage, tactiques (coups légaux, captures, longueur, coups forcés), dames (centralité/proximité/mobilité sûre/entraves), structure+tactiques, l'ensemble 41 ou base seule. Les descripteurs sont évalués à partir de la position (pas de résultat futur comme entrée moteur).

Cinq folds extérieurs par partie entière ; chaque fold exclu de tous les modèles et choix de variables. Trois folds intérieurs par partie sur le complément : chaque famille est évaluée face à la base avec un écran indicatif IC95 supérieur <0 de delta-MSE clusterisé ; choix du meilleur delta admissible, sinon base. Réajustement sur tout le complément extérieur, prédiction du fold extérieur. Les choix sont évalués en tant que procédure et ne lisent pas le corpus de test. L'intervalle de bootstrap clusterisé donne une incertitude descriptive sur les prédictions OOF (pas une preuve indépendante de l'incertitude d'un nouvel entraînement). Aucun score humain/Scan/Curriculum ni filtrage des parties.

| Méthode | MSE | Log-loss |
|---|---:|---:|
| Fixe 11 | 0,3586532745 | 0,3331048953 |
| Adaptative V1 | 0,3512312787 | 0,3199950495 |
| Adaptative V2 | 0,3397472779 | 0,3109224131 |

Delta MSE V2−V1 = -0,01148400079 [-0,01313328130 ; -0,00984898163], poids égal par partie -0,01120148724. V2−fixe = -0,01890599654 [-0,02140586245 ; -0,01654550931]. Réduction de 3,27 % MSE vs V1, 5,27 % vs fixe ; réduction 2,84 % log-loss vs V1, 6,66 % vs fixe. 45 modèles locaux extérieurs : famille complète 22, tactiques 12, structure+tactiques 9, base 2. Les données de la dernière génération favorisent surtout les descripteurs légaux/tactiques en début et milieu (4/5 folds chaque) ; toutes familles en finale (5/5). Ce résultat n'est pas une mesure de la qualité stratégique ou de la valeur minimax.

Le validateur indépendant a refait les 5x3 folds et tous les choix, contrôlé séparations de parties et coefficients, reproduit exactement prédictions V2, V1 et cible float32 (erreur max 0). Ainsi V2 franchit le seuil de validation native, pas le seuil Elo.

Provenance : rapport 1975fe0eb8cf7c438bc4c6137570438ce15b5f154bc3f179b5f09264a3427aff, vérification d1797fa8150b000fc4b33eb72418403861fc9599e8dea7eb13c99c5ff6abcc1f, cible 1feb6d3a53d984c0e458ae9c365b0b42a6e13858ac31c847fc34dcfd350d9ff3. Script de sélection 7b00bf6a1a30e6d77201e26f90b234fcefbdad97657412b9d45850586158d6b2 ; vérificateur 1d56c1b3c8d3116baf33370f76a31525f93fc38063035d8852a62b0339eade27.

## 3. Suite

Entraînement natif V2 à poids zéro sur les mêmes 175 454 positions en cours à 23h, même L-BFGS400, cible .70WDL+.30 contexte. Duels prévus : 200 nouvelles paires par comparaison V2−V1, V2−fixe, V2−WDL, seed 2027060715 ; audit indépendant et contrôle plies plafonnés. Aucune promotion avant les résultats. Si V2 ne démontre pas d'avantage de force, passer à un G4 autonome borné et conserver les témoins, plutôt que multiplier les comparaisons non concluantes. La priorité reste l'apprentissage, et le scoring multidimensionnel reste une piste séparée.
