# Native-rounded witness loss: independent confirmation triangle (26 December)

Fixed RC2 build (develop 037f8edd52c034edc7748bff5f0d65e63125bce4), unchanged search code, exact 80,000 nodes, depth 12, 300-ply cap, no book, one search thread. Eight workers, three sequential matches. All use the same fresh 200 opening pairs (seed 20270341; SHA256 1309662b416a6f55a86413bfdb595a00a0ac3429a920224c49106630e5899dfe). Excluded canonical board+side/color-rotation keys from four corpus traces, eight previous openings pools, root/child labels, 392,576 tree leaf occurrences. Models independently loaded and SHA verified: NATIVE10-20270313 14b0cd649d059961791cb036ac92a1c93b7a63e5c0e8153602a3fcb7ccba376d, matched WDL-20270313 72b34a1572436100f54494564eb99de819eb2561684ab951a07fb76e4c74f72b, CURRICULUM 319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1. All 24 game files verified SHA256, 200 opposite-color pairs per match, all 24 worker exits 0, zero stderr.

| Match (candidate first) | W/D/L | Elo | 95% paired bootstrap CI | nodes |
|---|---:|---:|---:|---:|
| Native vs matched WDL | 182/69/149 | +28.73 | [+7.82,+49.85] | 1,610,752,382 |
| Native vs CURRICULUM | 105/37/258 | −140.01 | [−169.49,−113.29] | 1,708,030,187 |
| WDL vs CURRICULUM | 88/34/278 | −179.45 | [−209.91,−150.30] | 1,674,136,963 |

Bootstrap 20,000 pair resamples using Python Random(20270342), empirical quantiles indices 500 and 19499. Shared-opening difference in Elo against CURRICULUM (same indices resampled for both comparisons): +39.44 [4.26,75.05]. Not assumed transitive. Excluding whole pairs with ply caps in either champion match: 189 pairs, +37.26 [1.11,74.76]. Native-WDL excluding 14 capped pairs: +29.02 [7.47,51.75]. Champion comparisons excluding their cap pairs: Native −142.16 [−171.30,−114.79] (196 pairs), WDL −179.05 [−210.62,−149.99] (193). Plies respectively 51,271 / 46,690 / 46,354.

The prior independent direct native-WDL match gave +47.19 [26.11,69.53]. This replicates a positive effect of the training objective on matched models, not a promotion over CURRICULUM. Candidate remains about 140 Elo weaker on this protocol. Next confirm at equal time budget on fresh openings, measuring actual search duration and overrun per model. Never modify production weights on these results.
