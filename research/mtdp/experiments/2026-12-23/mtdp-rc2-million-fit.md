# RC2 — from-scratch learning curve, 506,765 audited training positions (2026-12-26)
 
Three zero-initialized WDL logistic LBFGS fits completed on the new audited million-raw-position corpus ([audit](mtdp-rc2-million-audit.md)). All three weight hashes independently verified. Exact fold and native score agreement on 24 sampled validation positions (0 cp discrepancy for all three fits; baseline 1 cp within predefined tolerance). All three hit the 100-iteration cap; none claims optimizer convergence.

## Same fresh development cohort (57,840 positions / 2,143 games)

| Model | Training records | Native-score WDL log-loss |
|---|---:|---:|
| CURRICULUM | historical 6M | 0.195608 |
| Previous scratch | 32,008 | 0.160287 |
| Previous scratch | 134,036 | 0.151694 |
| New scratch full-wdl-1e-5 | 506,765 | 0.148491 |
| New scratch full-wdl-1e-4 | 506,765 | 0.149374 |
| New scratch full-wdl-1e-3 | 506,765 | 0.154022 |

Frozen validation selection: **full-wdl-1e-5**, SHA256 `c9c67cd7a62c4f629551e89b7eb2dba5fae5cc814616e508384a7dfbff2ace57`. Native-score WDL log-loss lower by 24.09% than CURRICULUM and 2.11% than the 134k scratch model on this same fresh development cohort. This is outcome-prediction quality on RC2-generated data, not Elo and not a three-class probabilistic calibration claim. Prior scratch NLL on a different holdout cannot be compared directly. No locked test was read. 

[Raw metrics](mtdp-rc2-million-fit.json). Fresh 400-game paired duel automatically follows the fit, opening seed20270301, all prior corpora and six prior duel pools excluded, 80k exact node budget, depth12, max300 plies; unchanged CURRICULUM reference. No promotion.
