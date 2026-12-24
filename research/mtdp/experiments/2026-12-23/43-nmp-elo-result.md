# 43 — Confirmation NMP, 400 parties et pré-promotion RC2

24 décembre 2026. Fin 17:48:18 Paris. 200 ouvertures nouvelles, couleurs permutées, 100 ms nominaux, même poids CURRICULUM (SHA-256 `319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1`). L'unique changement est `&& !tactical` dans la condition NMP. Le manifeste de tous les binaires, scripts, ouvertures et poids a été vérifié après achèvement.

## Résultat

204 victoires, 89 nulles, 107 défaites. Score 62,125 %, +85,97 Elo, IC bootstrap par paires à 95 % [+64,13 ; +108,49]. Les quatre strates sont positives. Les deux couleurs sont positives. Ne pas additionner mécaniquement cet Elo au précédent, ni extrapoler à Scan sans confrontation directe.

## Temps

À 120 et 150 ms, le traitement conservateur de la première violation conserve +82,28 et +83,20 Elo avec bornes inférieures positives. À 100 ms strict, il ne permet pas de conclusion positive (+12,17, IC recouvrant zéro). Ceci est donc une validation de force sous le protocole nominal, pas une certification de respect d'une pendule dure. Candidat légèrement moins de dépassements à 120 et 150 ms; des dépassements isolés de plusieurs secondes persistent pour les deux versions.

## Pré-promotion

Référence `develop` : `730282cb640621997754420673feb91ac6d492ca`; blob search.cpp d'origine `2591ea6d5a1864a321b4eb289743a9f293c03ae3`. Candidat compilé portable x86-64-v3 : 27 881 assertions passent. Blob candidat `8f7c6c6a400f6920225ab0891ce871111465757b` identique au tournoi. [PR #1097](https://github.com/jfrancoiscollin/jass/pull/1097), commit `878d9feb648846d896b3fe142ed4e6e052d6b864`, CI en cours; aucune autre optimisation ni changement de poids. Fusion conditionnée à la CI verte, référence préservée pour rollback. Benchmark Scan 3.1 après promotion.

## Rapport brut reproductible

```text
GAMES 400 PAIRS 200 UNPAIRED 0
PAIRED WDL 204 89 107 score 0.62125 elo 85.96550409241081 pair boot95 64.12535523101023 108.49340801037077
PENTANOMIAL {0.0: 2, 0.25: 13, 0.5: 101, 0.75: 54, 1.0: 30}
TERMINATION {'D3': 61, 'B': 151, 'W': 160, 'D25': 17, 'DCAP': 11}
COLOR OPT_W 0.6325 OPT_B 0.61
base {'nodes': 6546117398, 'depth': 562729, 'wall': 2237337.337409, 'cpu': 2234870.481, 'plies': 29108, 'late_120': 45, 'late_150': 34} avg depth 19.33245155970867 NPS 2925851.7651973227 avg wall 76.86331377659063 max_wall 6836.7
opt {'nodes': 6517810642, 'depth': 556284, 'wall': 2236111.102175, 'cpu': 2233460.777, 'plies': 29150, 'late_120': 40, 'late_150': 33} avg depth 19.083499142367067 NPS 2914797.317387457 avg wall 76.710500932247 max_wall 7255.05
STRATUM 0 pairs 50 score 0.65 elo 107.53812491703201
STRATUM 1 pairs 50 score 0.605 elo 74.06331161040346
STRATUM 2 pairs 50 score 0.625 elo 88.73949984654254
STRATUM 3 pairs 50 score 0.605 elo 74.06331161040346
SHADOW first violation limit_ms 100 WDL 207 0 193 score 0.5175 elo 12.165214579657565 pair boot95 -22.615198760895478 47.191901625730914 violations {'base': 207, 'opt': 193} changed 238
SHADOW first violation limit_ms 120 WDL 208 77 115 score 0.61625 elo 82.2834175200174 pair boot95 56.9632583412435 107.53812491703201 violations {'base': 26, 'opt': 18} changed 27
SHADOW first violation limit_ms 150 WDL 207 80 113 score 0.6175 elo 83.2022089768268 pair boot95 59.643107748035064 107.53812491703201 violations {'base': 16, 'opt': 11} changed 16
OVERSHOOT base over100 count 6034 excess_ms 106251.217 over120 45 over150 34
OVERSHOOT opt over100 count 6091 excess_ms 106631.373 over120 40 over150 33

```

## Promotion confirmée (17:57 Paris)

[PR #1097](https://github.com/jfrancoiscollin/jass/pull/1097) fusionnée dans `develop` : `376bad580bf710944ecd14780c680dfa2629c9cc`. Vérification du blob de recherche identique au candidat. Les CI PR ET push post-fusion sont vertes pour natif, Python et WASM ; GitHub Pages skipped, pas d'affirmation de déploiement web. Ancien commit RC1 préservé. Aucun poids modifié.
