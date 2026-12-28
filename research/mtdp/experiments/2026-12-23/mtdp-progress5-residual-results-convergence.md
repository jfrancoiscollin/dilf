# 28 décembre 2026, 07h30 — Résidu WDL et convergence à corpus fixe

## Résidu WDL : résultat final vérifié
Même source propre G5, base fixe 389 302 positions, 40 279 nouvelles/429 581 au total par bras. Quotas exacts par partie (5 912 parties, Kish des comptes identique 4 376,969), tranche de quatre pièces, dames, WDL, prise et exploration. RANDOM = hachage graine2027064906 ; RESIDUAL = grand |WDL réalisé−sigmoid(score natif/100)|. Les labels sont inchangés. Résidu moyen .162552→.184427 ; ce proxy peut privilégier le bruit. Première préparation au matériel exact ne franchissait pas la garde de 40 000 positions, sans sortie ; seule la largeur de la tranche de matériel a été relaxée avant apprentissage. Vérification des lignes et du classement : 7dfe5e5e68d24233a23899032b1122667d23ce7b6c2cf5e5713727a888572096.

Poids RANDOM ad7bdeb41b731ac00a15870738498792d48021f9d6755a33884b021a693106c8 ; RESIDUAL cd13980363da0d11749dfcb7faae5ac3f5c81a10e0bc6834770a46cf8af2fc8b. WDL logistique L-BFGS zéro, 400 itérations, L2=1e-4, gtol1e-4 ; les deux atteignent la limite, gradients .00069538/.00070271.
 
| Duel | V/N/D | Elo [IC95%] | Hors paires plafonnées |
|---|---:|---:|---:|
| RESIDUAL–RANDOM | 169/55/176 | −6,08 [−26,11; +13,90] | −8,02 [−28,57; +11,59] |
| RANDOM–G5 | 170/48/182 | −10,43 [−30,48; +9,56] | −8,41 [−29,02; +12,15] |
| RESIDUAL–G5 | 173/55/172 | +0,87 [−16,52; +18,26] | 0 [−17,30; +17,30] |

200 paires/400 parties par contraste, 80k/D12 cap300, graine2027060724, pool c1870bc4fa5c78f66f6b8d7eaa6a9fc3d0b1a0804935df0b83efccfda7c2cfe9. Indépendamment vérifiés 1 200 duels ; garde 18 806 492 lignes de traces, 34 pools, 120 185 positions annotées, 9 641 traces rollout. SHA rapport final 816604c5479f7fa323e3dd853798f652eabc60400acde5dc0ea923fd33ab6f0b. Fit 4739f7e3956eef887064435c271f4232140d57fd3a9689e9e883401a0a72f86e. Pas de gain établi, pas de promotion.

## Convergence : deux nouveaux modèles entraînés sans aucun nouveau self-play
Corpus G5 LONG identique 389 302 positions, mêmes features, labels WDL et objectif logistique L2 centré zéro. Poids G5 expérimental propre initial, aucun Curriculum/Scan. RESTART400 repart des poids natifs quantifiés de G5 (mémoire L-BFGS réinitialisée), ZERO800 repart de zéro comme G5 ; limite 400 supplémentaires/800 respectivement, arrêt gtol=1e-4. Même budget maximal total, mais travail effectivement consommé différent.

| Modèle | Itérations | Évaluations objectif | Gradient inf | Objectif train |
|---|---:|---:|---:|---:|
| G5 original | 400 | 440 | 0,000634594 | 0,2942222734 |
| RESTART400 | 103 supplémentaires | 113 supplémentaires | 0,0000840955 | 0,2941902198 |
| ZERO800 | 486 | 536 | 0,0000924852 | 0,2941883646 |

Les deux nouveaux atteignent le critère de convergence. Temps supplémentaire 246,67s pour reprise et 1165,71s pour zéro (sur même PC ; pas une comparaison end-to-end génération). Empreintes RESTART400 cf9d2c3bd554362fa7abf4963417e9221c159c557d2a17174f272dfad8eb3da5, ZERO800 fa4b605a54466aa3f6b5f54f7b3ca1e0c46affbd256a10149f8f077547fa9915, fit 6beeef907becf21296803589c72d011c2c9a7d5dd8b9ebb93904d4c3ae48d114.

Validation scellée G4-long (11 147 positions/567 parties, disjonction canonique train vérifiée, toutes lignes identiques aux données source, sidecars natifs non-score identiques, aucune calibration ni sélection sur test). Log-loss proxy WDL attendu (sigmoid(score/100)) : G5 .207784824, reprise .207714595, zéro .207801500. Contraste reprise–G5 −.00007023 IC95 bootstrap partie [−.00020404; +.00006886], zéro–G5 +.00001668 [−.00018326; +.00022288]. Brier .05752458/.05750953/.05754015, effets non établis. La convergence de l'optimiseur ne garantit pas la généralisation ni l'Elo. Rapport SHA8aa7dbcca8850604af47efe347a9f938308e8abb3bbab3d81fc1bca2a385ff4d. Premier vérificateur de provenance rejeté (index original non ordinal dans le split) ; version corrigée 6b81cbe1e27fbc7a418881497993591969937f0d2038f5501c6fec931719e1ca compare les octets source exacts. Aucun entraînement sur validation. Duels 1 200 à 80k/D12, futures ouvertures seed2027060725, en cours. Aucun poids de production changé.
