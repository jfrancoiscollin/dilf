# MTDP autonome G5 — contrôle valeur sur racines sparsées et essai dense

780 racines sélectionnées, 506 labels complets H8/H10, 124 forcées, 150 terminal/mate/cap. 167 exclusions supplémentaires pour instabilité ; 272 train / 67 validation, 2 261 948 767 nœuds de labellisation. 595 590 positions propres cumulatives et trois seeds appariées, même G04 initial. Vérification des hashes modèles, données, quatre labels, 7×67 traces natives, critères de stabilité, regret et qualification. Tous les exports sont vérifiés en parité native à ≤1cp. Manifest de vérification SHA256 `477c1ef3421664f904d66133a801c04f173595092f8aa6b08a7be83a443a2192`.

| seed | WDL brut / tronqué / NLL / CE valeur | VALUE25 |
|---|---|---|
| 511 | 3.821 / 1.716 / .226834 / .331080 | 3.239 / 1.731 / .227064 / .331369 |
| 512 | 3.403 / 1.866 / .227123 / .331334 | 2.433 / 1.493 / .227027 / .331370 |
| 513 | 2.209 / 1.269 / .226762 / .331149 | 2.701 / 1.194 / .226852 / .331391 |

Aucun des trois bras VALUE25 ne franchit le gate préannoncé complet. Pas de duel VALUE25 sélectif ex post. G04 native NLL .232649, meilleur WDL513 .226762, regret 2.209 vs G04 2.463. Le meilleur WDL par NLL validation est choisi pour un duel indépendant (200 paires/400 parties à 80k, seed2027060520; SHA candidat `f5b7015116f48670723f7a4e8542ea45c2fafba58692f209a479e7f9df2067ce`). Aucun G05 officiel avant résultat.

## Nouvelle hypothèse : quantité et utilité de signal de recherche
Le précédent contrôle apprenait sur 272 racines, signal très faible au regard des 595 590 WDL. Sans générer de nouvelles parties ni utiliser de professeur externe, tester **6 900 racines** distinctes du même G04 (6 000 train, 900 val, 2000/300 par phase, une racine/partie, exclusion des 780 parties précédentes, seed2027060530). SHA sélection `a6234e88d605380de5e813d2af654db9b1a8c6758c026c25805effa6073de219`. Relancer la recherche RC2 *normale*, 8k (diagnostic) et 80k (cible), TT effacée, historique légal exact, seulement score 80k numérique non-mat et profondeur positive. Les WDL continuent à inclure toutes les positions propres indépendamment de cette exclusion du signal auxiliaire. Ce protocole change simultanément densité et nature du label de recherche ; ne pas attribuer un éventuel résultat à un seul facteur sans ablation. 

Calibration `alpha` minimisant la CE WDL des seuls exemples train valides, bornée [.1,4], cible sigmoid(alpha × score_cp/100), même transformation du score natif étudiant, gradient stoppé sur G04. Six fits mêmes 2400 pas Adam LR .001 L2delta .002, minibatches 512 WDL et 32 valeur, λ0 vs .25, seeds2027060531–33, init G04. Gate CE de valeur sur les 900 nouvelles racines val, NLL WDL natif, et regret de recherche 80k sur les 67 anciennes ancres conservatrices **de développement**, données de test verrouillées. Pas de promotion sur gate : seulement duel indépendant et budget/temps à qualité égale si résultat établi. Pas de filtrage qualité ni changement du moteur de production.
