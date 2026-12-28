# Pure MTDP G5 — matched rarity selection results and nested volume continuation

28 December 2026, 03:31 CET. **Doubling rare-motif coverage did not demonstrate extra playing strength.** Do not promote the rarity selection or equate novelty with pedagogical quality. The longer-opening G5 extension already established +17.39 Elo vs frozen G4 (direct equality vs corresponding standard extension); use that supported experimental parent for continued pure self-play. No production modification.

## Reproducible selection

From the same two verified own-G4 self-play corpora, 139,279 canonical unique new candidates (23 cross-arm duplicate states removed); 319,651 identical prior rows. Rarity = mean of (1 + prior exact-fold phased native motif occurrence count)^(-1/2) for active nonzero pattern coordinates. Outcome-blind score; same counts within each source arm × total pieces × king count bucket (0,1,2,3+) × WDL cell, taking floor(half) highest-rarity versus deterministic hash-random half, seed 2027062801; ties hash-ranked. No altered outcomes, no teacher, no additional generation cost. 69,476 new positions per arm, 389,127 total train, overlap 34,898. Independently reconstructed quotas, rank, records, source identity and counts. These are two related selected datasets, not independent samples.

| Metric | RANDOM | RARE |
|---|---:|---:|
| Mean rarity | .120585 | .166107 |
| New native pattern coordinates | 10,096 | 17,660 |
| New-coordinate activations | 12,584 | 25,474 |
| All activations | 1,109,848 | 1,110,576 |
| Prior frequency <5 | 47,096 | 93,014 |
| Prior frequency <20 | 142,820 | 252,200 |
| Trainable coords | 172,082 | 179,646 |

+102.4% novel activations, not intrinsically higher learning value. Same 400-iteration zero-init WDL logistic L-BFGS; both hit iteration limit, gradient norms .0004580 and .0009844 (gtol .0001).

## Native results

1,200 games, 200 fresh pairs per contrast, colors reversed, 80k exact node budget D12 cap300, bootstrap 20,000 pairs; seed2027060721 poolf8f19cc1678a0237b5501e0a0e587555ec23d1eceb6ea80c7cf40f9af91f1981. Independent check 17,724,510 trace rows, 31 prior opening pools, 88,739 label positions, 9,641 rollout traces. All three comparisons inconclusive.

| Candidate vs reference | W/D/L | Elo [95% CI] | Cap-free Elo [CI] |
|---|---|---|---|
| RARE vs RANDOM | 167/59/174 | -6.08 [-24.36, 12.17] | -3.64 [-21.86, 14.56] |
| RANDOM vs G4 | 182/51/167 | +13.03 [-5.21, 31.35] | +15.80 [-2.79, 34.48] |
| RARE vs G4 | 169/67/164 | +4.34 [-13.03, 21.74] | +6.54 [-11.21, 24.32] |

This is a null-strength result of one specific hard top-half rarity rule in a bounded corpus, not evidence that all rare positions are unhelpful. Some atypical or noisy rare examples may not inform decisions; uncertainty and optimization gap remain. Do not select solely on raw novelty, and retain the established distinction between game quality, learning value, tactical and strategic information.

## Next bounded training-volume test

Use the verified longer-opening G5 extension as frozen parent (SHA 292953d613984cab7597ca2198dcb55097dc304ab7439473e4d6af7c53dc4cff), whose own actual training corpus is 389,302 rows. Generate 256,000 new positions solely with that parent, both sides, 8 ×32k raw shards, node budget 8k/move, epsilon10 decay60, random legal opening lengths 12/20/28/36, seeds2027064600–4607. No external teachers, seed file, caps as labels, or production alteration. Audit all native legal moves, labels and clock histories; freeze union of all past lineage/pilot holdout and new validation/test full histories, exclude overlapping game trajectories. Cumulative base is the *actual* selected LONG training corpus minus any new holdout collision. Construct full eligible additions and exact nested half by seed2027064601 hash-ordered game prefixes (partial final game at most). Same optimizer and new test pool seed2027060722; full vs half, each vs parent with 200 opening pairs initially. Both subsets share generated data: compare training dose at fixed sampling policy, not causal generation compute cost. Preserve decoded per-decision depth, nodes, actual selected-vs-search-best deviation and capture indicators in provenance; these are search descriptors, not calibrated game quality or strategic score. A separate informative-decision validation should compare independent deeper own search on representative roots/alternatives before using a relevance filter.

Artifact SHA: rarity prep46cd37bb200b08690b84973f476305a7157530d4355c9dd83b5f377e18f7b168; selection verified9dfd1c19d3b7abdd60c795e4a28d495484221dd99d54e9fe23ab11cab8f963b7; native fit33f36a6ba229a5ff99a90c0609ab1ca813fb7a4d68496b4c9136fd3f3838a740; RANDOM47a8ce360d33ae3f1ccfdcb1370e2fbb985b8a8ef790ca1bc8530bfad1373525; RAREf06b355f14722c3132739c12a6365b028ccd35912716cd15c011a33a05092d09; duels verified3529b222b3e7c706e93722cad25ccda16d66322b2a52d18a0655b23c5e0c05f9.