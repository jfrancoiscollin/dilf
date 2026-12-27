# MTDP autonome : benchmark Curriculum, poids des nulles, priorité apprentissage (27 déc. 2026)

## Benchmark direct demandé par JF
Modèles G05 autonome SHA f5b7015116f48670723f7a4e8542ea45c2fafba58692f209a479e7f9df2067ce, Curriculum champion 319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1. Même exécutable weight_duel f88d8232c928b41ff8d4ac162ad4c2c65768008bf1d7af306c15d51dfcbe009f, 80 000 nœuds/coup exact, profondeur 12, plafond 300, 400 nouvelles ouvertures appariées, graines 2027060660, couleurs inversées. Le modèle Curriculum n'est jamais utilisé comme professeur, uniquement benchmark. Trajectoires intégrales historiques d'entraînement Curriculum non accessibles pour attester une disjonction absolue ; nouveau pool random distinct des données propres, des recherches et des pools de test locaux.

G05 : 227 V / 94 N / 479 D sur 800 parties, score 34,25 %, **−113,29 Elo [−129,95;−97,60]**. Hors paires plafonnées, 379 paires : −111,38 [−128,38;−94,88]. 97 395 plies, 3 947 601 837 nœuds ; score blanc32,75%, noir35,75%. Recalcul indépendant des scores, bootstrap 20 000 par paire et hashes. Pool SHA 19c373f929a9dba2dcb8f2dc0594456c2a167960a9b5bbcccbca5de5ab59e273, manifeste fe928d7901831f7a58e7807fdfe6eae6cb2e45c1f4550222f8781fe452b87d28. Ce n'est pas directement comparable aux anciennes expériences de transfert V8/T1, ni Elo absolu.

## Leçon du biais des nulles
Pondération conditionnelle par phase et WDL sur corpus train pur identique, rapports vérifiés. Poids moyens1, ESS1 448 934, pas de rééquilibrage artificiel ni suppression de parties. Candidate SHA4d4d90afaad62f0a7281284ae68b5f1708a08e3b996d2d0f85b1bb0fce3cbffb, parité 1cp, NLL native de validation .23127 vs G05 .22709, témoin .22222, validation très appauvrie en nulles.

| contraste | V-N-D | Elo [IC95%] | hors paire plafonnée |
|---|---|---|---|
| pondéré vs G05 |162-55-183|−18,26 [−38,37;+1,74]|−19,74 [−40,56;+0,94]|
| pondéré vs WDL non pondéré|166-53-181|−13,03 [−32,23;+6,95]|−12,81 [−33,01;+8,23]|
| WDL non pondéré vs G05|183-56-161|+19,13 [+0,87;+37,49]|+16,47 [−2,74;+35,78]|

200 paires/400 parties par contraste, mêmes ouvertures; aucune amélioration de la correction pondérée, ne pas promouvoir. Même WDL non pondéré vs G05 pool précédent (0 Elo) + pool courant : 800 parties, **+9,56 [−4,78;+23,49]**, hors plafonds 378 paires +9,19 [−5,06;+23,47]. Plateau plausible mais petit gain non exclu; on ne retune pas la correction sur le même lot.

Draw pool SHA e80d63fab40dea24477b78dc10a9ddc37d593f164e3d2e1ec964067f58ee907f. Fit SHA a01762a662783ec6dc8beb2504e31dfea57b67b54f9ba8aad2a37f8c02b33334. Aucun poids de production changé.

## Différence de recette et priorité de JF
D'après docs/experiments/L3_CURRICULUM_PROMOTION_20260815.md, JASS_MEGACORPUS_ABCD_PROTOCOL_20260814.md et jobs/tools/l3_replay_context30_targets.py : Curriculum entraîné 4M MEGA_FULL puis recentré 2M CURRENT, cible historique CTX1 : 0,70 WDL terminal + 0,30 WDL conditionnel (11 composantes, cross-fit 5 folds game-disjoint 20260811, ridge 1e-4, Newton 50, uniform). Student logistic exact-fold tempo-stage, L-BFGS 1e-5, prior mean C. G05 = résultat terminal seulement, optimizer Adam et régularisation différentes. La cible historique peut être reconstruite à partir de la seule lignée autonome sans Curriculum comme oracle. JF 17h19 oriente priorité sur l'apprentissage plutôt que volume, 17h25 suggère optimiser CONTEXT_30 à partir du scoring multidimensionnel.

### Pilote C30 propre en cours
Même 1 718 533 positions train, 66 063 parties propres exactes reconstruite provenance, 5 folds disjoints, WDL terminal black POV. Deux cibles (0,7 outcome+0,3 context conditionnel) alignée et mélangée à l'intérieur de génération/fold/WDL, 105 groupes, marges du target exactement identiques, 99,9862% des cibles différentes, moyenne |diff| .068387. Aucune donnée extérieure, aucun test lu pour apprentissage. Contrôle fit même G05, même seed2027060612, 4800 updates, mêmes indices, 512 batch Adam LR.001 L2delta .002. Modèles C30-aligned SHA80e31252e48a73afc4ea703ee0512a85a4077cece208d296b31c73a3352f0a3b parité0, C30-shuffled 063452a2d28c0d23696c73520dc21d9afcdb84d281190b32221625e2e9a0e286 parité1cp. Native NLL val brute .22249/.25859 (WDL .22222), pas de conclusion de force ni sélection. 1200 games (aligned vs G05, vs WDL témoin, vs shuffled), nouvelle ouverture seed2027060650; 400 jeux par contraste. Si gain de force confirmé vs G05 et WDL et effet aligné/shuffle, réplication nécessaire. 

Cibles rapport fef844926aaef2c3a676e72012a11501aac109f449125fb308bee10c55c99ea9, fit de3d571305f540b303be0ba1877148f84124d143de6c839a0789dbe0e9721e34, vérification 1801ad6a8783bae9d82305c2c58825555106d8d6c4cf8cc5977b89a9cf118bd3. 

### Enrichissement contextuel à tester
Diagnostic séquentiel sur corpus train seul, mêmes folds/pondération/ridge, CTX1 11 features comme témoin; CTX2 natif 30-dim phase/tactique (mobilité légale, captures, promotion, pions bloqués, contrôle du centre/ailes, mobilité dame sûre) et concaténation CTX1+CTX2. Même régression OOF, contrôle MSE/NLL global et par phase, écart apparié par partie + IC cluster. Ce sont des signaux descriptifs de potentiel, pas des preuves d'Elo ni critère automatique de promotion. Script pure_mtdp_context_rich_diagnostic.py SHA13ae61a920e287b9c541f74d4a9a8cd763f8f908bd12b07a741545678d797738. Aucun modèle/inférence changé par le diagnostic.

Pont scoring multidimensionnel: ne pas transformer une note arbitraire /100 en WDL. Trois ablations : cible conditionnelle enrichie par descripteurs du présent; pondération d'exemples selon intérêt pédagogique validé; objectif auxiliaire de décision et de trajectoire. Les résultats futurs des positions peuvent fournir des cibles, jamais des features inférence ni un raccourci de fuite d'issue. Couverture/NA/incertitude par acteur et phase. Les corpus FMJD restent diagnostiques, pas de labels injectés dans la lignée pure. Évaluer les gains de décision à budget réel et Elo apparié répliqué. Champion Curriculum et G05 inchangés.

## Résultats finaux et suite à 17h40
Vérification indépendante draw + benchmark : 13 301 551 lignes trace, 13 autres pools, 88 739 labels ; rapports/poids/parties/openings et stats réconciliés, verified-draw-benchmark.json SHA38db29f6467b099fc2113d1804bbc203d4d775c1ce9b7cc237237908da5ca21b. 

| C30 aligné vs | V-N-D | Elo [IC95%] | hors paire plafonnée |
|---|---|---|---|
| G05 |179-50-171|+6,95 [−16,52;+29,60]|+3,64 [−20,03;+27,34]|
| WDL pur |174-50-176|−1,74 [−21,74;+17,39]|+2,76 [−17,48;+23,01]|
| C30 mélangé |188-66-146|+36,62 [+16,52;+56,96]|+36,17 [+15,72;+57,82]|

1200 jeux vérifiés, 13 301 551 traces, 14 pools, 88 739 labels, mêmes 200 paires nouvelles. SHA pool fa636744e06709ee80ec4df45be80733138e678d79f78f80ad62e4e56ebe18e8, rapport verified-context30-duels.json 74bce3f6ade823014e5725210176d302044a9867a36b12bbeb3e785432e449df. **L'alignement apporte un signal relatif au shuffle; C30 seul n'améliore pas le WDL pur ni G05 de manière établie.** Ne pas surinterpréter un témoin volontairement dégradé. Pas de G06 adopté.

Diagnostic riche terminé. CTX1 MSE OOF .32825593, NLL .31492084 ; CTX2 MSE .31546495, NLL .30357154 ; combinaison 41 composantes MSE .31539632, NLL .30356807 (−3,92 % MSE vs CTX1). Écart −.0128596 [−.0133058;−.0124135] estimation normale cluster par 66 063 parties ; trois deltas phases négatifs, −.0175812/−.0125682/−.00809193. Tous folds convergés (gate vérifiée lors de génération cible). Le choix combiné n'est pas une preuve d'avantage sur CTX2 seul, différence très petite ; sélection exploratoire documentaire sur le train OOF, critères de passage gelés au vu du résultat CTX2 préliminaire et avant la fin du calcul combiné, aucune sélection sur force ou val/test. 
Rapport diagnostic 609e4a7117229b3d482fd3345653da1207e6541bc7530e76c27627d1962f2816, choix/cibles add02229af6ec5c1942cb7fed54afc7b502830f5c705145ceaacf78670d21b43, aligned f23783170ede54e5b35d3aa8185e28449d84abacdd986e3610cbcdfcff32dbab, shuffled 1437c5d23955416da723ff7c7c2d2c479ad717ab29082680e3c967966fe2198e. Same alpha .3, matching seed/group shuffle preserving target marginal, same G05 and local train, 4800 updates. Pipeline lancé pour 1 600 jeux appariés (rich vs G05, WDL, CTX1 historique et shuffled), nouvelle graine 2027060640, budget 80k exact D12 cap300. Scripts targets 8d1fb65f8c3c75c7ef5ff5b8ffdab001fa4b74aca5cb9704e80d8dcc80aae909, fit f1236dd1854e9e6edb234790970269447073ae4088d122df28546df4d0f05d48, duels d1c861bb263614d311adbe48a1a4c3ea6d0213ae20fb360a8ab43b20591f5e3a, pipeline 76ee97df17e21d17cf661e437fb99dd12974349556719a04698f925d7780608c. Toujours aucun scoring qualité appliqué, aucun poids extérieur. 
