# Horizon-aware exact history projection
Let q be a state in canonical reversible history with multiplicity k=1 or 2. A future return to q entails at least dw=popcount(q.white_kings & ~p.white_kings) White moves and db analogously, because each quiet king move fills at most one missing target square; irreversible moves cannot return to q. For q.trait==p.trait, first possible visit is bounded below by t=2*max(dw,db); else t=2*max(0,d_other,d_mover-1)+1. Every subsequent visit must be separated by at least 4 plies (each camp must undo its change). Thus earliest third encounter >= t+4*(2-k). If > horizon d, q's past count cannot cause a draw at any descendant within horizon vs history without it. Preserve full canonical history for transitions/terminal; project only TT key by omitting these past states; keep board, trait, halfmove clock, depth. Identical projected multisets imply no possible terminal differential from omitted counts or their order; induction on reachable finite tree yields identical value. Exact D3 prototype only, not actual Jass search-path D2. Verify on 64 independent previous quotient holdout roots and 128 intentionally repetition-enriched pairs (score validation against scalar), all complete cases; benchmark node count and CPU but this is not yet selective Jass. If no gain or overhead, preserve theorem and examine efficient gating.

## Proof details
If a past q omitted from a TT key has k pre-node occurrences, it cannot complete its third encounter within the remaining depth: at least t plies to first visit and 4 per additional return. This follows because each quiet king move can fill at most one absent target square for that color, and a return requires both colors to restore their board placement (at least two moves per color). No irreversible move can return to q. Histories with identical projected multisets therefore cannot differ in terminality along any common path from the same structural state and clock, since retained counts coincide, and omitted counts cannot trigger a draw within d. Compare tree by induction, including terminal precedence. Carry the original full id for recursion; projection only keys exact TT. A prior multiplicity 0 is not an entry. Current position if k=2, t=0 remains retained at all depths and can cause draw. D2 has a distinct formula and selective extensions cannot be assumed bounded by nominal depth.

## Results
On earlier independent 64-root cohort (h6, 46 complete) from chapter 27: 767286→541078 nodes (−29.48%), 155550→87883 absolute reads (−43.50%), exact score and chosen move. Repetition stress: 256 actual historical prefixes from chapter28 at h4, all complete, verify every aspiration interval against exact scalar reference, no mismatch. Projection omits 973954/974546 and 619533/619607 historical-state entries in general search (visits counted repeatedly), and 4317799/4327525 and 4889689/4900333 in repetition-stress. These are entry occurrences, not unique states or percentage of saved RAM.

New confirmation selection frozen before scores: random.Random(24122030), 24 opening IDs per lot from initial 200 roots, excluding all openings from chapters24–27 root sets; h6 with identical 40k reference per depth and 150k cap arm. 34/48 complete, 14 cap reference abstentions. Incremental full-count TT vs projected: 521939→382782 nodes (−26.66%), 97535→63330 absolute reads (−35.07%); exact scores and first-best moves, no interval violation. Four alternating order rounds on cores2/3: CPU pooled −37.98%, median per cohort/round −41.61%, seven of eight favorable, one unfavorable. Measurements short/noisy; confirm independent engine-shaped evaluation before any production inference. Existing Jass board-only TT uses path-draw convention and selective depth; this is a correctness/efficiency improvement relative to strict prototype, not a measured Jass speedup. No weights/production change.

## Receipts
```text
new_elo_400_0_incremental.log 14 136.0 52.0 176640.0 28745.0 0.19852
new_elo_400_0_projected.log 14 136.0 52.0 136034.0 23444.0 0.120277
new_elo_400_1_incremental.log 14 136.0 52.0 176640.0 28745.0 0.14716
new_elo_400_1_projected.log 14 136.0 52.0 136034.0 23444.0 0.235061
new_elo_400_2_incremental.log 14 136.0 52.0 176640.0 28745.0 0.119159
new_elo_400_2_projected.log 14 136.0 52.0 136034.0 23444.0 0.089507
new_elo_400_3_incremental.log 14 136.0 52.0 176640.0 28745.0 0.153344
new_elo_400_3_projected.log 14 136.0 52.0 136034.0 23444.0 0.126579
new_elo_confirm_400_0_incremental.log 20 197.0 77.0 345299.0 68790.0 0.284465
new_elo_confirm_400_0_projected.log 20 197.0 77.0 246748.0 39886.0 0.150192
new_elo_confirm_400_1_incremental.log 20 197.0 77.0 345299.0 68790.0 0.335897
new_elo_confirm_400_1_projected.log 20 197.0 77.0 246748.0 39886.0 0.188747
new_elo_confirm_400_2_incremental.log 20 197.0 77.0 345299.0 68790.0 0.581931
new_elo_confirm_400_2_projected.log 20 197.0 77.0 246748.0 39886.0 0.257919
new_elo_confirm_400_3_incremental.log 20 197.0 77.0 345299.0 68790.0 0.612958
new_elo_confirm_400_3_projected.log 20 197.0 77.0 246748.0 39886.0 0.341017

```
