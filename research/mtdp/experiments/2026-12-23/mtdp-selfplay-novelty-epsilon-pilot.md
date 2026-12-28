# Pure MTDP G4 — self-play diversity pilot (28 December 2026)

## Result

Doubling early exploration from 10% to 20% did not improve novel pattern coverage or playing strength in this controlled pilot. Neither extension demonstrated a strength gain versus the frozen parent. This is a local negative result, not evidence that diversity or more data cannot help.

## Protocol and provenance

Common G4 WDL frozen own lineage, SHA-256 9fd68b1578d836039ae35c29ab64a67ace2ec11a0332d263323b64cb3e8443a4. G0 was strictly zero; no outside teachers, labels, weights, positions or opening books. Two disjoint generations of 64,000 positions (8 shards × 8,000); random legal opening lengths 12/16/20/24, 8,000 nodes per move, exploration decay 60, same native rules/search. Seeds 2027062500–2507 and 2027062600–2607. Full native replay and exact trace/WDL audit; unresolved capped games not labeled. For training, use common prior 319,651 rows, union of 507,618 full heldout-history keys, equal per-shard whole-game prefix node budgets, equal new count 34,701, deterministic game-order truncation (at most one partial final game), exclude repeated canonical state keys. Total train per arm 354,352, no shared evaluation labels. Independently reconstructed rows and node budgets.

| Metric | Standard 10% | Diversified 20% |
|---|---:|---:|
| Raw games | 2,206 | 2,262 |
| Capped games | 42 | 39 |
| Raw W/D/L positions | 25,803 / 12,397 / 25,800 | 26,280 / 11,429 / 26,291 |
| Raw training states new vs common base | 46,439 | 46,553 |
| Matched train prefix nodes | 1,508,791,456 | 1,508,885,744 |
| Matched new positions | 34,701 | 34,701 |
| Matched games | 1,321 | 1,360 |
| New native phase-pattern coordinates | 5,248 | 4,844 |
| Activations at previously unseen coordinates | 6,688 | 5,994 |
| Total nonzero pattern activations | 554,128 | 554,192 |
| Activations at prior frequency <5 | 24,028 | 22,804 |
| Activations at prior frequency <20 | 72,504 | 68,640 |
| Coarse context sign signatures | 7,162 | 7,156 |
| Early / middle / end | 11,404 / 13,540 / 9,757 | 10,824 / 14,289 / 9,588 |
| Matched W/D/L positions | 16,016 / 2,448 / 16,237 | 16,291 / 2,158 / 16,252 |

Matched generation node difference 0.00625%; novel coordinate count -7.7%, novel occurrences -10.4%. These counts are descriptive, not independent samples, and composition/phase can contribute to the difference. More unique full states need not mean more novel learned patterns. Coarse context signs are not human strategic plans. The comparison limited the native optimization to 400 identical zero-init logistic L-BFGS iterations (L2 1e-4, gtol 1e-4, maxcor20); both hit iteration limit, gradient infinity norms .00092833 and .00109641, respectively, so no assertion of optimizer convergence.

## Native results

1,200 games, 200 independent opening pairs per contrast, colors reversed, 80k exact node budget, D12 cap 300; seed 2027060717 and opening pool SHA 819d8542d569bfac0ec0fde842507cd60e1035d430f0901c99b227bbf0303192. Pair bootstrap 20,000 resamples. Guard independently checked 16,620,395 trace rows, 28 prior opening pools, 88,739 label positions, 9,641 rollout trace rows.

| Candidate vs reference | W/D/L | Elo | 95% pair CI | Cap-free Elo (CI) |
|---|---|---:|---|---|
| 20% vs 10% | 173/48/179 | -5.21 | [-22.62, +12.17] | -4.57 [-22.89,+12.81] |
| 10% vs parent | 179/43/178 | +0.87 | [-16.52,+18.26] | 0.00 [-18.02,+17.12] |
| 20% vs parent | 172/53/175 | -2.61 | [-20.87,+14.77] | -0.90 [-19.02,+17.20] |

No promotion. Inconclusive strength differences; no evidence for blind exploration escalation. A small additional corpus may simply be insufficient; additional unique examples can still have marginal value even if their motif coordinates are known.

## Next bounded comparison

Use same frozen G4 and own legal random opening mechanism, **128k raw per arm** (8×16k), both epsilon10 decay60, not a higher epsilon. Standard opening lengths 12/16/20/24 vs longer 24/28/32/36 respectively, separate fresh seeds 2027063500–3507 and 2027063600–3607. Compare novel phase-pattern count, rare frequencies, composition and Elo using matched node prefixes, same training counts, strict union of both new heldout histories and all prior lineage/pilot holdouts. Prior pilot training data is not used. Native 400-iteration WDL fits and 1,200 paired games new seed 2027060718. Longer random beginnings may be atypical; even a higher novelty count would not prove pedagogical benefit. Test native strength and cap-free sensitivity before extending; if no gain, consider own-policy targeted rare/decision-relevant positions rather than blindly adding volume. Compare standard extension versus parent as bounded volume check, not a definitive scaling curve.

Artifact checksums: matched report 81e8048535c6916f880a9f4bb4784b336afd4bc7ecba909a2c03b748d8a8631c; independent match verification ab6b0359a53b494c38a1b265255d120e9e828b7b34e0f285a4c3c348dbf206e4; native fit report eb40f0a3f596e3e07a17dda0157843d392595f4d1ae5f20db9a6de8b961902d3; verified duels b5650a33a0b559ee28f31b5e00fa98d7db71e6a3e50b121fadfa5f98f8048ea8.