# Broad WDL plus regret: second independent opening trial
26 December 2026. [Training protocol](mtdp-rc2-broad-wdl.md), [strict fixed-node driver](mtdp-rc2-weight-duel.cpp), [full results](mtdp-rc2-broad-duel-400-results.json).

MIX50-20270133 vs frozen CURRICULUM: 400/400 completed, 200 opening pairs, 50,829 moves, 1,882,670,159 nodes. All eight result shard hashes verified. No worker errors. 152 W / 49 D / 199 L, 44.125% score: **−41.01 Elo**, paired bootstrap 20,000 resamples seed 20270142, 95% interval [−61.43, −20.87]. Reasons 351 no legal moves, 25 threefold, 15 25-move rule, 9 ply caps. Excluding all cap-affected pairs: 191 pairs, 149 W /40 D /193 L: −40.20 Elo, IC [−60.64, −20.03].

Reject as champion. The deficit is smaller than the earlier −86 Elo on a different opening pool, but the difference is not a direct paired comparison. Despite improvements in broad validation WDL NLL and static regret, both updated evaluations are weaker than the champion at equal node budget. No promotion or test-based modification of production.

Next: test a conservative fixed 25% blend of the learned weights with 75% unchanged champion (trust region hypothesis), with new opening pairs and frozen evaluation criteria. Generate a larger independent corpus so decision learning and WDL recalibration are less dependent on a few hundred labeled roots. Check exact exported inference and paired real strength, not static proxy alone.
