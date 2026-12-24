# MTDP — session du 23 décembre 2026

Branche d'archive expérimentale issue de `research/mtdp-foundation` (DILF). Ne constitue pas un déploiement. Jass, source témoin épinglée : [03c0c0b1532d08d2a262aeb240332c11f6e053d6](https://github.com/jfrancoiscollin/jass/tree/03c0c0b1532d08d2a262aeb240332c11f6e053d6). Poids CURRICULUM inchangés, SHA-256 décompressé `319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1` (non inclus).

## Résultats principaux

- Certificats de fenêtre et de seuil, simulation alternée et quotient décisionnel : exactitude sous hypothèses explicites ; ne pas assimiler un certificat coûteux à un gain moteur.
- A+B : projection bitboard et représentation exacte int16 ; conservation des valeurs, table divisée par deux. C/E/F : rayons, tests de prise, origines de départ. P/Q/R/L : réutilisation et tri paresseux exact. Les gains isolés variables sont conservés sans addition arithmétique.
- ALL : 21,02 % CPU économisé à h10/cap32 000 sur 634 265 nœuds identiques, 32 racines ; ALL+bulk n'est pas supérieur de manière robuste.
- D_K : distances Chebyshev par masques géométriques. ALL+D_K : 15,31 % CPU économisé sur deux lots h8, 200 410 nœuds, mêmes décisions ; apport marginal 5,08 % par rapport à ALL.
- K2 : mobilité des dames factorisée, exacte mais pas de gain moteur robuste ; non retenue dans le candidat. D_COL : masque collectif exact, mais +5,67 % de coût CPU en recherche (rejeté en l'état). GATE sélectif préparé, non testé.
- Apprentissage décisionnel : perte à marge sur l'ensemble des actions ε-optimales, garantie de regret à perte nulle, extension aux bornes certifiées et perte graduée bornant le regret même non nul, 70 377 actions synthétiques vérifiées ; training à venir.

## Journal scientifique détaillé

- [01-window-certificates.md](01-window-certificates.md)
- [02-simulation-and-packed-weights.md](02-simulation-and-packed-weights.md)
- [03-geometric-evaluation.md](03-geometric-evaluation.md)
- [04-decision-quotients.md](04-decision-quotients.md)
- [05-promotion-and-capture.md](05-promotion-and-capture.md)
- [06-bitboard-capture-generation.md](06-bitboard-capture-generation.md)
- [07-search-reuse.md](07-search-reuse.md)
- [08-cumulative-distance-and-learning.md](08-cumulative-distance-and-learning.md)
- [09-collective-masks-and-graded-learning.md](09-collective-masks-and-graded-learning.md) — 24 décembre : D_COL, GATE, regret robuste et perte graduée, reçus et sources.
- [09a-dcol-gate-artifacts.md](09a-dcol-gate-artifacts.md)
- [10-loss-diagnostics.md](10-loss-diagnostics.md) — crible de 125 défaites, contrôles et première analyse indépendante Scan 3.1.
- [09b-elo-confirmation-protocol.md](09b-elo-confirmation-protocol.md) — protocole et sources figés, 200 nouvelles ouvertures appariées, 200 ms nominaux.
- [11-correlated-regret.md](11-correlated-regret.md) — bornes exactes de regret via contraintes de différence.
- [12-learning-pilot.md](12-learning-pilot.md) — protocole d'apprentissage et contrôles historiques.
- [13-contrast-coupling.md](13-contrast-coupling.md) — propagation minimax des contrastes, couplage clairsemé ; test synthétique.
- [elo-confirmation-interruption.md](elo-confirmation-interruption.md) — confirmation intermédiaire 366/400, +43,90 Elo IC95 [+20,91 ; +67,28] ; blocage CPU, pas de conclusion finale.
- [14-release-preflight.md](14-release-preflight.md) — candidat RC1 séparé, portabilité, préchauffage des finales et validations de mise en production.
- [15-singleton-mobility-rc1.md](15-singleton-mobility-rc1.md) — identité singleton exacte, fréquence réelle, gain non confirmé.
- [15a-singleton-artifacts.md](15a-singleton-artifacts.md)
- [16-direct-diagonal-rc1.md](16-direct-diagonal-rc1.md) — spécialisation directionnelle exacte ; −7,15 % sur deux lots, confirmée h10 et conservée en expérimentation.
- [16a-direct-artifacts.md](16a-direct-artifacts.md)
- [17-parallel-prefix-king-rays.md](17-parallel-prefix-king-rays.md) — théorème de fronts disjoints et propagation 1/2/4/8 ; cumul non retenu.
- [17a-prefix-artifacts.md](17a-prefix-artifacts.md)
- [18-pattern-delta-rc1.md](18-pattern-delta-rc1.md) — 117 717 coups, 322 473 feuilles, cache exact mais coût profond défavorable.
- [18a-pattern-delta-artifacts.md](18a-pattern-delta-artifacts.md)
- [19-sibling-static-contrast.md](19-sibling-static-contrast.md) — contraste statique exact borné sans motifs partagés sur 36 322 paires ; suite minimax.
- [19-sibling-contrast-test.cpp](19-sibling-contrast-test.cpp)
- [20-grouped-minimax-contrast.md](20-grouped-minimax-contrast.md) — réduction exacte par groupes, −16,9 % CPU h3 et −14,3 % h4 en finale sur holdout, pas de gain milieu.
- [20a-grouped-minimax-artifacts.md](20a-grouped-minimax-artifacts.md)
- [21-failhard-window-certificates.md](21-failhard-window-certificates.md) — certificat alpha-bêta fail-hard, −14,1 % h4 / −11,3 % h5 sur confirmation 400 racines, nœuds identiques.
- [21a-failhard-artifacts.md](21a-failhard-artifacts.md)
- [22-failsoft-exact-bridge.md](22-failsoft-exact-bridge.md) — cache final exact mais coût non robuste, prioriser contrat borné fail-soft.

- [23-failsoft-shadow.md](23-failsoft-shadow.md) — télémétrie passive Jass : 60 619 bornes non exactes certifiées, 11 802 valeurs exactes, 1 958 336 nœuds sans divergence. [Patch](23-shadow-search.patch), [probe](23-shadow-probe.cpp).
- [24-tagged-tt.md](24-tagged-tt.md) — table de transposition à intervalles, 148 cas profondeur/racine complets et 1 036 requêtes, zéro divergence ; [source](24-tagged-tt.cpp). Prototype minimax, pas moteur sélectif.

- [25-certified-window-narrowing.md](25-certified-window-narrowing.md) — resserrement certifié ; 64 positions inédites, 117 cas complets, 819 requêtes, −7,09 % de nœuds, zéro divergence ; protocole répétitif, pas encore Jass réel.

- [26-realistic-aspiration.md](26-realistic-aspiration.md) — fenêtres non-oracle, 58 positions complètes, −0,10 % de nœuds, preuve conservée sans intégration.
- [27-reversible-history-quotient.md](27-reversible-history-quotient.md) — quotient historique exact et incrémental, h6 indépendant : −15,39 % de nœuds et −26,53 % lectures, zéro écart ; [source](27-incremental-history.cpp). Comparaison au TT strict du prototype, non à Jass actuel.

- [28-real-history-counterexamples.md](28-real-history-counterexamples.md) — 128 paires de positions réelles de damier identique, 16 ensembles d'optima disjoints à h4, dont 10 sans effet possible D25 ; [source](28-history-optimal-sets.cpp).

- [29-horizon-history-projection.md](29-horizon-history-projection.md) — borne géométrique d'accessibilité historique, h6 confirmation 34 cas nouveaux, −26,66 % nœuds, −35,07 % lectures vs quotient incrémental strict ; [source](29-horizon-history.cpp). Pas encore moteur sélectif.

- [30-path-repeat-projection.md](30-path-repeat-projection.md) — analogue D2 de répétition de chemin, 80 cas h6, −19,78 % nœuds, −32,30 % lectures vs historique-set strict, zéro divergence ; [source](30-path-repeat-projection.cpp).

- [31-actual-selective-horizon-audit.md](31-actual-selective-horizon-audit.md) — Jass réel : 282 dépassements de profondeur nominale, 17 638 coups nuls, 1 958 336 nœuds identiques, borne nominale non sûre.

- [32-conditional-proof-support.md](32-conditional-proof-support.md) — supports exacts des bornes, −33,3 % de nœuds synthétiques, −4,3 % vs projection réelle h6 mais coût CPU défavorable, rejet intégration ; [source](32-proof-support.cpp).

- [33-actual-tt-context-audit.md](33-actual-tt-context-audit.md) — vrai Jass : 22,42 % coupures TT contexte différent, 48,45 % en finale. Garde générale +2,47 % nœuds, 5 coups différents, Scan mixte ; non retenue.

- [34-near-draw-clock-gate.md](34-near-draw-clock-gate.md) — finales proches D25 : garde compteur +10,31 % nœuds, 18 désaccords même profondeur, Scan 3 améliorations >0,05 pion / 0 dégradation, effet faible ; non retenue.

- [35-clock-interval-certificates.md](35-clock-interval-certificates.md) — deux octets pour certifier le compteur, h6 indépendant −3,72 % nœuds, −11,43 % lectures, h5 −3,25 %, zéro divergence ; [source](35-clock-interval.cpp). Modèle exact non sélectif.

- [36-loss-first-four-nmp-attribution.md](36-loss-first-four-nmp-attribution.md) — quatre pivots + témoins, Scan et Jass budgets 50/200/800k ; cas195 combinaison manquée, NMP off seul retrouve 28-22. Diagnostic local, pas Elo.

- [37-nmp-forced-capture-guard.md](37-nmp-forced-capture-guard.md) — candidat sans NMP sur prise obligatoire ; 12+12 holdout, accords Scan cas 5→8, réponses 8→11, témoins 7→8 à 800k ; efficacité Elo à mesurer.

- [38-nmp-guard-broad-compute.md](38-nmp-guard-broad-compute.md) — 96 racines inédites, +5,39 % CPU/nœud, profondeur moyenne stable/légèrement supérieure à nœuds fixes ; tournoi Elo séparé proposé.

- [39-nmp-elo-protocol.md](39-nmp-elo-protocol.md) — tournoi NMP indépendant lancé 16h31, RC1 portable, 400 parties, 100 ms nominaux, 200 ouvertures nouvelles, poids CURRICULUM inchangés ; [pilote](39-nmp-match.py), [report](39-nmp-report.py), [patch](39-nmp-search.patch).

- [40-smooth-regret.md](40-smooth-regret.md) — perte de regret lisse à température τ, certifie risque moyen, queue stochastique et regret greedy ; 20 000 états synthétiques, zéro divergence, [source](40-smooth-regret.js). Pilote PC futur.

- [41-scan-promotion-plan.md](41-scan-promotion-plan.md) — gate NMP et protocole Scan 3.1 après promotion autorisée par JF ; aucun résultat de force Scan à ce stade.

- [42-one-query-minimax.md](42-one-query-minimax.md) — choix d'un coup à raffiner sans oracle, formule de risque pire cas après une révélation ; 15 000 états, 1,27M points exhaustifs, zéro divergence ; [source](42-one-query-minimax.js).

- [43-nmp-elo-result.md](43-nmp-elo-result.md) — tournoi NMP terminé : +85,97 Elo, IC95 apparié [+64,13 ; +108,49], 400 parties ; PR RC2 #1097 fusionnée, CI post-fusion verte.

- [44-rc2-scan-protocol.md](44-rc2-scan-protocol.md) — duel RC2 contre Scan 3.1 lancé à 18h00, 400 parties appariées, 200 ms nominaux.

- [45-rc2-retraining-plan.md](45-rc2-retraining-plan.md) — future ablation apprentissage sur RC2, à calcul égal, poids gelés vs valeur vs regret vs combinaison.

- [46-differential-training-gradient.md](46-differential-training-gradient.md) — identité du gradient relatif, 20 000 états synthétiques, −76,99 % d'accumulations ; pas encore un gain de temps réel.

- [47-cost-aware-training-sampling.md](47-cost-aware-training-sampling.md) — norme du gradient / racine du coût, preuve d'optimalité du produit coût × second moment, 4 000 corpus synthétiques.

## Candidat moteur et protocole Elo

Le patch `all-dk.patch` est une archive de préparation du candidat, contre les quatre blobs exacts du commit Jass épinglé (voir journal et hashes). Appliqué avec `git apply --check` à une copie des fichiers témoins : succès. La mise en forme du nouveau header pour inclusion dans `src/` est adaptée à la distribution ; ce patch empaqueté a depuis été recompilé en x86-64-v3 : parité complète du lot fixe. La [branche RC1 Jass](https://github.com/jfrancoiscollin/jass/tree/release/mtdp-2026-12-24-rc1) conserve le contrat public de chargement des poids et passe la CI native/Python/WASM ; RC1 est fusionnée dans develop à 14h07 Paris avec l'accord de JF et CI PR verte ; la CI après fusion est verte (natif/Python/WASM), Pages skipped ; aucun déploiement web affirmé. Voir chapitre 14 pour les contrôles complémentaires.

Sources et scripts d'expérience : `driver.cpp`, `match.py`, `report.py`. Protocole à 100 ms nominal par coup, sans livre, 200 ouvertures appariées, un thread et TT 16 Mio par moteur, cap 300 demi-coups, CPU 4/5. Les tests utilisent `-std=c++20 -O3 -march=native -pthread`, macros JASS_ENDGAME_FEATURES=1, JASS_KING_MOBILITY=1, JASS_SCAN_PARITY=1, JASS_TEMPO_STAGE=1, JASS_DRAWISH_SCALING=1, JASS_SCAN_EXACT_EVAL=1 ; candidat avec R1/R2 et driver avec PACKED_ARM ; compilation de scan_eval.cpp avec load_eval_network=load_eval_network_base. Les poids sont à fournir séparément (même fichier pour les deux bras). Le pilote vérifie identité des états et légalité de chaque coup par les deux binaires.

Le tournoi a débuté le 23 décembre à 23h39 (Paris) et s'est terminé le 24 décembre à 04h14. **[Résultat final du tournoi Elo](elo-result.md) : +28,73 Elo, IC95 % [+4,34 ; +52,51], 400 parties / 200 paires, 158 V / 117 N / 125 D ; débit +32,77 %.** Cadence nominale, dépassements sévères possibles dans les finales ; contrôle indépendant et compilation du patch empaqueté requis avant production.
