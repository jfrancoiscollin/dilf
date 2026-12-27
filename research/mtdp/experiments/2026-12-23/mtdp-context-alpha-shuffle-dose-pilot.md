# CONTEXT-alpha: G1 causal control and G2 dose ablation
27 December 2026, 19:04 CET. Pure autonomous restart; no external weights, positions or targets. Production unchanged.

## G1: same 36,034 true-zero G0 training positions; same zero initialisation and L-BFGS100, L2=1e-4. Context target permutation within game fold and terminal WDL exactly preserves the conditional marginal, verified separately (99.9889% CTX1 and 100% RICH targets changed). 1,600 paired games, 200 new openings per contrast, colors reversed, 80k exact nodes D12 cap300, bootstrap over paired openings.
| candidate vs reference | W/D/L | Elo | 95% paired CI |
|---|---:|---:|---:|
| CTX1 aligned vs own shuffle | 295/38/67 | +224.97 | [189.69,261.95] |
| RICH aligned vs own shuffle | 296/21/83 | +206.25 | [174.99,239.47] |
| CTX1 shuffle vs WDL | 123/49/228 | -93.39 | [-119.11,-68.63] |
| RICH shuffle vs WDL | 130/44/226 | -85.04 | [-111.37,-59.64] |
The alignment is critical; simple context-target smoothing is insufficient. This does not isolate a unique causal mechanism behind the improvement against WDL, nor prove persistence at later generations.

## G2: exactly same 103,772 own CTX1 branch G0+G1 admitted train positions, same cross-fitted CTX1 mapper (5 game folds), same optimizer from zero. No validation/test targets read. Reconstruction of alpha .30, .10, and generation schedule .30/.10 gives exact float32 targets independently. 2,400 paired games on a new pool.
| candidate vs reference | W/D/L | Elo | 95% paired CI |
|---|---:|---:|---:|
| WDL vs .30 |142/45/213|-62.33|[-86.89,-39.25]|
| .10 vs .30 |157/51/192|-30.48|[-52.51,-8.69]|
| schedule vs .30 |172/43/185|-11.30|[-32.23,8.69]|
| .10 vs WDL |172/50/178|-5.21|[-26.98,16.52]|
| schedule vs WDL |187/60/153|+29.60|[6.08,53.40]|
| schedule vs .10 |187/53/160|+23.49|[1.74,44.54]|
All cap-free directions concordant; exploratory multiple contrasts, replicate. Earlier .30 G2 vs *original* WDL G2 -2.61 Elo inconclusive. The positive matched-corpus effect is compatible with changed self-play distribution; cannot claim stronger absolute lineage. Alpha .30 beats lower tested constant dose; schedule not demonstrated superior. Do not select alpha from NLL or prior intuition. All fits stopped at iteration 100; optimizer sensitivity remains open.

Independent audit of 4,000 games, raw worker/model hashes and 20k pair resamples plus 14,412,505 trace rows, 18 old pools and 88,739 label positions, no opening overlap. verified-g1-shuffle-g2-alpha.json SA256 e973368df2d41a5c646a5783bafaeea11c237e4fef4a0e56e93707d5f5a7fba0. Pool G1 0c8c532770d4d1855f8f148fd94589cb522d772de24626d5701a2e08f27af8ca; G2 bf8932a9a4ffc1fcfd6bef4f57f362eac7d6e6dffdb46c7d2a352255cecaf1ff.

## Pilot: repeated independent continuations
18 score-blind distinct own train-game roots (3 each generation×phase), reset board clock 0 no history, 8 independent seeds per root, matched own frozen G00 4k eps20 or CTX1 G01 8k eps10, 144 games; 143 resolved, 1 cap unknown, 17 complete roots, 51,878,635 nodes, 9065 plies. Independently verified exact selected bitboards, mapper OOF, distinct game seeds, clock 0, budget, outcome and trace hashes. No games used for training. A=sample variance of Y; B=(m-meanY)^2-A/8 unbiased proxy only under fixed-state iid and independent predictor assumptions. Negative corrected estimates expected from sampling noise; cannot clip and mistake as calibrated evidence. Reset-state proxy not original-history value.
| generation:phase | complete roots | mean A | mean corrected B |
|---|---:|---:|---:|
| 0:early |3|.7500|.0434|
| 0:middle |3|.5417|-.0054|
| 0:end |3|.2798|.0576|
| 1:early |3|.8988|.1619|
| 1:middle |2|.0625|-.0053|
| 1:end |3|.3690|.1722|
The sample is deliberately too small for policy or optimal-alpha selection. These are diagnostic proxies and do not establish true variance or bias per phase. Capped continuation bounded rather than set draw. Report SHA a782c58cf65db92904953646d44e654930b6c737ca18354270e615a60e700855. Future theory: estimate uncertainty across independent roots, treat reset/history distinction, derive margin-safe dose, validate at same corpus/compute.

## Next
Independent matched-WDL/.30 replication, schedule vs WDL and .30, .30 vs original WDL G2; explore .50/.70 at same exact corpus and optimizer, compare both vs .30 and each other; 2800 new paired games, seed 2027060706, guard own traces/old pools/label trees + reset rollout traces. No promotion without replication, no blind new million. If high alpha promising replicate vs matched WDL and .30; test optimizer convergence vs smoothing, then G3 own lineage.
