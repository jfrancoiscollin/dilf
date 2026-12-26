# MTDP native root-search qualification — matched WDL vs tree vs witness V1

On 506,765 audited training positions (same genuinely zero-initialized scratch-trained WDL checkpoint for every arm, no CURRICULUM initialization), compare 1200 Adam continuation steps, same batches and three seeds. WDL-only, WDL + 0.25 direct minimax loss, WDL + 0.25 fixed witness bound. Train only on old 506k audited corpus and score-blind new labelled roots. Fresh locked test never read.

2850 new legal positions sampled one per game, seed20270303, 800 train +150 validation per phase. Full H4/6/8 conservative child labels, 1,089,665,892 nodes, then H2+complete compulsory capture closure; final cohort 1531 train /281 dev, 165,346 leaves, 18,906 actions. 31,174 witness leaf references (−81.15% potential reads, not wall time). Fixed affine witnesses, H8 regrets c=min(max(r−10,0),50)/100. All 9 models export exact fold, hashes independently checked, native parity 24/24 max0. Numerical subgradients and exact-tree bound checks pass; no native selective equivalence asserted. 3091 native search validations (11 models ×281), exact history, 80k exact node budget, TT cold.

| Model | Native root regret cp | Clipped 10cp | Native WDL NLL |
|---|---:|---:|---:|
| SCRATCH | 12.512 | 4.655 | 0.148491 |
| CURRICULUM | 5.295 | 2.512 | 0.195608 |
| WDL-20270311 | 8.142 | 4.021 | 0.147939 |
| WDL-20270312 | 10.598 | 4.395 | 0.148365 |
| WDL-20270313 | 8.979 | 3.883 | 0.148081 |
| LTREE-20270311 | 9.342 | 3.947 | 0.148902 |
| LTREE-20270312 | 9.865 | 3.989 | 0.149288 |
| LTREE-20270313 | 9.658 | 4.082 | 0.149280 |
| LCERT-20270311 | 9.260 | 3.968 | 0.149491 |
| LCERT-20270312 | 7.730 | 3.630 | 0.149726 |
| LCERT-20270313 | 8.263 | 3.779 | 0.149865 |

**No candidate met the frozen strict criterion** (non-degraded NLL and raw/clipped regrets vs same-seed WDL continuation, at least one strict improvement). LCERT seed20270312 improves raw regret 10.598→7.730cp (−27.1%), clipped 4.395→3.630 (−17.4%), H8 optima 123→146/281, at +0.917% native WDL NLL. Seed20270313 also improves raw/clipped, seed20270311 does not improve raw. This is a useful diagnostic trade-off, not an Elo finding. CURRICULUM remains better in regret; champion unchanged. Elapsed fit-only per seed in raw metrics; witness objective not yet robust wall-time claim. 

Next experiment predeclared: reuse matched WDL continuations; fit native rounded convex witness envelope (proved independently in [the native certificate report](mtdp-native-rounded-witness.md)) at λ=.05/.10/.25 on same labelled training data and seeds. New score-blind 450 validation roots from previously unlabelled games, no fit on those roots. Native root-search qualification vs same-seed WDL, raw/clipped regret non-degraded with at least one strict improvement and native dev WDL NLL ≤1.01× control. The 1% tolerance is an explicitly new research gate to select an Elo experiment, not promotion. Future duel on new paired openings only; no locked test consumption.

[Machine-readable V1 results](mtdp-rc2-million-witness-v1.json).
