# First learned-weight strength gate — 26 December 2026

Independent native 400-game paired-opening exploratory trial of D-20270123 vs unchanged CURRICULUM (same RC2 corrected search, 80k exact nodes/decision, max depth12, max 300 plies). See [protocol](mtdp-rc2-selfplay-pc-scale.md), [driver](mtdp-rc2-weight-duel.cpp), [manifest and results](mtdp-rc2-weight-duel-400-results.json).

- 400/400 complete, 200 color-swapped pairs, all result shard hashes matched, zero worker errors, 48,906 moves / 1,853,316,792 nodes. Native search enforced exact budget and both engines applied identical legal moves.
- D23 125 W / 53 D / 222 L: 37.875% score, **−85.97 Elo** relative to the unchanged champion, equal-node experimental protocol.
- Paired bootstrap across 200 openings, 20,000 resamples seed 20270135: 95% interval [−108.49, −64.13] Elo. Not an absolute Elo, no claim at 200ms.
- End reasons: 347 no legal moves, 9 25-move draws, 35 third repetitions, 9 unresolved ply-cap draws. Excluding all nine affected pairs: 191 pairs, 122 W / 43 D / 217 L, **−88.25 Elo**, paired CI [−111.95, −66.28]. Conclusion unchanged.
- Therefore **reject D23 as a champion**. Static learned regret improvements do not directly transfer to searched playing strength, and 511 regret-labeled training roots are insufficient evidence of robust calibration. This trial provides an important negative result, not an engine failure.

Next development experiment: use all 34,707 audited WDL training records instead of restricting value calibration to the 511 regret-labeled roots. Compare WDL-only and two mixed losses (25%/50% regret) using independent WDL and regret minibatches, same optimizer budget and three seeds. Old Test excluded from development; existing validation describes calibration and candidate selection only. Fresh independent trial before any claim of strength. Unchanged champion weights and production.
