# Pure MTDP G4 — opening length diversity and independent replication

## Conclusion (28 December 2026)

A longer-opening self-play extension improves the frozen own G4 by +17.39 Elo [6.37, 29.02] over 1,200 games, including a robust cap-free comparison (+19.39 [7.87, 30.95]). However, the direct comparison versus the equal-volume standard extension is only +1.45 [-10.14, 13.03]. Thus an experimental generation improvement is demonstrated, **not an intrinsic improvement from longer openings**. The standard extension is +11.01 [-0.29, +22.62], narrowly inconclusive. The 64k previous pilot was inconclusive; these data suggest additional informative volume can still help but cannot identify a scaling curve or causal dose effect. No production promotion.

## Matched data

Same strictly autonomous frozen WDL G4 (SHA 9fd68b1578d836039ae35c29ab64a67ace2ec11a0332d263323b64cb3e8443a4), no external labels/model/data. Two 128k raw arms, 8 × 16k shards, 8k nodes per move, epsilon10 decay60, random legal opening lengths 12/16/20/24 vs 24/28/32/36, separate seeds 2027063500–3507 vs 2027063600–3607. No cap labels; native replay and exact trace/WDL audit. Fixed common 319,651 train rows plus 69,651 canonical new per arm (389,302), excluding union of both full new heldout histories and all prior lineage/pilot holdouts (681,228 keys); match whole-game node prefixes within each train shard, then deterministic game order truncation. Same zero-init WDL L-BFGS400 L2 1e-4; both stop at iteration limit, gradients .000515867 and .000634594, not converged.

| Measure | Standard | Long |
|---|---:|---:|
| Raw games / caps | 4,417 /110 | 5,295 /90 |
| Raw W/D/L positions | 52,685/23,172/52,143 | 53,026/22,759/52,215 |
| Raw unique vs base | 92,782 | 92,781 |
| Matched prefix generation nodes | 3,077,057,922 | 3,076,785,179 |
| Matched new positions / games | 69,651/2,626 | 69,651/3,193 |
| New native phase-pattern coordinates | 9,392 | 9,886 |
| Novel activations | 12,332 | 13,168 |
| Nonzero activations | 1,112,424 | 1,112,904 |
| Prior freq <5 | 46,844 | 47,848 |
| Prior freq <20 | 141,688 | 144,936 |
| CTX2 coarse sign signatures | 10,733 | 10,513 |
| Early/middle/end positions | 22,195/27,227/20,229 | 14,166/34,393/21,092 |
| Matched W/D/L | 32,832/4,337/32,482 | 33,409/3,152/33,090 |

Generation cost prefix difference 0.00886%. More long-opening games but different composition. Novel occurrences +6.78%. In a separate exact diagnostic by piece-count stratum, early novelty rate 1.20579% vs 1.50007%; middle 1.54672% vs 1.48250%; end .40787% vs .47922%. Standardized to pooled activation weights (.26143,.44304,.29552), 1.12103% vs 1.19060% (+6.21%). Thus coarse standardization retains the descriptive aggregate gain but not within every phase; neither this nor sign signatures measure strategy / decision quality.

## Native results

Paired opening colors, fresh 80k exact node budget, D12, cap300, 20,000 pair bootstrap. First 200 pairs per contrast, seed2027060718; replication 400 pairs seed2027060719, disjoint opening pools (SHA 831e7f5c8f3509e580f9eb6e7602abcb527a2d18769f022ed5d23c38124ff01a and 5c15a011ac549f2e9b13aa46db4444d42bbed7cc0e95d6ee78ed1969888262e5). 3,600 games total; no overlap of either pool with raw trace positions or old pools. Independent verification 17,724,510 trace rows, 30 earlier pools, 88,739 label positions and 9,641 rollout trace rows.

| Contrast | Initial 400 Elo (CI) | Replication 800 Elo (CI) | Pooled 1,200 W/D/L | Pooled Elo (CI) | Cap-free Elo (CI) |
|---|---|---|---|---|---|
| Long vs standard | -6.95 [-27.85,13.03] | +5.65 [-7.82,19.13] | 515/175/510 | +1.45 [-10.14,13.03] | +3.68 [-7.97,15.33] |
| Standard vs parent | +18.26 [-0.87,37.49] | +7.38 [-6.95,21.74] | 532/174/494 | +11.01 [-0.29,22.62] | +9.67 [-2.11,21.48] |
| Long vs parent | +16.52 [-2.61,34.86] | +17.82 [3.47,31.79] | 547/166/487 | +17.39 [6.37,29.02] | +19.39 [7.87,30.95] |

Strongest experimental extension is LONG pending the next separate comparison; it is not shown superior to STD at matched volume. Do not equate significance against parent in one arm and not the other with a significant difference between arms. No model changed in production.

## Next: isolate novelty-based learning value

The same audited extension pool supplies 139,279 unique canonical new positions after cross-arm dedup. Score each using mean (1 + prior native phased coordinate frequency)^(-1/2), independent of terminal result. From exact source arm × total pieces × king-count bucket × WDL strata choose the top half by rarity versus hash-random half; 69,476 each plus identical base, 389,127 training rows; overlap 34,898 is reported, not independent samples. No new generation cost; same learning size and optimization. Independently reconstructed quotas, row identities, and novelty counts.

RANDOM vs RARE: new coords 10,096 vs 17,660 (+74.9%); occurrences 12,584 vs 25,474 (+102.4%); prior<5 occurrences 47,096 vs 93,014; prior<20 142,820 vs 252,200; mean rarity .120585 vs .166107. This deliberately isolates one proxy, not the five-axis quality/strategy score. The pilot has started sequential zero-WDL L-BFGS400 fits followed by 1,200 paired native games (seed2027060721); no new weights accepted until actual strength checks. Rarity only may amplify atypical or low-quality examples. If no gain, evaluate decision relevance and trajectory/game-level pedagogical scoring rather than maximizing rarity.

Checksums: opening match 1103888769721bf235e0635fd0ce361908f3025136aea9bdfe87ba4060b099a0; verified match 51274efa1c3023e726a88f6dd7eeb4c84b4aaf98b8450643777d5808365519b1; phase diagnostic af0aaa5956e9cd9f334571fd8fd7afa85e4f6eb6ad45331f58de46f1642235c9; native fit 06aa684b49817952c8f389a14617bd55edd52ee1797f96f55f7071065f549140; first duel verification dadd711af99ae2cd9e118e36202d43a0b9db3ad59bdef6e9cccdb27cb590bf32; replication verification 93648b10b21493d57a8458466852fac7d2cdf84ae0fef5dbd2ba7460a65ec127; rarity prep 46cd37bb200b08690b84973f476305a7157530d4355c9dd83b5f377e18f7b168; independent verify 9dfd1c19d3b7abdd60c795e4a28d495484221dd99d54e9fe23ab11cab8f963b7.