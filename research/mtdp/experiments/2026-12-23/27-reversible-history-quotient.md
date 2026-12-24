# Repetition-history quotient for fixed-horizon search
Terminal contract in prototype: no legal moves +/-30000, exact structural threefold or halfmove >= FIFTY_MOVE_PLIES draw. A future repetition can only match states after last irreversible move. Proof: capture strictly decreases total material; promotion without capture decreases number of men; at fixed material and man count, any quiet man move strictly moves aggregate rank toward promotion (white row decreases, black increases); kings' quiet moves preserve men bitboards and each king count. Thus along a legal path, same men bitboards and each king count cannot recur after an irreversible move; past states before the most recent mismatch of these quantities cannot coincide with any future state. For current position, discard prior prefix through last mismatch; sort remaining exact structural positions, truncate each multiplicity at 2; retain current state, side, halfmove clock, depth and this canonical count multiset in TT key. Terminality and transitions preserve quotient (increment count of current state then filter at child), exact model within tested convention. Ref still uses original full ordered history. Validate all depth scores, root moves, aspiration retries; compare conservative ordered-history/narrow vs narrow+count quotient preserving 150k cap. First test on 64 already selected aspiration roots, h5. If promising, independent holdout. CPU prototype not production; extra history map scan/copy can outweigh reduced node count.

## Implementation
Initial exact count-multiset reconstructed by scanning backwards until material/men mismatch, sorting and saturating at 2: 571561 -> 532256 nodes, 115867 -> 101242 reads on 58 complete depth-5 aspiration roots; too costly CPU. Incremental variant computes canonical id of root once, increments sorted multiset of parent only once per node for all quiet-king children (same previous positions), resets to empty id for captures/man moves. Terminal count by binary equal range, not scan full history. Preserve original scalar independent reference and verify exact final score/coup, same prior-depth exact values. Incremental reproduces identical discovery node/reads as canonical. No use of probabilistic hashes for identity.

## Independent confirmation
Seed 24122028; choose 32 opening IDs per lot from original 200 root lists, excluding all opening IDs in initial 50, subsequent 64, and realistic-aspiration 64. Same policy from chapter 26, halfwidth 32, no oracle; depth5 and6; cap reference 40000 per depth, cap arms 150000 per root, record abstentions. Alternate ordering four rounds per cohort on cores 2/3 (two each). At h5 61/64 roots complete, 507468 ->474279 nodes (−6.54%), 118751->100236 reads (−15.59%), zero divergence. At h6 46/64 complete, 906855->767286 nodes (−15.39%), 211722->155550 reads (−26.53%), zero divergence. Counts per root are identical across rounds; CPU pooled −28.79% h5 and −37.97% h6, median per round/cohort −20.92% and −34.00% respectively. Timing short/noisy; h5 one round slightly worse, h6 all eight favorable. These are fixed-horizon research prototype comparisons, not Jass gains. No comparison to permissive board-only TT yet.

## Critical boundary
Actual Jass RC1 search.cpp already scans repetitions back by 2 capped to halfmove_clock (one previous encounter as search draw), and probes TT by position hash; the prototype's D3 two previous occurrences differs. These results thus do not indicate that today's Jass TT will accelerate. Rather, they establish a sufficient exact quotient to restore safe history-aware TT sharing compared with conservative full-history keys. Jass has qsearch, selective extensions/reductions, null moves and mate-distance normalization; all state/history dependencies must be represented before applying. Future test: measure where current board-only TT loses decision-equivalence due to history under fixed-horizon rules and compare quotient against board-only behavior; conditionally certify board-only reuse when all legal continuations are irreversible and current terminal checked. Do not equate history-dependent draws to an unrestricted board-only TT. No production modification.

### Receipts (round, completed, requests, retries, nodes, reads, CPU sec)
```text
confirm_h5_elo_400_0_narrow.log 29 191.0 46.0 326859.0 76794.0 0.592212
confirm_h5_elo_400_0_incremental.log 29 191.0 46.0 308993.0 64215.0 0.446993
confirm_h5_elo_400_1_narrow.log 29 191.0 46.0 326859.0 76794.0 0.665217
confirm_h5_elo_400_1_incremental.log 29 191.0 46.0 308993.0 64215.0 0.271753
confirm_h5_elo_400_2_narrow.log 29 191.0 46.0 326859.0 76794.0 0.483991
confirm_h5_elo_400_2_incremental.log 29 191.0 46.0 308993.0 64215.0 0.436694
confirm_h5_elo_400_3_narrow.log 29 191.0 46.0 326859.0 76794.0 0.361097
confirm_h5_elo_400_3_incremental.log 29 191.0 46.0 308993.0 64215.0 0.366308
confirm_h5_elo_confirm_400_0_narrow.log 32 278.0 118.0 180609.0 41957.0 0.177059
confirm_h5_elo_confirm_400_0_incremental.log 32 278.0 118.0 165286.0 36021.0 0.114872
confirm_h5_elo_confirm_400_1_narrow.log 32 278.0 118.0 180609.0 41957.0 0.265951
confirm_h5_elo_confirm_400_1_incremental.log 32 278.0 118.0 165286.0 36021.0 0.117683
confirm_h5_elo_confirm_400_2_narrow.log 32 278.0 118.0 180609.0 41957.0 0.234669
confirm_h5_elo_confirm_400_2_incremental.log 32 278.0 118.0 165286.0 36021.0 0.194012
confirm_h5_elo_confirm_400_3_narrow.log 32 278.0 118.0 180609.0 41957.0 0.193797
confirm_h5_elo_confirm_400_3_incremental.log 32 278.0 118.0 165286.0 36021.0 0.169587
confirm_h6_elo_400_0_narrow.log 17 155.0 53.0 382312.0 93258.0 0.548267
confirm_h6_elo_400_0_incremental.log 17 155.0 53.0 327783.0 68777.0 0.286061
confirm_h6_elo_400_1_narrow.log 17 155.0 53.0 382312.0 93258.0 0.828042
confirm_h6_elo_400_1_incremental.log 17 155.0 53.0 327783.0 68777.0 0.563346
confirm_h6_elo_400_2_narrow.log 17 155.0 53.0 382312.0 93258.0 0.800707
confirm_h6_elo_400_2_incremental.log 17 155.0 53.0 327783.0 68777.0 0.375927
confirm_h6_elo_400_3_narrow.log 17 155.0 53.0 382312.0 93258.0 0.533754
confirm_h6_elo_400_3_incremental.log 17 155.0 53.0 327783.0 68777.0 0.411414
confirm_h6_elo_confirm_400_0_narrow.log 29 321.0 147.0 524543.0 118464.0 0.764224
confirm_h6_elo_confirm_400_0_incremental.log 29 321.0 147.0 439503.0 86773.0 0.604644
confirm_h6_elo_confirm_400_1_narrow.log 29 321.0 147.0 524543.0 118464.0 0.698819
confirm_h6_elo_confirm_400_1_incremental.log 29 321.0 147.0 439503.0 86773.0 0.540637
confirm_h6_elo_confirm_400_2_narrow.log 29 321.0 147.0 524543.0 118464.0 1.140035
confirm_h6_elo_confirm_400_2_incremental.log 29 321.0 147.0 439503.0 86773.0 0.498491
confirm_h6_elo_confirm_400_3_narrow.log 29 321.0 147.0 524543.0 118464.0 0.800456
confirm_h6_elo_confirm_400_3_incremental.log 29 321.0 147.0 439503.0 86773.0 0.51202

```
