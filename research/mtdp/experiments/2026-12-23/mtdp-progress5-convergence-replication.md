# MTDP autonome — réplication de la convergence de G5 (28 décembre 2026)

## Conclusion
Le premier signal de +16–17 Elo sur les mêmes données n'est pas confirmé par les 2 400 nouvelles parties. Sur les deux pools cumulés (3 600 parties, 1 200 par contraste), reprendre l'optimisation de G5 donne +10,43 Elo [-1,74 ; +22,32], et réoptimiser depuis zéro +6,37 [-4,92 ; +17,68]. Aucun gain statistiquement établi. Le signal favorable initial est modéré ; pas de promotion de poids ni de changement du champion. La régularisation intermédiaire 1e-4 reste provisoirement le choix expérimental.

## Protocole et résultats
Même corpus propre 389 302 positions, modèles figés par l'expérience initiale, même architecture et paramètres de recherche, 80 000 nœuds, D12, limite 300 plies, 400 nouvelles ouvertures × deux couleurs par contraste, seed2027060727 et bootstrap pool cumulé seed2027060728, IC95 appariés par ouverture. Ouvertures fraîches contrôlées contre 37 pools précédents/18 806 492 traces/120 185 positions étiquetées/9 641 traces rollout ; modèle et fichiers bruts vérifiés par un script indépendant. Aucun label externe.

| Contraste | V/N/D réplication | Elo IC95 réplication | V/N/D cumulé | Elo IC95 cumulé |
|---|---:|---:|---:|---:|
| Restart400 / G5 | 348/121/331 | +7,38 [-6,95;21,74] | 531/174/495 | +10,43 [-1,74;22,32] |
| Zero800 / G5 | 345/112/343 | +0,87 [-13,47;14,77] | 528/166/506 | +6,37 [-4,92;17,68] |
| Restart400 / Zero800 | 346/107/347 | -0,43 [-13,47;12,60] | 507/165/528 | -6,08 [-16,81;4,92] |

Sensibilité hors pairs avec limite de plies : réplication +7,02 / +0,91 / +3,22 ; cumul +10,24 [-1,86;22,37] / +5,77 [-5,77;17,63] / -3,67 [-15,00;7,34]. Les nouveaux duels totalisent 10 998 763 620 nœuds et 303 417 plies. Les intervalles incluent zéro ; pas non plus de preuve d'équivalence à une marge prédéfinie. L'optimisation convergée est plus rigoureuse pour les comparaisons ultérieures mais ne démontre pas à elle seule une amélioration de force.

Artefact local vérifié : verified-progress5-convergence-replication.json SHA256 8272eb26d64e3700cdd86594b3a74411e4731f628d3b8ad631dca23d03e6732e ; SHA pool réplication 2030a1422ce293a779443377e65e40ed24ff02a3d0a9328466d731810d7c75c2 ; SHA fit 6beeef907becf21296803589c72d011c2c9a7d5dd8b9ebb93904d4c3ae48d114 ; SHA vérification initiale fd59d6c946762f0963fc7ef4671b520a4b36fde6c938910d67a951adfa1cbc6a. Reproductibilité : pure_mtdp_progress5_convergence_replication_duels.py SHA89cef7b50a0f50e3011af74e38135eac96a82b29eb452cbafc807b4551d608e9 ; vérification SHA96da5fd417ea1af41834763a31e1246c827ad5784909b64d1a2281c42a0fd02f.

## Suite
Le pipeline temporel préparé est passé automatiquement à fit_WDL après la vérification à 08h51. Trois cibles sur le même corpus de 532 623 positions, WDL, ROOT et FUTURE, mêmes poids initiaux G5, régularisation 1e-4 et convergence L-BFGS à 1e-4 ou limite 800. 2 000 duels après préparation. Le pilote reste expérimental et ne change pas la lignée sélectionnée ni le champion.
