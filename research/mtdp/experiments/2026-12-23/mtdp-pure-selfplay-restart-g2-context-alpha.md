# MTDP — Deux nouvelles lignées G2 et premier diagnostic CONTEXT-α

27 décembre 2026, 18h36. Objectif JF : apprendre mieux, plutôt qu'augmenter le volume ; vérifier si l'effet contextuel à l'amorçage persiste et établir un cadre de dose variable.

## Deux corpus endogènes, mêmes volumes et budgets
G0 commun réellement généré à zéro, deux G1 distincts. Chaque G1 a généré 128k positions own self-play (8×16k, 8k nœuds, mêmes graines et random openings que WDL-G1), aucune donnée de l'autre branche. 
- CTX1 : 4 327 parties, 112 caps censurés, 548 877 plies légalement rejoués, 4 168 828 068 nœuds ; raw 53 891 V/20 541 N/53 568 D. Retenues train67 773, validation11 282, test13 106. Cumul train 103 772 (67 773 propres G1+35 999 G0).
- RICH : 4 406 parties, 97 caps, 544 579 plies, 4 138 050 156 nœuds ; raw 53 245 V/22 127 N/52 628 D. Retenues train69 268, validation11 696, test13 170. Cumul train 105 273 (69 268 propres G1+36 005 G0).
Audit et reconstruction exacte des fichiers train par clés canoniques disjointes des holdouts et dédup chronologique, sources own-only. Fit G2 identique à WDL-G2, zero-init L-BFGS100 .0001 L2, exact-fold/tempo, 70% WDL terminal +30% OOF contexte dans chaque branche ; test scellé non lu pour fit et sélection. Native parity0, val NLL CTX1 parent .379012→.300669, RICH .394398→.334096. Les cohortes de validation sont distinctes : ne pas comparer leur NLL brute pour choisir branche.

| branche | gen manifest | audit | fit | weights G02 |
|---|---|---|---|---|
| CTX1 |6a7330b1391a4e682ca72a648c8952879633d5513097aa25e54728609c8a1214|1a4e2f02580a28a5b23b4ad36b273fba370606dd2ef7b9a911b0141b3eb8dc40|e10777783b784259b6f82c1ffaee068460040e607077847410780cc6956c8521|4e44b5c212447ea772239c032c71337fcd6e71a84a445890c74e6618a2381f17|
| RICH |6ff546fd9351e65ebd079a73f927a2c61a4a380f97ec4d7964d5fec72e9f7a72|79c1670c42531814c46afff18ad9f72fb526a949c3adc1eff3955f95f3503479|6a19512d146d3f35b36955c5130fc196a25ffe575d3c9927e1f7ef6a1471187f|0b87653782269b106eb06e525c2e1341307795bdab216321724c6a61b7396bff|

## Résultats force, 2 000 parties
200 ouvertures nouvelles, couleurs inversées, même binaire recherche fixe 80k/D12 cap300, bootstrap 20k par paire. Pool 6f708b07c48eb299a795663eae2f46df8d794ed6e88eb19b50c44b213fdb27fa. Toutes empreintes, stats, raw corpus, provenance/constitution cumul et absence de recouvrement contrôlées indépendamment : 14 412 505 trace rows (dont deux branches), 17 autres pools, 88 739 labels. SHA verified-g2.json 32a4129663d49cd507d3a1a9e5b71bfa0494116897452c029d8c24b304d46c49.

| Contraste | V-N-D | Elo [IC95%] | Hors paires plafonnées |
|---|---:|---|---|
| CTX1-G2 vs WDL-G2 |176-45-179|−2,61 [−25,23;+20,87]|−0,91 [−23,68;+22,77]|
| RICH-G2 vs WDL-G2 |173-51-176|−2,61 [−24,36;+19,13]|−3,68 [−25,78;+18,40]|
| RICH-G2 vs CTX1-G2 |161-50-189|−24,36 [−48,08;0]|−23,68 [−48,52;+0,91]|
| CTX1-G2 vs CTX1-G1 |307-37-56|**+256,16 [+223,69;+292,96]**|+264,40 [+227,56;+305,15]|
| RICH-G2 vs RICH-G1 |263-43-94|**+156,60 [+127,96;+186,25]**|+159,86 [+128,85;+193,45]|

Les deux nouvelles lignées progressent fortement en absolu relatif à leur parent, mais l’avance G1 de +110/+116 vs WDL a disparu à G2. On ne peut attribuer cela au contexte seul (les corpus ont désormais divergé). Le G1-shuffle isolera alignement vs simple lissage dès bootstrap ; le G2-dose à données fixes isolera la cible de la lignée. Aucune raison de promouvoir RICH, ni de générer à l'aveugle un million.

## CONTEXT-α: diagnostic réel du support de répétitions
Formalisme de mtdp-context-alpha-decision-safe.md. Analyse du train CTX1 G0/G1 uniquement : positions canoniques et parties admises dans train cumulé, même génération, fold OOF, clock et epoch exploration min(ply,60), jeux distincts. Aucun label holdout ni état absent du train utilisé. Cette approximation ne garantit pas l'historique exact; on cherchait au moins 3 jeux indépendants par groupe. Sur 104 639 occurrences admises (39 361 unadmitted games exclues), 104 626 groupes distincts, **un seul** groupe de 3 jeux (G0 finale), insuffisant pour estimer A/B ou alpha par phase. SHA alpha-diagnostic/report.json 8373fa0a3859f90b39533ad1d23e194d84f25aa01808cc32dc6534aca134b79c. Résultat négatif utile : un corpus dédupliqué même grand ne suffit pas à identifier bruit et biais du WDL conditionnel; il faut des continuations contrôlées. Ne pas utiliser le plug-in de cette seule finale.

## Deux nouveaux protocoles (séquentiels)
1. **G2-dose** : CTX1 branch seule, exactement 103 772 positions train, mêmes poids nuls, L-BFGS100 L2.0001, aucun nouveau selfplay ni professeur. Contrôle alpha0 WDL sur **même corpus** (pas le WDL G2 d’une autre politique), dose fixe .10, dose génération .30 G0/.10 G1, comparées au G2 CTX1 .30 existant. Mapper et cibles OOF exacts reconstruits à partir des coefficients et folds, vérifier target historique modulo 1e-7. Hypothèse exploratoire fixée avant duels, pas estimation optimale : lisser les données G0 très bruitées davantage que G1. Six contrastes directs (toutes paires), 2400 jeux, mêmes ouvertures neuves seed2027060705,80k exact, guard inclut traces propres branches et pools précédents. Pas de promotion sur NLL. Fit script b1839a2bb21aba0e9a7b5b48428e6020d5eec09f54bf3edd13616e1b5d473e3f, duel14385251d9d4aebfcbe62210d7cb9af4df396a88bbba92db74cb01a1247ea6e5, pipelineea77656406586ffbd7d02aa642b3d16697272f51de2f2bf0c8e21de86ae67b8b. Attente fin G1-shuffle, aucun calcul concurrent inutile.
2. **CONTINUATIONS** faisabilité: 18 racines score-blind issues du train propre CTX1 (3 par phase et génération G0/G1, jeux distincts), 8 continuations indépendantes chacune = 144, poids gelés correspondant à génération (G00 4k/eps20, CTX1-G01 8k/eps10), random legal exploration décroissante60, seed indépendant, aucun professeur. Source bitboards exacts, état réinitialisé clock0/histoire vierge ; ne pas prétendre évaluer le vrai état historique complet. Le seed-file ne contient que les propres positions sans labels (score0, wdl0), chaque appel N=1, sample-initial, random opening0, seed-frac100. Contrôler exactement racine/clock, trace 1 jeu, budget, outcome terminal et cap censuré. Pour chaque racine toutes 8 résolues, estimer variance des Y, B corrigé (m−meanY)²−var/8 avec contexte OOF, par groupe/phase; si cap, borne mean [sumY−caps,sumY+caps]/8. Taille de cohorte miniature : **pas de choix alpha automatique**, aucun entraînement à partir de ces trajectoires. Peut informer dimensionnement pilote ensuite. Script c14fc83a13929a34c12b7ba81670c9f7f647fa228a9ae8151bb36ac0d693ee1b, attend fin dose.

G1 causal shuffle déjà en cours pour distinguer lissage vs alignement, puis dose, puis faisabilité ; user priorise formalisme et apprentissage, champion G05 et Curriculum inchangés. Aucun filtre qualité avant validation.
