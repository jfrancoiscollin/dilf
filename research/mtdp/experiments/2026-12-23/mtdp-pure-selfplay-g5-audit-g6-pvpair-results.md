# G5 audit and G6 PV pair coverage (27 Dec, 15:03 Paris)

**Generation G5 complete.** 1,024,000 records, 35,359 games (669 capped; cap labels censored), 4,293,766 legal half-moves replayed, 32,637,372,303 nodes. Raw STM W/D/L 418,158 / 189,614 / 416,228. Retained after whole-game collision guards and canonical sample dedup: train 565,930; validation 79,568; sealed test 81,250. Retained train W/D/L 263,809 / 39,119 / 263,002. Draws are disproportionately removed by collision guard, not by an intentional quality filter. Cumulative guarded train G5→G0 = 565,930 + 279,336 + 138,554 + 69,982 + 69,941 + 35,919 = **1,159,662**. No external weights or labels. Audit SHA 40e05973a0be347edd43fd8743994b9c97a2e12719fd3d560c4bc6631451496d; cumulative data SHA b22a75f8a98a7fa2057a07858a6b2964cf1b6daa64843d80db8bbf80b7f38710.

**G6 PV-pair diagnostic complete, not a fit.** 7,200 disjoint-game roots, 1,604,998,169 nodes. Outcome counts:

| Reason | Train | Validation |
| --- | ---: | ---: |
| No root disagreement | 3349 | 664 |
| Non-numeric root | 658 | 177 |
| Unstable 80k/160k root | 345 | 68 |
| Non-numeric independent pair | 64 | 14 |
| Small/unstable deeper pair gap | 1329 | 237 |
| Shallow pair already separated | 88 | 12 |
| Shallow PV leaf not verified | 160 | 28 |
| Qualified | 7 | 0 |

Only 7 training pairs and zero validation pairs qualify even before leakage guard. This is evidence that the specified TT-PV surrogate has inadequate coverage, not that decision-aware learning can never improve strength. Do not fit, lower thresholds on the same cohort, or claim an Elo outcome. Independent manifest/file hash verification includes all raw shard hashes, audited split files, selection and 7,200 screen rows, node counts and coverage. Verified screen SHA 22891348595f58485f92aec468dceb80f0293847e01e2f5bacf74c7c998a31a9.

**Next, WDL continuation control.** Same own G05 checkpoint, 1,159,662 cumulative WDL, 79,568 current validation, no sealed test labels used. Three fixed seeds 2027060611–13, Adam LR .001, L2 delta .002, minibatch 512, checkpoints at 2,400 and 4,800 updates (roughly one and two expected exposures to a position); select minimum native validation NLL among six frozen checkpoints. Chunked sparse design avoids memory pressure; exact fold and native score parity on 24+24 predetermined rows for each model, finite-difference gradient check. The selected model automatically plays G05 400 games on 200 fresh openings (seed 2027060620, 80k exact nodes). Require empirical Elo evidence; replicate borderline or positive result as appropriate before staging G06. No production changes.
