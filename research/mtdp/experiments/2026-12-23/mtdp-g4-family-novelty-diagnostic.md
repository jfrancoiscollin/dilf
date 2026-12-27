# G4 autonome — premières mesures de redondance de l'auto-apprentissage

## Conclusion provisoire (27 décembre 2026, 23h34)

L'hypothèse de JF sur les rendements décroissants reçoit un premier appui descriptif : le quatrième lot de self-play contient encore **95,4 % de positions brutes d'entraînement canoniquement nouvelles**, mais seulement **2,24 % des activations de coordonnées de motifs natifs sont inédites** par rapport aux générations précédentes. Ce taux était de 19,39 % puis 4,45 % aux deux lots précédents, malgré un volume brut d'entraînement doublé au quatrième lot. La nouveauté géométrique d'une position entière et la nouveauté des motifs appris ne sont donc pas équivalentes. Cela ne prouve pas encore que les motifs récurrents soient inutiles, que les poids soient maîtrisés, ni que diversifier le self-play accroisse l'Elo.

## G3 V2 : clôture de la validation de force

1 200 parties au total, 200 paires/contraste, nouveaux départs disjoints, 80k/D12/cap300, même 175 454 positions, poids initialisés à zéro, limite L-BFGS400, alpha .30.

- V2 contre V1 : 177 V/60 N/163 D, +12,17 Elo [-7,82 ; 33,11], hors caps +12,54 [-8,96 ; 34,14].
- V2 contre WDL : 172 V/59 N/169 D, +2,61 [-19,13 ; 24,36], hors caps -2,82 [-25,40 ; 19,74].
- V2 contre fixe : 161 V/75 N/164 D, -2,61 [-24,36 ; 18,26], hors caps 0 [-21,98 ; 21,98].

Aucun gain de force propre au V2 démontré à cette génération, malgré la réduction de MSE/ log-loss. Le gradient final .00125486 reste supérieur à gtol .0001 : limite 400 itérations, pas convergence certifiée. Rapport indépendant SHA b1d9c2fc1077531049cb5562505013ef279728d48fe09025a906af573d891ac6, 14 966 039 traces, 26 autres pools, 88 739 labels, 9 641 traces rollout ; modèle 02bf0c03848165ba4fe1e08d25702dd3b50a424e247f9a429a0cb28179f588fc. On ne promeut pas le modèle en production. Une branche exploratoire G4 laisse V2 produire ses propres parties (générations 0 à 2 identiques à la branche CTX400, G0 exactement nul et aucun professeur).

## Résultat G4 : jeu réellement autonome

256 000 positions brutes, 8 885 parties, 220 plafonnées non utilisées comme labels ; 1 089 318 demi-coups, 8 321 179 703 nœuds, seed 2027061900 + i, 8k nœuds/coup, epsilon10 décroissante60. 144 405 positions d'entraînement admises, 22 437 validation, 22 184 test ; audit légal complet. Sur 192 000 brutes réservées à l'entraînement, 46 440 rejetées pour collision de parties entières avec les historiques holdout, 1 155 dédupliquées après exclusion ; ne pas assimiler ces exclusions à une mesure de qualité. Corpus cumulatif 319 651 positions, 12 444 parties, train gen0 35 971 + gen1 67 650 + gen2 71 625 + gen3 144 405, 421 760 clés canoniques holdout exclues. Contrôle indépendant de chaque identité et résultat des lignes retenues par comparaison exacte JNNW/JSM2 et provenance, reconstruction de l'ordre cumulatif et cibles.

## Diagnostic de nouveauté par lot

Génération ci-dessous désigne le modèle générateur des positions, et non le modèle entraîné ensuite. La première mesure est le nombre de nouveaux états uniques canoniques (couleur et rotation) divisé par le nombre de lignes brutes du train, comparé à l'ensemble des états bruts d'entraînement des générations antérieures. Seconde mesure, coordonnées de motifs natives pliées exactement couleur/rotation et pondération de phase : occurrences à coordonnées jamais activées dans les lots admis précédents, divisées par les occurrences actives du lot courant. On compte les activations non nulles des deux phases, non les poids transformés ou la somme des amplitudes. L'analyse exclut les labels de test.

| Gen | Positions brutes train | États nouveaux | Part | Coordonnées nouvelles / activations inédites | Activations totales | Part inédite |
|---|---:|---:|---:|---:|---:|---:|
| G0 | 48 000 | 45 416 | 94,62% | 48 198 / 574 904 | 574 904 | 100,00% |
| G1 | 96 000 | 92 959 | 96,83% | 56 208 / 209 692 | 1 081 320 | 19,39% |
| G2 | 96 000 | 92 406 | 96,26% | 27 174 / 50 942 | 1 145 104 | 4,45% |
| G3 | 192 000 | 183 172 | 95,40% | 30 164 / 51 632 | 2 304 880 | 2,24% |

G2 puis G3 : malgré 2x positions brutes et ~2x activations, les nouvelles activations restent près de 51k. La fréquence des coordonnées dont le compteur d'occurrences antérieur est <5 passe de 35,57% G1 à 13,58% G2 à 7,74% G3 ; sous20 : 53,05% → 31,84% → 21,68%. Il reste une masse de motifs peu vus : ce n'est pas une saturation totale. Les parties de G3 retenues sont 5 422 ; la concentration de Kish des nombres de lignes/partie vaut 4 815,44 équivalents parties, simple indicateur de déséquilibre d'échantillonnage et non vraie taille d'échantillon statistique. La signification des motifs doit être évaluée séparément de leur fréquence, et les finales/structures tactiques et codage de dames ne sont pas entièrement résumés par ces motifs de pions.

Sources et reproduction : gen manifest fab0934f4453a7161986b958f804d8a3f43ca443539c71ccf9de0365b9399ed6 ; audit 14a99a0cb09ea4d15c47dabfa1c8fd2d7b6c3c4d425faa65d267dd8beea08020 ; verified-data SHA229ac5e73d67187d17bdddeb902776f3ae41db0d9a1099a7f8b665717a9f4c23 ; train0d44cb609d9cde7689e78e6ee8f16318606369b64c636af70c4f643c9cff8d3d ; feat c3bed769ba6a0741ada0dac90ee12509f539a830ae34e2be4b044aaa64fbe337 ; script de contrôle 640cbd18856d871646a24787a2d22a7fa27476429f7adde43dee657643400a69.

## Prochain test discriminant

- Hvolume : davantage de parties sous la politique actuelle, même distribution, mêmes paramètres. 
- Hdiversité : à coût de recherche comparable, autre distribution d'ouvertures légales/exploration ou variantes propres de la lignée, sans modèle externe. Comparaison exacte sur nouvelles ouvertures appariées, même budget d'entraînement, report W/D/L/phase et coûts.
- Mesurer non seulement la couverture native et la fréquence, mais descripteurs stratégiques contextualisés, difficulté des décisions (écart shallow/deep et regret confirmé avec la propre politique), résistance et exploitation. Cela ne signifie jamais automatiquement qu'une partie difficile améliore l'entraînement. Pas de filtrage arbitraire de parties par leur rareté ; tester un échantillonnage ciblé contrôlé et une évaluation indépendante.
- À volume maximal fixe, mesurer des sous-ensembles progressifs ou des lots complémentaires. Ne pas réutiliser les anciens pools d'évaluation. Comparer les gains marginaux en Elo et en coûts, plutôt que déclarer 1M trop faible sur une intuition.
- G4 recalcul de contexte et validation imbriquée sur le corpus cumulatif en cours ; native zero L-BFGS 400, témoins WDL et fixe ; tests avec propre G3 et historique G4. Pas d'augmentation aveugle de volume avant lecture du résultat.
