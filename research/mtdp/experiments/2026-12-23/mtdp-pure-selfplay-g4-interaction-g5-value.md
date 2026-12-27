# MTDP autonome : G4 audité, diagnostic recherche et protocole G5

G04 WDL413 (gain +28,73 Elo contre G03) a généré 512 000 positions, 17 592 parties dont 260 plafonnées censurées, 2 121 649 plies rejoués, 16 076 853 981 nœuds. WDL STM 209 979 / 94 006 / 208 015. Après exclusion mécanique de collisions entre jeux complets et dédoublonnage : 280 550 train, 39 393 validation, 42 492 test ; train 17 991 nulles conservées. Pas de filtrage qualité. Audit et tous fichiers vérifiés, SHA eb628adff77a00e339e982acd502329851dc69a758ff832b6eefbceb12fc6460.

## Diagnostic (128 racines G3, 53 communes valides)
Même profondeur achevée 8, référence G03 H8/H10 gelée, 24 forcées, 24 terminal/mate/cap, 27 instables exclues du diagnostic ; aucune exclusion sur la base de performance des candidats. Quatre fichiers de résultats, hash sélection, driver et tous regrets/contrastes/IC recalculés indépendamment. Manifest SHA 61fdaabfca7684636b08b111cd8c06c2e879dda17f9520920f43fee073247f75.

| Mode | WDL regret cp / nœuds | MTDP regret cp / nœuds | différence MTDP−WDL IC95 |
|---|---|---|---|
| normal | 2,434 / 13 112 | 2,415 / 13 571 | −0,019 [−3,019;+2,623] |
| NMP/RFP/razoring off | 2,415 / 19 631 | 3,208 / 19 636 | +0,792 [−0,302;+2,358] |
| largement conservateur | 0,264 / 122 364 | 0,453 / 127 501 | +0,189 [−0,170;+0,717] |

Interaction normal − ablation directe = −0,811 cp [−3,717;+1,472] ; normal − conservateur = −0,208 [−3,170;+2,396]. Aucun signal convaincant que la sélectivité explique l'écart Elo ; les compteurs null probes/cutoffs indiquent tous zéro (ne pas inférer absence de sondes sans valider instrumentation). Coût plus élevé de la recherche conservatrice à profondeur identique, pas une comparaison à qualité/temps égaux. Pas de rescale arbitraire, 48 positions calibration intactes.

## Alternative apprentissage de valeur (contrôle inspiré du bootstrapping depuis la recherche)
G04 gelé, 595 590 positions WDL propres cumulatives (280550/138927/70140/70032/35941 pour G4→G0), validation 39393, test verrouillé. SHA train feef42a22f31291dcf1140f2d42b1f681524a7f52614f92db8525a57c59014d8. 780 racines sélectionnées sans score, 200 train +60 val par phase, parties distinctes ; SHA b62346cba14065b25984df25b46ccdb69c522629a584f253d79105c66a548db9. Contrôle préannoncé : H8/H10 tous coups légaux avec fermeture captures, sans élagage spéculatif, conserver scores numériques complets, optimum commun et écart valeur max ≤50cp ; contrôle clés racines et enfants contre historiques holdout. Cible souple sigmoid(max_a Q_H10/100), stop-gradient, valeur native compte la réduction drawish ; ce n'est pas une probabilité WDL empiriquement calibrée.

Trois seeds 2027060511–13, modèle initial commun G04, Adam 2400 pas, LR .001, L2 sur delta .002, minibatches identiques 512 WDL et 32 racines de valeur, λ 0 vs .25. Export exact-fold quantifié, parité native et gradients contrôlés. Gate sur positions validation : regret persistant réel 80k brut/clip non supérieur, au moins une amélioration stricte, native NLL ≤1.01 du WDL jumeau, CE cible valeur ≤ WDL. Ensuite duel apparié, pas de test avant modèle gelé. Si non qualifié, meilleur WDL sur validation vs G04. Aucun benchmark externe comme professeur, aucune modification production. 
