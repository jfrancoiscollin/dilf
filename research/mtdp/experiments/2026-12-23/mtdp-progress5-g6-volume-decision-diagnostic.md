# MTDP — G6 : dose d'apprentissage et pertinence des décisions (28/12/2026)

## Conclusion

Le doublement des nouvelles positions admises (71 660 → 143 321) n'apporte pas de gain Elo statistiquement établi. Le meilleur parent expérimental reste G5 LONG ; aucun remplacement du champion ni filtrage des données. Dans le diagnostic de 96 décisions, 40/48 positions de prise n'avaient qu'un coup légal, très instructif sur le biais d'une sélection basée sur la seule rareté des motifs. La rareté reste une mesure de couverture, non une mesure de qualité ou de valeur pédagogique.

## Protocole et vérification

- G5 propre, modèle gelé 292953d613984cab7597ca2198dcb55097dc304ab7439473e4d6af7c53dc4cff, obtenu dans la lignée partie de poids nuls. Aucun professeur externe.
- 256 000 positions fraîches, 9 717 parties, 141 plafonnées, 1 062 532 demi-coups, 8 084 046 975 nœuds. 105 781 V / 45 518 N / 104 701 D, selon le trait.
- Corpus commun 389 302 positions ; union des historiques réservés 851 804 clés. Source et historique vérifiés ; 143 321 nouvelles positions admises, 5 930 parties, contre préfixe 71 660 (2 979 parties). Même distribution de génération, préfixe imbriqué déterministe par partie, même base, même WDL, même L-BFGS 400 itérations ; coût de génération partagé, pas une comparaison du coût de génération.
- HALF 460 962 et FULL 532 623 entrées cumulées ; les deux solveurs atteignent la limite d'itérations (gradients 0,000263 et 0,000183). Objectifs d'entraînement différents par taille du corpus ; ne pas comparer leur valeur brute comme qualité hors échantillon.
- 200 paires fraîches par contraste, couleurs inversées, 80k nœuds, D12, plafond 300. Contrôle indépendant de 18 806 492 traces, 32 anciens pools, 88 739 positions de labels et 9 641 traces de rollout.

| Comparaison | V/N/D | Elo [IC 95 % apparié] | Elo sans paires plafonnées |
|---|---:|---:|---:|
| FULL – HALF | 172/61/167 | +4,34 [−13,90 ; +23,49] | +2,73 |
| HALF – G5 | 176/46/178 | −1,74 [−21,74 ; +18,26] | −5,43 |
| FULL – G5 | 175/55/170 | +4,34 [−15,65 ; +24,36] | +3,70 |

Pas de preuve d'un effet nul, ni d'un plateau définitif. Un gain modeste reste compatible avec ces intervalles. Aucun G6 sélectionné.

## Nouveauté marginale

Fréquences natives exact-fold, activation de motif non nulle dans chaque phase de pondération ; le signe n'importe pas pour la couverture. Les 4 comparaisons ont été reproduites indépendamment.

| Lot | Coordonnées inédites | Activations inédites | Activations totales | Part |
|---|---:|---:|---:|---:|
| HALF vs G5 | 8 594 | 11 056 | 1 144 936 | 0,966 % |
| Deuxième moitié vs G5 | 8 358 | 10 660 | 1 144 624 | 0,931 % |
| FULL vs G5 | 15 654 | 21 716 | 2 289 560 | 0,948 % |
| Deuxième moitié vs G5 + HALF | 7 060 | 8 798 | 1 144 624 | 0,769 % |

La deuxième moitié apporte 20,4 % d'activations inédites de moins que la première, à même taille ; la couverture continue toutefois à croître. Descriptivement, le taux de nouveauté des prises est plus élevé que celui des coups calmes dans chacune des phases (ouverture 2,89 % vs 0,51 %, milieu 3,00 % vs 0,72 %, finale 1,12 % vs 0,22 %). Une prise obligatoire sans alternative n'est pas une décision discriminante, mais peut rester utile pour l'évaluation statique.

## Diagnostic décisionnel : 96 positions réelles

Échantillon équilibré, 8 positions par strate phase × prise/coup calme × moitié du classement de rareté, 96 parties distinctes ; choix déterministe sans WDL (seed 2027064901). Le rejeu légal préserve ouverture générée, historique, horloge et action. Même G5 gelé, recherches non sélectives sur chaque enfant à D6/D8, plafonnées à 1,6M par enfant ; 17 921 292 nœuds. État de décision : NA si un seul coup légal ; UNKNOWN si terminal/mate/incomplet ou aucun meilleur coup commun aux deux profondeurs ; stable sinon. Les gaps et regrets en cp sont des proxys et non une vérité stratégique. Les 96 identités et les résultats des deux recherches sont vérifiés indépendamment.

| Cohorte | N | Forcé NA | Invalide/incomplet | Classement instable | Stable | Regret ≥30 cp aux deux | Marge ≥30 cp aux deux |
|---|---:|---:|---:|---:|---:|---:|---:|
| Prises | 48 | 40 | 4 | 0 | 4 | 0 | 0 |
| Coups calmes | 48 | 0 | 7 | 16 | 25 | 0 | 4 |
| Rareté faible | 48 | 18 | 10 | 5 | 15 | 0 | 1 |
| Rareté forte | 48 | 22 | 1 | 11 | 14 | 0 | 3 |
| Total | 96 | 40 | 11 | 16 | 29 | 0 | 4 |

Parmi les prises, 22/24 à rareté forte contre 18/24 à rareté faible sont forcées. L'échantillon est équilibré par construction, donc ces taux ne sont pas une estimation populationnelle ; faible puissance. Sur les seuls coups calmes, rareté élevée = 11/24 classements instables contre 5/24 faible. Ne pas traiter une incertitude de recherche comme une gaffe. Aucun regret stable >=30 cp n'est observé, mais 27/56 décisions non forcées restent inconnues : impossible de conclure à l'absence de gaffes.

## Suite

Extension D10 sur les 56 décisions non forcées, y compris les inconnues, puis prototype d'évaluation de trajectoire complète (qualité, exploitation, résistance, conversion, stratégie distincte). Ni la profondeur ni la rareté seules ne sont un score. Les exemples FMJD restent un référentiel stratégique diagnostique séparé, jamais des labels d'entraînement de la lignée pure.

## Artefacts reproductibles

Base expérimentale restart-context-20261227. Manifeste de données vérifié : 29f922ccaf92658f9670f290e5702aa0ea37825179f30b00494ba58dbe491e60. Fits : f2e5a0f79a3586139ae5e300a0e5eeac5c27d8fbbddaf595cc7eb9f59f003b93. Duels vérifiés : f1bb007a3b9ba11610fb1ff310d78b7e2c4caa35997871eb5064d7e92c852e6f. Nouveauté vérifiée : 40bb712af498efe7fe46b5098dc3ea0d888aedf8ceddea90ac54554a1ae76b50. Diagnostic vérifié : 4b19aa38b5b193710a4829ffadd4df24dbeac0c6b9b0928e94f57483586a70ea.
