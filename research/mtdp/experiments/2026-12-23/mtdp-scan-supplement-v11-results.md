# MTDP V11 — controlled Scan supplement results, 27 December 2026

All three fits use the identical V8 mixed base (720,615 positions), exactly 24,000 additional positions per arm (6,500 early / 8,000 middle / 9,500 end), 744,615 total, strict zero initialization, logistic WDL exact-fold tempo-stage, L2=1e-4, same 100 LBFGS iterations. No quality filter, no WDL balancing, exclusion of prior/holdout and overlapping Scan keys. All three native parity checks = 0 cp; source, selections, model and match file hashes verified. Validation: 74,241 positions. Scan equal's new sample comprises 384 games; Scan asym 767; RC2 13,018. This tests the combined data source, not a pure teacher or class-balance effect.

| Supplement | W/D/L in new sample | Native validation NLL |
|---|---|---:|
| RC2 unused audited V8 | 11529/1064/11407 | 0.1284201 |
| Scan equal | 8286/7415/8299 | 0.1283260 |
| Scan asym | 7915/8185/7900 | 0.1289000 |

V8 shared-base model NLL 0.1279039. All three slightly worse on the distribution-specific validation; optimization reached the prescribed iteration limit, not convergence. No test WDL accessed.

## Elo
Fresh 200 paired openings, seed 20270496, opening SHA 63c88bbe64ed3658dc73724adf35c5ee6ed237b795429b1867d78459a3ae769f. RC2 80k nodes/depth12, max300 plies, 8 workers. 1,200 games, 24 game files verified, all workers exit 0, stderr empty, both orientations per opening. Paired bootstrap 20,000 seed 20270497.

| Comparison | W/D/L | Elo | 95% CI | Uncapped-pair Elo (95% CI) |
|---|---|---:|---|---|
| Scan equal vs RC2 (primary) | 177/49/174 | +2.61 | [-16.52,+22.62] | +2.67 [-16.94,+23.20] |
| Scan asym vs Scan equal (secondary) | 167/53/180 | -11.30 | [-30.48,+7.82] | -9.96 [-29.93,+9.96] |
| Scan asym vs RC2 (exploratory) | 170/51/179 | -7.82 | [-29.60,+13.90] | -3.60 [-26.15,+18.92] |

No confirmed Elo gain at this 24k supplement dose (3.33% of common base). Small asymmetry does not improve the natural WDL mix or show a benefit in strength. All observations inconclusive for the magnitude of the effect; this is not evidence that a much larger Scan corpus is ineffective. Given V8 and V9 also showed no confirmed improvement, turn to bounded **descriptive** quality analysis of existing trajectories; no automatic removal or prioritization of recorded games, no promotion, no production changes. The five axes requested by JF require opportunity-normalized metrics and independent strategic human anchors. Compare reference budgets, coverage and uncertainty before any filtering experiment; user requested filtering only at genuine plateau.
