# MTDP — first positive playing-strength result for native-rounded witness learning

**NATIVE10-20270313 vs WDL-20270313**: 400 games, 200 opposite-colour opening pairs, 201 wins / 52 draws / 147 losses, 56.75% score, **+47.19 Elo**, paired bootstrap 95% CI [+26.11,+69.53], 20k replicates seed20270332. Excluding 12 complete pairs with capped games: 188 pairs, score 57.181%, +50.25 Elo [+27.78,+73.14]. 49,654 plies, 1,597,115,625 nodes. All eight workers exited zero, zero stderr; all raw game hashes verified against final manifest.

Same starting **scratch-trained** 506,765-position checkpoint; same Adam optimizer, 1200 steps, L2, LR, WDL batches, seed, identical RC2 code and search budget. Only objective differs: WDL vs WDL + 0.10 native-rounded witness loss. Selected on independent 313-position new development cohort according to frozen criterion, no locked test. [Qualification](mtdp-rc2-native-witness-v2.md) and [code](mtdp-rc2-native-witness-learning-code.txt).

New openings seed20270331, 200 pairs (SHA `a12846d00c6282ad00e21f2a2fd5daf277f5f41d8ad79dcbf80931d55e9f4243`), excluded all four corpus traces, previous seven Elo opening pools, H4/6/8 labels including labelled children, and explicit post-selection disjointness check against 392,576 tree leaf occurrences (zero overlap, canonical board+trait+color rotation). 80k exact node budget, 12 maximum depth, 300 plies, no engine/weight changes during tournament. This is a credible positive experimental result for the *learning objective*, not a claim that the model exceeds CURRICULUM or that the Elo transfers to other opponents or time budgets.

**Next:** independent 200-pair opening pool seed20270341, same fixed node protocol, 400 games each for replication NATIVE vs matched WDL, NATIVE vs CURRICULUM and matched WDL vs CURRICULUM on the same fresh openings. These comparisons isolate both gain and remaining gap; production unchanged. If replication confirms, evaluate a fresh independent timed match too.

[Machine-readable results](mtdp-rc2-native-witness-v2-duel.json).
