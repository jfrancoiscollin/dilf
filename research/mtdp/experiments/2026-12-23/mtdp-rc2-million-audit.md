# RC2 — million-scale self-play audit (2026-12-26)
 
**Status:** generation and audit complete; training and tournament in progress. No champion weight has changed.

## Protocol
- Corrected RC2 develop `037f8edd52c034edc7748bff5f0d65e63125bce4`, unchanged CURRICULUM `319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1`, native deterministic 80k exact nodes.
- 8 new shards × 96,000 records, seeds 2027029002–09. 12/16/20 random opening plies for training, 16 in validation/test; no later exploration, no capped-game outcome labels.
- 768,000 new WDL records plus 256,000 previously generated = 1,024,000 raw records; this is **not** a million independent or trainable positions.
- Native legal replay and checked clock/board provenance; prior whole-game history exclusions and canonical board/side deduplication including rotation/color symmetry. Prior test/validation/benchmark pools excluded from training; fresh test and validation omit earlier traces, labelled children and all six earlier Elo opening pools. Train merges eligible old training data and deduplicated new positions.
- 25,898 new games, 1,978 capped, 3,585,990 plies replayed, 272,935,799,329 search nodes. Generation completed 16:17 Paris, audit 16:19.

## Retained splits
| Split | Positions | Games | Early | Middle | End |
|---|---:|---:|---:|---:|---:|
| Train | 506,765 | 18,024 | 179,882 | 186,473 | 140,410 |
| Validation | 57,840 | 2,143 | 21,091 | 22,115 | 14,634 |
| Locked fresh test | 59,926 | 2,236 | 21,752 | 23,246 | 14,928 |

Train includes 131,852 old and 374,913 new records after deduplication. Fresh holdouts contain fewer draws than training, an important distribution shift. The previous 32k and 134k scratch models and champion will be evaluated on the *same* new dev validation cohort, not compared by absolute NLL across different cohorts.

[Machine-readable audit](mtdp-rc2-million-audit.json). All three data SHA-256 values independently matched the audit. No raw corpus or weights included in documentation.

## Pre-registered next stage
Three zero-initialized models, WDL logistic LBFGS, exact folding, tempo-stage features, train-only pruning; L2 in {1e-5,1e-4,1e-3}, 100 iterations, maxcor20, gtol1e-4; choose lowest native validation NLL before tournament. Locked test not read by fit. 400-game paired duel against champion, same 80k exact nodes, depth12 and 300-ply cap, new opening seed20270301, all corpus and previous benchmark opening keys excluded. No production promotion absent independent qualification. 
