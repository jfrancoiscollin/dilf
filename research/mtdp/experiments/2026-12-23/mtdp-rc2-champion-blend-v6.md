# RC2 MTDP V6 — champion blend

Frozen 75% CURRICULUM + 25% scratch-derived weight interpolation, both MTDP NATIVE10-20270313 and matched WDL-20270313. Native and WDL blend SHA256 respectively 9b15089b130c2c408ffe6d6f91f73db4ca91436c03bcabe653377cc34239e080 and 2c12fa105b47670bef49dfa43cb0432d342013d55b41be3226890cb8e43f4a4e. Same headers and lengths, exact folding, native loads, no training or selection. Champion SHA remains 319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1. 200 fresh canonical paired openings seed 20270431, pool SHA c58a0284216809a89114bba2b0a20a44869e2b7ff6a800121360f3ac16a660a5; excluded 673,021 prior tree leaf occurrences. 80k exact nodes / depth12 / 300-ply cap. All 24 game files, 24 worker exits, opposite-colour pairs and no stderr verified. Pair bootstrap 20,000 seed 20270432.

| Contrast | W/D/L | Elo | CI95 | Uncapped Elo / CI95 |
|---|---|---:|---|---|
| MTDP blend vs champion |177/48/175|+1.74|[-16.52,20.87]|+4.55 [-14.56,23.68] |
| WDL blend vs champion |164/68/168|-3.47|[-20.87,13.90]|-1.81 [-19.93,16.30]|
| MTDP blend vs WDL blend |181/58/161|+17.39|[-0.87,35.74]|+13.58 [-5.43,31.76]|

Original primary success criterion not met. The small pilot has much smaller apparent loss against champion than the scratch-only model, but cannot demonstrate an improvement; the direct matched difference is positive but uncertain. No deployment.

## Fixed replication preregistration
One replication only, three contrasts unchanged and byte-identical frozen models, 800 fresh common opening pairs, 1,600 games per contrast, 4,800 total; seed 20270441, exclude all previously used roots, children, leaves, traces and canonical pools including V6 pilot. Same exact 80k/depth12/300 cap, eight workers. Pair cluster bootstrap 20,000 seed 20270442, separately report new and pooled pilot+replication 1,000 pairs per contrast, stratified 200+800 resampling. Success requires positive replication and pooled CI95 low>0 for both MTDP vs champion and MTDP vs WDL blend; report caps and matched-opening difference, no weight changes or retune. If qualified, independent fixed-time confirmation and CI before production; otherwise conclude no confirmed incremental champion gain and stop this interpolation protocol. No automatic promotion.