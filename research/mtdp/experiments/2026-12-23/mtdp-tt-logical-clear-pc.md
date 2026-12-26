# MTDP — logical TT clearing, independent PC replication (2026-12-26)

## Hypothesis and protocol
Replicate [the cloud logical TT clearing experiment](mtdp-tt-logical-clear.md) on the intended Ryzen 7 PRO 4750U Windows/WSL training machine. The baseline eagerly clears clusters; the candidate uses a 16-bit independent epoch, zeroes a cluster on its first store in a stale epoch, treats stale probes as misses and resets stamps on wrap. This is separate from the replacement generation. No production source or model weights altered.

Two isolated native Release builds, same flags and exact-depth search from the previously audited H4/6/8 labeling pipeline; only `src/tt.cpp` and `src/tt.hpp` differ. Both built using CMake with the same T3/F6 object linkage. Initial standalone link failed because those objects are deliberately separate from jass_lib; failed build retained, corrected both isolated builds identically. The failure is not a benchmark observation.

64 score-blind validation roots sampled (seed 20270251) from new expanded labeled games, full legal actions, H4/6/8 (child depth H−1), no mate/terminal/incomplete labels. Exact full history and halfmove clock reconstructed before each root. Three crossover rounds (alternating A/B and B/A), one WSL logical CPU core 0. For every search, both variants must match the existing reference labels exactly: move identity, child FEN, halfmove clock, score, attained depth, node count and stop code. Timing includes reconstruction and all label requests, excludes builds/initialization. No separate training quality or Elo claim.

## Result
| Metric | Baseline | Epoch |
|---|---:|---:|
| Total wall seconds | 23.857607 | 8.981398 |
| Searches per arm | 5,535 | 5,535 |
| Nodes per arm | 60,674,778 | 60,674,778 |
| Root/round observations | 192 | 192 |

**62.354% wall-time reduction, 2.656× throughput**, replicated in all three rounds: 61.550%, 62.768%, 62.750%. Zero score, choice, depth, node or stop-code differences from prior reference. Both stderr files empty. All 192 pairs completed. This is a label-production throughput gain, not an engine-strength claim or production promotion. The PC sizing and physical-clear costs differ from cloud; the independent result is consistent with the direction of the previous cloud experiment.

Artifact SHA256:
- paired comparisons JSONL: 40ec90e79a732c693735e30b6be0088159ba4742442c0ad970261ba9596ad0de
- baseline driver: 320ed66c06705ed916c85858553635b425f15b5ce3e63faf18d759a270101fe3
- epoch driver: c387d3c19652a7a56b646b3e9c15e2a38c86112907f735cf65693a4a0d0295ad
- CURRICULUM weights: 319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1

Next: use the isolated label-generation binary for new, informative independent learning data, with exact trace regression and versioned provenance. No need to scale corpus or change champion just because generation is faster.
