# RC2 zero-initialized WDL pilot — results (2026-12-26)
All six models trained from zero, no existing champion weights supplied to the optimizer. Frozen development cohort 19,082 positions from 639 disjoint games; training subset 32,008/1,042 games and full 134,036/4,402 games. Exact symmetry folded, tempo-stage, WDL logistic L-BFGS, 120 native extras. All six output SHA256 verified; 24 native engine score parity checks per candidate, max error zero; exact symmetries checked. Old test data not read by trainer. All fits hit the planned 100 iteration cap without reaching gradient convergence, so the results are fixed-budget learning-curve measurements, not fully converged optima.

| Train | Ridge L2 | Raw WDL NLL | Native NLL (rounded, drawish-scaled) |
|---|---:|---:|---:|
| CURRICULUM | historical | .270031 | .267832 |
| 32,008 | 1e-5 | .262450 | .250653 |
| 32,008 | 1e-4 | .252757 | .245666 |
| 32,008 | 1e-3 | .248571 | .245523 |
| 134,036 | 1e-5 | .246870 | .240809 |
| 134,036 | 1e-4 | .243538 | **.239667** |
| 134,036 | 1e-3 | .244667 | .242228 |

Selected solely by predeclared minimum native NLL among full corpus fits: full-wdl-1e-4, SHA256 98fef6d8f4f0fb7487fe52756586c74a8a30e4777571da8c4f3648092ff00078. 168,533 nonzero expanded weights vs CURRICULUM 491,662. Native validation NLL improves 10.5158% vs champion, 2.385% vs best small model; all three ridge settings improve with data size. These are RC2 self-play outcome predictions, not separately calibrated win/draw/loss probabilities and not evidence of superior game play. The comparison with historical 6M corpus is not controlled for training distribution, objective, or architecture.

400 games planned at 80,000 node exact per move, depth <=12, ply cap300, 200 novel paired openings (seed20270281); exclude canonical boards from three prior corpora and all labeled states/children and all five previous opening pools. Same RC2 binary and duel driver, unchanged champion hash. Selection never uses tournament results. Keep model separate: no promotion. If strength is poor, the learning curve is still informative, then consider larger but diverse RC2 corpus at 1M scale and native CONTEXT_30 labels.
