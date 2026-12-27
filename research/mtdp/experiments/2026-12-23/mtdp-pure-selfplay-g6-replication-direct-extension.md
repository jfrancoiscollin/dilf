# G6 replication and decision (27 Dec 16:05 Paris)

Same WDL612-4800 vs frozen G05, 80k exact nodes/move, paired fresh openings:
- Initial 400 games 171W/56D/173L, −1.737 Elo [−19.128,+15.645].
- Replication 400 games, 180W/54D/166L, +12.165 [−9.557,+34.860], 49,617 plies, 1,876,047,885 nodes.
- Pooled exact same weights, 800 games 351W/110D/339L, **+5.212 Elo [−8.688,+19.128]**. 377 uncapped pairs +5.069 [−9.218,+19.373].
- Verified all model/opening/game shard hashes, every pair, statistics, 8,871,176 own-trace rows, nine prior opening pools and 88,739 label positions checked for disjointness. Final verification SHA 8da250fa4b905d781478a7a657c88f8c174d6901a127933a7c28d733cf0eeffc. No established gain; G05 remains lineage. Not equivalence or proof of a plateau.

## Direct search-in-loop optimization result
900 disjoint own G5 roots, 2,058,861,600 conservative reference nodes, 520 numeric complete, 344 retained after stable-optimum/gap guard: 236 train, 108 validation. Eight ±10% group probes, native parity 0. Three eligible on train (pattern_mg-90, pattern_mg-110, pattern_eg-110). Selected pattern_mg-90 by predeclared clipped 80k regret. Train G05 vs candidate:
- 8k raw 6.093→5.814, clipped 1.949→1.924.
- 80k raw 4.343→3.148, clipped 1.547→1.258.

On fresh validation G05 vs candidate:
- 8k raw 5.065→5.315, clipped 2.037→2.185.
- 80k raw 2.611→2.704, clipped 1.287→1.389, paired delta +0.102cp [−0.5,+0.704].
The holdout criterion failed, no duel nor promotion. Report SHA eb14b79d4b2ea30c011483df9de33c63544469a5aa3378534b26f67c96625205. No retrospective retuning.

## Second comparable volume extension
One stagnant extension is insufficient to say performance has plateaued. Generate **1,024,000 additional raw samples from exactly unchanged G05**, eight 128,000 shards, 8k nodes/move, same epsilon schedule, independent seeds 2027060690–97, holdouts separated and capped labels censored. Dataset index 6 is an extension of G05, not an adopted G06 model. Preserve all earlier data; no quality filter. Audit exact native rules and prior full-game key collisions as before.

Cumulative guard against all own historical/new validation and test keys. Fixed own G05-init WDL continuation seed 2027060612 (same as prior candidate), Adam LR .001, L2delta .002, batch512, checkpoints at 4,800 equal optimizer steps and 7,200 approximate equal exposure; choose lower native NLL on *new* extension validation. Compare extension vs G05 and prior WDL612-4800 and prior WDL vs G05 in same new 200 paired openings, 80k exact nodes, 1,200 games, seed 2027060680. Report equal-update vs longer checkpoint and causal limits; no promotion without confirmed strength. Revisit quality scoring/filtering only if two comparable extensions lack progression **and** scoring validated, paired control at equal volume. Software unchanged outside experimental copy, no external weights/data/labels. Auto generation, audit, fit and duel supervisor launched.
