# MTDP autonome : l’importance de la cible dès l’amorçage (27 décembre, 18h06)

## Résultat candidat rich à G5 (lignée déjà avancée)
Même 1 718 533 positions train, G05 init, 4800 mises à jour Adam (graine 2027060612), 41 composantes de contexte OOF, alpha .30, témoin mélangé conservant les marginales. Modèle aligné 5af6f911fc34caae8fb29f50bae6415146b93a66591d7743f5e9fb917bf75024, shuffled f69baaa545239352bc50f0cc5b97fc2a7359ce66b849a3960187a02d7199234b, native gate 0/1cp, fit report ef663b9a85449cf7ff3863c1f51c13901e65c055a19d6d30bce5a8797ef95ef2. NLL validation brute .22191 (contre .22222 WDL et .22249 CTX1), sans inférence de force.

| Contraste | V-N-D | Elo [IC95%] | Hors paires plafonnées |
|---|---:|---|---|
| rich contre G05 |171-43-186|−13,03 [−31,35;+5,21]|−12,94 [−31,50;+4,62]|
| rich contre WDL |162-61-177|−13,03 [−31,35;+5,21]|−15,55 [−33,94;+2,74]|
| rich contre CTX1 |168-45-187|−16,52 [−35,74;+2,61]|−14,26 [−33,06;+4,45]|
| rich contre shuffle |201-43-156|+39,25 [+16,52;+62,33]|+35,04 [+12,54;+57,84]|

1 600 parties (400/contraste) appariées, rééchantillonnées par ouverture, même binaire recherche fixe 80k/D12 cap300; pool e37a25e302639879017d8ef165042e07c37d136e57559ac9e9f7cf893f497adc. L'alignement porte un signal contre le contrôle mélangé, mais le contexte enrichi ne dépasse ni WDL, ni CTX1, ni G05. Aucun G06 promu. Le contexte plus prédictif n'induit pas automatiquement une meilleure décision de recherche.

## Nouveaux départs zéro (mandat JF 17h48, confirmé à 18h02)
Lignée pure existante G00 PJTW SHA a9ce7e821c05f822f6a1f7008c118eabdd0194bff556590bfe124066f2dc1481, 8 503 296 coefficients tous exactement nuls; même corpus historique VRAIMENT produit par G00 en self-play (64k brut ; 36 034 train propre), pas de corpus ultérieur ni professeur. Contrôle G01 WDL réel SHA d2703ebcb695d7e94bfd7a486d49e85ee2d0db4dc5688324ecea778c33fde9c8. Nouveaux G1 tous zéro-init, même dataset SHA eae1ccdaba51f73c1b0f308606ff1070f44946f3dc424027ad376ba8e77e5d05, mêmes extras, paramètres solver exact-fold, tempo-stage, L-BFGS100, L2=.0001, gtol=.0001 maxcor20; tous actifs 48 440 coefficients; arrêt budget100 pour tous (non convergé au gtol). Seule cible change : 0,7 outcome propre + 0,3 WDL conditionnel OOF cinq folds par partie, CTX1 ou enrichi RICH. Flag external signifie sidecar produit exclusivement de G0 propre, pas un modèle tiers. Aucun holdout lu, aucun warm-start.

| Contraste | V-N-D | Elo [IC95%] | Hors paires plafonnées |
|---|---:|---|---|
| CTX1-G01 vs WDL-G01 |236-51-113|**+110,41 [+82,28;+140,01]**|+110,95 [+82,46;+140,96]|
| RICH-G01 vs WDL-G01 |244-41-115|**+116,19 [+90,59;+143,07]**|+114,98 [+88,25;+143,10]|
| RICH-G01 vs CTX1-G01 |164-66-170|−5,21 [−29,60;+19,13]|−3,95 [−30,68;+22,73]|

1 200 parties, pool nouveau 8c91ba3251b307ffe36747261c30176d81a5e7a770e553ec176a9cb66222dcf5 graine2027060701,80k exact D12 cap300, couleurs inversées. Modèles CTX1 SHA a14239224b1909d8fcea10fe89f9207c17ceec8d4f2d7137c9fa6e093cc4a49f, RICH 56ceb3c760634d62502145d45a2ab179f75c9b7b9b8716044e295f62999e003a. Fit SHA f2567162af3b07249380d3f17f5727ae2ca227cf42ee6c48d1349be34b383b9a. Taille d'effet élevée et IC excluant 0 ; contexte enrichi non supérieur directement à CTX1. Cela établit un signal fort de la **recette d'apprentissage dès G1**, pas encore une cause isolée (lissage ou information contextuelle), pas de comparaison absolue à Curriculum, pas de preuve que le gain perdure à G2 ou G5. 
Contrôle indépendant des deux suites, 2 800 parties, poids, target sidecars, preuves zéro, hashes fichiers, bootstrap20k par paire, disjonction sur 13 301 551 trace rows,15 anciens pools,88 739 labels. verified-rich-restart-g1.json SHA d5686c08548cb1eb14dc51c332f5cd12891f2cc0d18f57d756aae4a9325df43a. 

## Suite autonome : deux lignées G2 isolées, et causalité G1 
Chaque branche (répertoires propres CTX1/RICH) hardlink son G01 immuable et le même G00 réellement zéro ; G0 commun en lecture seule. G1 auto-play **distinct**, 8×16k = 128k par branche, 8k nœuds par coup, mêmes graines 2027060100–107 que WDL-G1, mêmes random legal openings 12/16/20/24 plies, eps10 décroissante60, cap censuré. Aucun échange des games ni modèles entre branches. Chaque audit natif légal & WDL, déduplique et conserve ses propres holdouts full game ; fit G2 sur seul G0 + son G1, exact provenance game ID et OOF, même L-BFGS100 et init zéro que WDL-G2, alpha .30, test scellé (validation descriptive seulement). Plan 2 000 parties nouvelle pool seed2027060702 : CTX1-G2 vs WDL-G2, RICH-G2 vs WDL-G2, rich vs ctx1, chaque branche G2 vs son propre G1, 400 chacune/80k exact. Ajouter nouvelles traces et anciens benchmarks restart dans guard. 
Scripts pure_mtdp_restart_gen.py cd1682f69536bcb302305403e1cd4f7744bef9b3a5843754061fbcc81078cf17; audit 8b636579d2a901736b75c4e20587ac09464841fe67d63876a4f24ffdafa630bb; fit 0b147902b997ef8e510ecbd46e6074c9b724ba839c426c060781045874c38f26; G2 duel 8953019b8e85acefbf8078ad5f07a69b0da04325859837aa4895e42b5a24709d; pipeline c8fc6e0b8dcf90f7f23bc7f0a894f788062018b1a853f5cafa719016492b18f4. CTX1 gen lancé 18h03, RICH séquentiel ensuite.
**Causal shuffle** : les gains G1 pourraient découler d'une régularisation des cibles plutôt que de l'information contextuelle. Contrôles G1 CTX1-shuffled et RICH-shuffled préparés sur G0 exact, permutation within fold/WDL graine2027060703, marginale conservée, mêmes solveur/zero/volume, nouvelle pool seed2027060704 1600 jeux (chaque aligné vs son shuffle, chaque shuffle vs WDL). Attendent G2 terminé pour ne pas interfèrer ; scripts fit 20f72e06c384de532ac846e67421c8094b691392e680e0d75503b71b528f8589, duel b5b5681d317498d681c62684c195f956861a57cfccc695740e87db4bde1bc88d, pipeline124ce556efc01a6cef06fdb8153382dd6055ba878b80995fa508b7852119b347. Vérifier comparaison à pool nouveau, éviter interprétation par Elo transitif. 
Priorité apprentissage JF : préserver les branches distinctes, valider gains au fil des générations, scorer l'information pédagogique seulement avec preuve de validité. Champion production Curriculum inchangé, aucune donnée externe dans la lignée autonome.
