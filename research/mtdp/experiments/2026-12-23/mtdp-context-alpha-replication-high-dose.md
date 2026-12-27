# CONTEXT-alpha: independent replication and higher-dose ablation
27 December 2026 19:33 CET. Own zero-start CTX1 lineage, G0 + its own G1 self-play. No external weights, positions, labels or teacher. No promotion or production changes.

Matched 103,772 train rows, same exact-fold tempo-stage logistic L-BFGS100, L2=1e-4, zero initialization, game-disjoint five-fold OOF CTX1 mapper. Higher .50 and .70 targets independently reconstructed exactly on every row; target SHA e26d7ec9531eeb39d4eeb6077d9edddef597dec0b761515845447020ebc82c62 and c25db53deec89ff9aefec6c45b8d24804624740a6ce87bb791df20e3fd717f9a. Models SHA 5005328fadad40ab7575ac02017302d3d715e42a29d39f4964395a6ae7008e9b and 2ccdd2c1b30c937c138ea6ed520536260b3db79e040e1c77ec54291b12a3776e.

2,800 games on 200 fresh paired openings per contrast, 80k exact nodes D12 cap300, colors reversed, seed 2027060706. Opening pool 1b971898489dd44e293d100c53ef24b2f9aa796cb864cde5133f7093766a6aed.
| candidate vs reference | W/D/L | Elo | 95% pair bootstrap CI |
|---|---:|---:|---:|
| WDL vs .30 |147/50/203|−48.96|[−72.25;−26.11]|
| schedule vs WDL |184/53/163|+18.26|[−4.34;41.01]|
| schedule vs .30 |174/54/172|+1.74|[−17.39;20.87]|
| .30 vs original WDL G2 |160/49/191|−26.98|[−48.96;−6.08]|
| .50 vs .30 |168/46/186|−15.65|[−38.37;7.82]|
| .70 vs .30 |166/50/184|−15.65|[−36.62;5.21]|
| .70 vs .50 |183/59/158|+21.74|[1.74;41.89]|

Pooled independent cohorts (800 games for each contrast, 400 distinct pairs, bootstraps across paired opening outcomes):
| candidate vs ref | Elo | 95% CI | cap-free Elo |
|---|---:|---:|---:|
| .30 vs matched-corpus WDL |+55.63|[39.25;72.25]|+56.22|
| schedule vs matched WDL |+23.92|[7.82;40.57]|+24.19|
| schedule vs .30 |−4.78|[−18.69;9.12]|−5.56|
| .30 vs original WDL G2 |−14.77|[−30.48;1.30]|−14.52|

Independently checked worker/model hashes, pair counts, stats, caps, seed pool and exact canonical non-overlap against 14,412,505 training trace rows, 20 older pools, 88,739 label positions, and 9,641 reset-rollout trace rows. Audit SHA b6d70cf35f011d89862a39b2895909b669e1e14a1ce749fb45a6169d3f60724a.

Conclusion: substantial replicated positive effect of contextual target at identical training corpus and optimizer budget, not demonstrated improvement over historical G2 lineage. .50/.70 no evidence of improvement over .30. Lower doses and schedule have not beaten .30. Use .30 as provisional reference, not globally optimal dose. All 100-iteration runs stopped at max iterations; fit convergence is potential confound. Next two-stage diagnostic: (1) identical WDL/.30 zero-init L-BFGS400 to test persistence of gain with more optimization (not call convergence reached until optimizer confirms), direct duels against each other, their 100-iteration counterparts and original WDL G2. (2) Missing factorial cell: train CTX30 on original WDL-lineage G0+its own WDL G1 corpus, exact reconstructed original 106,312 train rows, game-disjoint OOF from that corpus, same zero optimizer 100 iterations. Compare against original WDL G2 and existing CTX30, and matched WDL trained on CTX lineage vs original WDL. This separates objective and self-play history (not pooling or external teaching) and permits a fresh autonomous G3 branch if stronger. Keep all external champion benchmarks read-only and no production changes.
