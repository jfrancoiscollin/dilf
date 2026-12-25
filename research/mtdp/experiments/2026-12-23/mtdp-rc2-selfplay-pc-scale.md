# RC2 self-play on desktop: independent 64k confirmation
26 December 2026. No production changes. Champion CURRICULUM, SHA-256 319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1; engine develop 037f8edd52c034edc7748bff5f0d65e63125bce4.

Eight 8,000-record shards, seeds 2027011202–1209, 80k exact nodes/move, eight random opening plies, 260 ply cap, dropped unresolved games, same instrumented engine. Manifest SHA-256 31401f9e94e7424eaa3ed639a6c8d10b9f09ae18b662884b0821ca866aed7816. **64,000 positions, 1,967 games including 241 censored, 319,621 moves replayed exactly, 24,201,957,633 nodes.** W/D/L records 23,447/17,346/23,207. Hashes, record and aligned meta, whole action identity and pre-position/clock independently checked by native replay.

Entire groups of games removed when a played-state canonical key overlaps an independent split; new validation/test also excluded all previously observed pilot states, new training excludes previous validation/test. Retained: train 1,013 games / 34,707 records, validation 149 / 4,878, test 160 / 5,225. All 44,810 retained records are available for later WDL training; current controlled comparison uses only roots with complete labels.
Score-blind balanced selection one root/game: 800/149/160; 1,109 fully labeled H4/6/8; 224 forced, 186 terminal/mate/cap excluded; 511/87/101 numeric roots, 338,484,989 nodes. Same three objectives, optimizer 300×32, LR .003, L2 .002, ε10 cp, temperature .25, seeds 20270122–24. 22,046 active train-only coordinates, exact fold, finite differences and native feature gate max error 0. Nine candidate files hash-checked and loaded natively; no private weights/corpus committed.

| arm (3-seed mean) | validation NLL | val raw regret cp | val clipped cp | test NLL | test raw regret cp | test clipped cp |
|---|---:|---:|---:|---:|---:|---:|
| A frozen | .367767 | 70.178 | 6.960 | .271177 | 74.124 | 6.307 |
| B WDL | .369427 | 75.759 | 6.383 | .275853 | 80.170 | 6.726 |
| C regret | .645417 | 54.467 | 6.284 | .598036 | 61.756 | 6.446 |
| D mixed | .361662 | 58.874 | 6.638 | .277568 | 66.393 | 6.333 |

Interpretation: mixed loss lowers raw static regret 16.1% (validation) and 10.4% (test), but test WDL NLL +2.36%, clipped +0.42%; training loss much lower than heldout, suggesting overfitting. Pure regret damages calibration. Neither aggregate metrics nor static choices establish Elo. See [raw](mtdp-rc2-selfplay-pc-scale-fit-results.json). Exploratory strength trial selected D-20270123 by lowest *validation* raw regret among candidates with validation WDL NLL and clipped regret no worse than A (criterion chosen in exploratory analysis). On validation .362367 / 58.316 / 6.649; on test .279404 / 63.277 / 6.228. This is not a pre-registered confirmatory comparison.

## Next: isolated 400-game paired *exploratory* strength trial
Candidate hash ce9862776c2e646f00b8a19b721c1df5568583721f0955ce520cabc0ce48507d, unchanged champion hash above. 200 distinct openings generated from seed 20270131 (12–24 random plies, at least 24 pieces), canonical exact states excluded from both pilot game traces and all H4/6/8 action-child labels. Opening TSV SHA-256 5bce58aa3602b741bce55d3be7b71cd8313de1a22aef0435fc45d1eef8c01d43. Native driver SHA-256 f88d8232c928b41ff8d4ac162ad4c2c65768008bf1d7af306c15d51dfcbe009f. 80k exact nodes/decision, max depth12, max 300 plies, one thread/16MiB TT, no book, same architecture and search parameters. Strict native legality and budget checks; abort on mismatch, no fabricated draws. Record W/D/L, reason (separate unresolved ply cap), plies, nodes, wall time and complete pairs. Report paired bootstrap/cluster confidence interval, censored sensitivity; compare both colors. No promotion without independent confirmatory equal-time benchmark and checks. This exploratory tournament launched on PC; result pending.

Next learning improvement: use broad audited WDL corpus for calibration and distinct regret-labeled roots for decision loss instead of restricting WDL to the 511 roots. Preserve prior holdouts; new cohort needed for confirmation. No test-set tuning. 
