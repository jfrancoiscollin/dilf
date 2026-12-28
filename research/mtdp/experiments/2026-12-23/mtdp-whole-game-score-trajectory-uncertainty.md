# MTDP — premier scoring par partie complète (28/12/2026)

## Résultat principal

Le prototype retrouve exactement les situations que l'on voulait distinguer : une erreur suivie d'une réponse proche du meilleur coup, ou d'une contre-erreur. Mais la profondeur de recherche change fortement la qualification : 15 des 24 erreurs initialement repérées restent des erreurs (≥30 cp) aux trois profondeurs 6/8/10. Cinq de ces erreurs sont suivies d'une réponse proche du meilleur coup, deux d'une contre-erreur. Ce sont des observations de l'évaluation de notre propre G5, pas des vérités minimax ni des preuves de qualité stratégique.

## Échantillon, décision et couverture

12 parties de self-play G5 autonome, distinctes des 96 parties du premier diagnostic, quatre dans chaque résultat blanc V/N/D, deux par moitié de longueur dans 40–160 demi-coups, seed 2027064902. Exact historique et horloge de chaque position rejoués, toutes les actions légales évaluées à profondeur 6 et 8 en recherche non sélective (plafond 1,6M par enfant), G5 gelé, sans professeur. 1 408 positions, 570 717 975 nœuds, vérifiées indépendamment.

- NA : coup forcé (192).
- UNKNOWN : terminal/mate/incomplet (312), ou meilleur coup non commun aux deux profondeurs (286).
- Stable (618) : regret ≥30 cp aux deux profondeurs = erreur (28), ≤10 aux deux = proche du meilleur (497), entre les deux = ambigu (93). Une décision est pertinente si l'écart meilleur–pire ≥30 cp aux deux (545).
- Exploitation : réponse immédiate à une erreur adverse, si elle est stable et pertinente. Résistance : choix pertinent avec meilleure valeur ≤−100 cp aux deux. Conversion : choix pertinent avec meilleure valeur ≥+100 cp aux deux. Succès si réponse proche du meilleur. Résultat final conservé séparément ; une réponse optimale peut rester perdante.

| Axe provisoire | Succès / opportunités scorables | Informations à garder |
|---|---:|---|
| Tactique | 497/618 proches du meilleur | 28 erreurs, 93 ambigus |
| Exploitation immédiate | 11/13 | 15 réponses à erreur non scorables sur 28 |
| Résistance | 145/188 | aucun verdict sur résultat évité |
| Conversion | 142/189 | aucune assimilation à victoire finale |
| Stratégie | non scorée | descripteurs de trajectoire ci-dessous |

La couverture des décisions non forcées est 618/1216 (50,8 %). Ne pas noter une partie faiblement couverte comme mauvaise. Pour les phases précoces (337 positions), milieu (532), finale (539), stables 176, 296, 146 ; les 292 inconnues terminal/mate/incomplètes de finale imposent un traitement spécifique. L'échantillon équilibré est descriptif et corrélé par partie ; pas une estimation populationnelle.

## D10 et exemples d'exploitation

Le diagnostic initial sur 96 positions avait donné 29/56 stables à D6/8, 25 à D8/10 et 18 aux trois profondeurs. Deux erreurs ≥30 cp à D8/10 étaient non confirmées à D6/8 ; profondeur et qualité ne doivent pas être confondues.

Dans les 12 parties, D10 ciblé sur 24 des 28 erreurs initiales (seed 2027064903), 18 réponses non forcées, 8 contrôles proches du meilleur et 8 instables, recoupements autorisés : 56 racines uniques, 101 590 036 nœuds. Vérification indépendante des actions et des trois horizons :

- Erreurs initiales : 18/24 stables aux trois profondeurs ; 15/24 erreurs confirmées aux trois, 9 non confirmées.
- Sur les 15 erreurs confirmées : 5 réponses proches du meilleur, 2 contre-erreurs, 4 réponses forcées non notées, 4 réponses inconnues.
- Exemple partie (shard 1, jeu 959), ply 16 : regrets 102/112/113 cp, la réponse 3/3/10, meilleure valeur de réponse 105/106/107 cp. Exploitation locale corroborée.
- Exemple partie (shard 2, jeu 245), ply 74 : regrets 86/105/98 cp, réponse 72/92/98. Contre-erreur corroborée. Exemple (shard 2, jeu 858) ply 28 : 50/54/62, réponse 56/50/42 ; le coup suivant répond à cette seconde erreur par 0/0/0. C'est l'intérêt de garder la trajectoire, pas seulement la moyenne.

Le terme « exploitation » reste limité à la réponse immédiate ; avantage durable et conversion restent à vérifier séparément. Ni cette mesure locale ni la rareté ne sont une preuve de valeur pédagogique.

## Seuils et stratégie score-blind

Sensibilité (près du meilleur / erreur / avantage en cp) : 5/20/75 produit 40 erreurs, 13/18 exploitations, 146/204 résistances, 132/199 conversions ; 10/30/100 produit 28, 11/13, 145/188, 142/189 ; 15/50/150 produit 14, 7/9, 122/148, 121/156. Les seuils demandent une calibration par phase et force.

Détection indépendante du score : centre symétrique (cases 12,13,18,19,22,23,28,29,32,33,38,39), liaisons diagonales entre pions, restriction des origines de coups légaux adverses. Seulement égalité de matériel en pions, sans dames, alternatives calmes non promouvantes. Une opportunité est un choix légal qui augmente le descripteur et un autre qui ne l'augmente pas.

| Descripteur | Opportunités | Augmentation choisie | Stables parmi augmentations | Erreurs corroborées D6/8 |
|---|---:|---:|---:|---:|
| Centre | 135 | 29 | 17 | 0 |
| Liaisons | 116 | 46 | 31 | 2 |

Sur 94 fenêtres de quatre demi-coups calmes sans promotion ni changement de matériel : 17 premières augmentations du centre persistent, mais seulement huit des deux décisions sont stables, six proches du meilleur. Liaisons : 30 premières augmentations, 18 persistent, 20 doublement stables, 12 doublement proches du meilleur, deux comportent une erreur. Les origines adverses diminuent dans 17 fenêtres, augmentent dans 19, restent égales dans 58 ; leur évolution dépend également de la réponse adverse. L'exemple (shard 4, jeu 87), ply 67 crée une liaison mais montre 58/35 cp de regret ; (shard 3, jeu 750), ply 37 crée deux liaisons pour 45/31 cp de regret. **Un motif géométrique désiré n'est pas nécessairement un bon plan.** Les concepts de la FMJD guident les opportunités, pas les labels d'entraînement.

## Prochain test d'apprentissage (en cours)

Le volume et la rareté seuls n'ont pas montré de gain. Tester l'incertitude statique comme proxy distinct d'information : score absolu du G5 gelé (plus proche de zéro = plus incertain), classement sans résultat réalisé, mêmes quotas selon nombre exact de pièces, dames (0/1/2/3+), WDL, prise/coup calme et exploration. Même pool 143 321, 71 457 positions de chaque arm, base 389 302 inchangée, deux apprentissages WDL à partir de zéro, même budget L-BFGS400 ; aucun label statique ajouté, nouvelle génération non nécessaire. Contrôle aléatoire : score absolu moyen 313,4, incertitude 157,7 ; |score|≤25 : 6 716 contre 12 466. Important : concentration par jeu différente (5 928 vs 4 811 jeux, Kish 4 992 vs 3 277), donc tout effet doit être compris comme effet de la recette de sélection, pas preuve causale séparée de l'incertitude. Une valeur statique proche de 0 n'est pas obligatoirement une décision difficile.

Artefacts : game-score-pilot/verified.json f94e581ecfdbdf47d60deb7e10739a83784555170bfd1a1a2609a3f0f6cd7bb2 ; game-score-depth10/verified.json 47041ffc6fa94351cfa9ba1c0686d877aa7780ff609445743f68b69bd6c6c51c ; sensitivity-structure.json 6a8dac416a7a73479dbe1bf87dfc2d6a7adeafc1bb225fd1fbfea04b83b52648 ; uncertainty-selection/report.json 7de25911de602d291d0f6c9a405f5896270c209b720f7249242a1c84969de494. Aucun filtrage de production ; aucun professeur.
