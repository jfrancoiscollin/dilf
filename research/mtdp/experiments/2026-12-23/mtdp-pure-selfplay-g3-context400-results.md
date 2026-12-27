# MTDP — G3 contextuel, résultats vérifiés
27 décembre 2026, 21h04 (Paris). Comparaison à corpus autonome, aucune position, poids ou valeur de Scan/Curriculum en apprentissage, aucun changement de production.

## Données et apprentissage
G2 contextuel optimisé SHA 33e4b3cb75ca3f92ee7ff3a49a0f30e3e7cb48f31e3a376fc449385a01436e0c produit ses propres 128 000 positions (4 391 parties, 111 caps, 544 736 demi-coups, 4 162 568 247 nœuds, 8k/coup). 71 755 nouvelles positions train, 11 316 validation, 11 233 test. Cumul train 175 454 en 7 022 parties distinctes (71 755/67 713/35 986), données SHA 06fceaa6225450ee2aa57add463f71a5b214f0384a91e80bde8f796abef33bf8, traits SHA e9bf4fff2f631856656bffa235ec54428774039182b79ba322698208d78be2cb, cible CTX30 SHA 7335a0d5070937d64f592883d34c6ec2d350fecb81de5397454ad1ecbdde216d. Vérification indépendante des trajectoires, identités train, cible et 242 783 clés holdout SHA 48a87bb21e8b28620e7386b677b95c7070eb7c45164fcecd5ee88f5c3134c4af. Fixe et WDL réinitialisés à zéro, même logistic L-BFGS400 L2=1e-4. G3 fixe SHA 8b5cb103d92b6e88e99cce573b0cda8d264b69443fa869cf7ae8eddec92c742d, WDL e6bdf8fa90d0d22df6011d5c9256d3937fc53789f62aa12db4de8aab2e0ecb5a. Les deux atteignent la limite 400 (gradient .000675 et .001850 vs tol.0001), pas de convergence numérique établie.

## Duels
1 200 parties, 200 ouvertures par contraste, couleurs inversées, seed 2027060711, pool SHA 629d52e960d903c36dc2e88ce1cdc561338cbc9fe61e7be230e19ae5492a9c84, recherche 80k exact D12 cap300, bootstrap 20 000 paires.
| Duel G3 fixe | V/N/D | Elo [IC95%] | Hors paires capées |
|---|---:|---:|---:|
| vs WDL même train/optimiseur | 170/50/180 | −8,69 [−30,48;13,90] | −11,09 [−34,30;12,02] |
| vs propre G2 optimisé | 198/59/143 | +48,08 [28,73;67,73] | +40,19 [19,54;61,13] |
| vs G3 WDL historique | 190/49/161 | +25,23 [5,21;45,42] | +18,50 [−1,85;38,97] |

Conclusion : progression autonome significative face au parent, mais pas de gain significatif du contexte fixe contre le WDL même volume. Comparaison historique positive dans l'échantillon complet, mais sensible aux caps. Ne pas adopter ni déclarer équivalence statistique; intervalle large. Les 1 200 duels vérifiés indépendamment, hachage modèle/binaires/worker, statistiques et contrôle canonique sur 14 966 039 traces, 23 autres pools, 88 739 labels et 9 641 traces rollouts. Rapport SHA 2678a9355da43a699925c728bf6571fb063f5c22be1fc45e30045ff11aa0c125.

## Suite adaptative
Le contrôle adaptatif de génération × phase avait réduit le log-loss de 3,94% et MSE de 2,07%, sans preuve Elo. Même 175 454 positions, même optimisation, même alpha .30. Modèle natif adaptatif SHA 56635512828f647d885e5210b9c0b42b35b0a013d42c1a30aa89733f976a3751, cible f1fe3c823873c2366eb66e2ecd2fb35f5ba595b976e220c538151989fb53b15e. 400 itérations, gradient .000546, convergence non atteinte. Suite de 1 200 parties adaptatif vs fixe, WDL, G3 historique en construction d'ouvertures disjointes à 21h30, pas de résultat à ce stade. Ne pas lancer G4 avant cette preuve.
