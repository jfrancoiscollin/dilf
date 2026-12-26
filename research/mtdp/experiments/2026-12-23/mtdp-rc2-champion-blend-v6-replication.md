# RC2 MTDP V6 — fixed blend replication

8 workers, 800 fresh common opening pairs per contrast, 4,800 new games, three 1,600-game matches. Seed 20270441, pool SHA 2aaf41539b5488a5e13480f4673a030ee7e97833c1972a4a1f85fb2efa5c51aa. Canonical disjointness with pilot and earlier pools explicitly verified. Same bytes, same exact 80k node budget, depth12 and 300-ply cap. All 24 game hashes and workers, zero stderr, all opposite-colour pairs and source weight identities verified. Paired bootstrap 20,000 seed 20270442; pooled resampling stratified by original 200 and new 800 pairs. All results in Elo, not absolute player ratings.

| Contrast | New W/D/L | New Elo [CI95] | Pooled W/D/L | Pooled Elo [CI95] | Pooled uncapped Elo [CI95] |
|---|---|---|---|---|---|
| MTDP blend vs champion |664/245/691|−5.86 [−15.21,3.69]|841/293/866|−4.34 [−12.86,4.00]|−3.97 [−12.47,4.51] (962 pairs)|
| WDL blend vs champion |642/240/718|−16.52 [−25.89,−7.38]|806/308/886|−13.90 [−22.27,−5.91]|−12.83 [−21.15,−4.51] (962 pairs)|
| MTDP blend vs WDL blend |690/257/653|+8.04 [−0.87,16.73]|871/315/814|+9.90 [2.08,17.56]|+8.47 [0.54,16.41] (964 pairs)|

Pooled same-opening difference vs champion: +9.56 Elo [−1.91,20.87]. Matched direct blended contrast is positive in both cohorts and significant pooled, but the native-blend champion contrast fails the preregistered primary gain criterion. Fixed 25% interpolation protocol CLOSED: no confirmed incremental champion gain, no timed promotion test, no retune. CURRICULUM untouched. Evidence supports preservation of some MTDP signal under interpolation (as measured against WDL twin) but not superior game strength to CURRICULUM. The inference is specific to these weights and node budget.