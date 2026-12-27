# G5 autonomous lineage: decision after 2,000 games (27 Dec 2026)

All candidates initialized from own G04 and trained on 595,590 cumulative autonomous WDL positions (G0–G4); no external data, weights, or labels. Dense auxiliary target learned from own frozen G04 8k/80k normal search; 5,279 training and 768 validation roots. The selected dense candidate passed its development regret gate, not a held-out Elo guarantee.

| Match | W/D/L | Elo, pair bootstrap 95% CI |
| --- | --- | --- |
| WDL513 vs G04, first | 180/64/156 | +20.87 [0,+41.89] |
| WDL513 vs G04, replication | 183/55/162 | +18.26 [-4.34,+41.01] |
| Same model pooled, independent openings | 363/119/318 | +19.56 [+4.34,+34.42] |
| Dense531 vs matched WDL531 | 163/65/172 | -7.82 [-28.73,+12.17] |
| Dense531 vs G04 | 180/42/178 | +1.74 [-20.87,+24.36] |
| WDL531 vs G04 | 175/67/158 | +14.77 [-6.08,+35.74] |

80k nodes/move, depth cap 12, 300-ply cap, 200 opening pairs per comparison with colours reversed. Cap-free pooled WDL513 387 pairs +18.42 [+3.14,+33.77]. Verified 2,000 game rows, all game and opening shard hashes, model/binary hashes, scores and confidence intervals, no overlap of 600 new canonical opening keys with 4,542,051 own trace rows, six previous opening files or 60,720 label positions checked. Independent verification corrected a pooling bug in the first audit; only the two identical-model WDL513 matches are pooled. Final verification sha256 0833e7f9cc165c6dc74b178814b101c1beb7124058856534e9c3d465d9bebc08.

Decision: WDL513 becomes G05 experimental lineage (sha256 f5b7015116f48670723f7a4e8542ea45c2fafba58692f209a479e7f9df2067ce), not promotion to production. Dense value gives no confirmed Elo improvement; do not conclude the approach can never work. WDL531 not independently established better than G04, no direct claim versus WDL513. Launch 1,024,000 autonomous self-play positions, 8 shards of 128,000, 4 workers max, 8k nodes/move, 10% early exploration decay, cap labels dropped, audit automatically follows. No quality filtering. Future search-aware candidates require fresh decision holdout and real paired Elo test. Production CURRICULUM unchanged.
