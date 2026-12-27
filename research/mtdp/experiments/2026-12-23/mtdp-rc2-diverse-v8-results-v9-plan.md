# MTDP RC2 — V8 et protocole V9 (27 décembre 2026)

V8 : génération fin 02h46 Paris, audit terminé 02h50, deux fits et trois duels terminés 03h12. RC2 develop 037f8edd52c034edc7748bff5f0d65e63125bce4, binaire d3979b4a7e2fdb580c5324ae34300651295ce56c273d3feb6c76bd0e1890c800. Poids champion CURRICULUM inchangés SHA256 319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1 ; producteur MTDP historique V2 NATIVE10-20270313 SHA 14b0cd649d059961791cb036ac92a1c93b7a63e5c0e8153602a3fcb7ccba376d.

## V8 — génération et audit vérifiés
1 024 000 nouvelles positions brutes (2 048 000 cumulées), 8 × 128 000, 3 shards d'entraînement CURRICULUM et 3 MTDP, chacun avec 12/16/20 demi-coups aléatoires, validation et test indépendants champion 16 plies, seeds 2027047001–08. 35 060 parties dont 2 644 plafonnées (écartées), 4 779 382 demi-coups rejoués, 363 907 670 739 nœuds. WDL brut 412156/197221/414623 (L/D/W). Manifest source SHA1fba05f2b740e49362568f018544828a08beb2ed4798f52d237808593b9ce30f ; audit SHA8c895170abac97c735cb5ace389cac892eecb0b15980186767a61c9ce39ee1d9. Les six hashes dérivés data et provenance vérifiés indépendamment.

Train 980 404 positions canoniques disjointes au niveau parties : base 486 697 (20 068 retirées car conflits nouveau holdout), 493 707 nouvelles, 233 919 Curriculum + 259 788 MTDP. 35 983 parties, phase 356162/369162/255080. Validation 74 241 (2 821 parties), test 73 623 (2 784 parties). Les holdouts nouveaux excluent tout état antérieur, feuilles/labels déjà utilisés et ouvertures des tournois. Tous replay natifs, données conservées; pas de filtre de qualité expérimental.

## V8 — comparaison de distribution WDL appariée
Deux fits *strictement from scratch*, base identique 486697 + 233918 nouvelles = 720615 chacun, phases 259533/271374/189708, graine20270471, LBFGS 100 pas L2=1e-4. Bras champion-only : 233918 champion ; mixte : 116959 communes champ + 116959 MTDP nouvelles. Les deux ensembles ont le même volume et phase, mais pas un WDL parfaitement identique (32196 et33000 nulles) et le mixte couvre davantage de parties (35983 vs26261). C'est le contraste souhaité de distribution, non preuve isolée sur tout autre facteur. Les deux fit atteignent la limite d'itérations ; aucune convergence déclarée. Parité native exacte 24 témoins. NLL native sur 74241 validation : champion-only .12712736, mixed .12790389, ancien scratch .12690802, Curriculum .18147746. Test verrouillé.
- champion-only SHA df521dc93fb49c20faa9e771d0354a0ce56d589d65d1ffda1faea5e1254f4a75
- mixed SHA e754a990740c201147c36150d652032e46442f46976098c93b56091ff807a35b
- 100 itérations, 392.73 et 410.73 secondes ; NLL validation ne préjuge pas Elo.

## V8 — 1 200 parties, résultats
200 paires nouvelles communes seed20270473, 80k exact par move, profondeur max12, cap300. Exclusion de cinq corpus, de tous anciens labels et feuilles (688302 occurrences), pools des précédents matches. SHA pool 7875231838aa28178184eb525d200257c23c828665092fcfb51fd1162c407648. Verification indépendante : 24 hashes parties, 24 sorties zéro et stderr vides, chaque paire couleurs opposées et FEN cohérente au pool, 200 canoniques distinctes, poids champion et 2 fit hashés, parité zéro. Bootstrap par paire 20k seed20270474, percentile 95%.

| Comparaison mixte WDL | V/N/D | score | Elo [IC95] | hors paire cap |
|---|---:|---:|---:|---:|
| champ-only WDL | 179/50/171 |51.0%| +6.95 [-13.03;26.98] |190 paires +10.98 [-9.15;31.17]|
| ancien scratch WDL |179/51/170|51.125%|+7.82 [-14.77;30.48]|189 paires +4.60 [-18.40;27.63]|
| CURRICULUM|85/40/275|26.25%|−179.45 [−209.91;−151.35]|194 paires −179.11 [−210.51;−150.19]|

Total 4 624 072 662 nœuds, 143 863 demi-coups, 28 parties cap. Le mélange est non inférieur descriptivement (+7 Elo incertain) ; aucun gain statistique ni fermeture démontrée du gap champion. Les résultats Elo historiques sur ouvertures différentes ne sont pas un H2H. Le signal MTDP spécifique n'a pas été appliqué à ces deux WDL ; c'est précisément V9. Aucun changement de champion.

## V9 — protocole préfixé avant exécution
- Même checkpoint *mixte V8* issu de zéro, même corpus WDL 720615 et validation 74241, aucun poids de champion initialisant le modèle. Compare WDL lambda=0 et MTDP native witness lambda=.10, 3 seeds 20270482–84 ; 1200 pas Adam LR .001, L2 .002, minibatches 512 WDL et 16 arbres. Aucune sélection qualitative de parties avant plateau (consigne JF).
- 2400 racines nouvelles train, 400 par producteur × phase, parmi les indices effectivement utilisés dans le mixte V8 ; 300 nouvelles dev (100/phase), champion shard6, sélection score-blind seed20270481, une racine/partie. Rejeu historique exact, labels conservateurs H4/H6/H8, arbre H2 avec fermeture rafles forcées. Exclure branches terminales/non numériques/cap. Garde des clés uniquement : supprimer arbres train qui touchent toute racine validation/test WDL verrouillée ; supprimer arbres validation dont racines/enfants/feuilles touchent WDL train, arbres train ou clés test. Ne jamais exploiter WDL test.
- Certificat natif convexe avec marge affinée max(1−a/2,1−b/2)/100 + 1e-8 (unité pion), démonstration mtdp-native-trust-envelope.md ; même architecture, repli exact, contrôle sous-gradients et violations zéro, parité native 24 points <=1 cp. Aucune prétention équivalence arbre fixe/recherche sélective.
- Qualification sur la vraie recherche native80 (depth12) dans dev arbres retenus ; NLL <=1.01 du WDL jumeau, regret H8 brut et clipped <= contrôle, au moins une amélioration stricte. Choisir min brut puis clipped puis nom. Si aucun, pas de duel ; sinon 3×400 comparaisons sur même 200 paires fraîches seed20270485 contre WDL jumeau, V2 MTDP et Curriculum, exclusion des cinq corpus, toutes feuilles et labels (V9 inclus), tous pools antérieurs V8 inclus. Bootstrap20k seed20270486 ; pas de promotion. Un gain relatif significatif n'établit pas le dépassement du champion.
- Après V9, pilote Scan vs Scan équi80k/80k contre asym70k/90k avec ouvertures communes et couleurs inversées, borné 64k nouvelles positions, WDL naturel, pas de filtrage qualité avant plateau.

Scripts locaux : prepare_diverse_v9.py, label_diverse_v9.py, treeq_diverse_v9.py, fit_diverse_native_witness_v9.py, diverse_native_witness_gate_v9.py, launch_diverse_native_v9_duels.py, run_diverse_native_v9.py. Pipeline autonome isolé. Rapport résultats V8 `scratch-rc2-diverse-v8-duels/verified-statistics.json`. Tous modèles de production inchangés.
