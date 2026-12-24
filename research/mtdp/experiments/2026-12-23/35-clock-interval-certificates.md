# Clock validity certificate, separate from history projection
D25 check is threshold on nonnegative halfmove clock C in [0,50]; terminal-without-moves and D2 repeat independent of C (D2 exact canonical suffix history, not actual Jass path+clock semantics). Nonterminal imposes [0,49], D25 draw alone [50,50]. A reversible child clock = C+1: pull back child's interval by -1, intersect [0,49]. A man move/capture resets C'=0: child constraint discharged, but parent nonterminal [0,49] remains. Lower bound at max cutoff needs witness only, upper min dual; full node intersects all child supports. Return score interval with two int8 clock endpoints. A TT key contains state/trait/depth and D2 geometric projected context independent of C; equivalence for each C proven previously. Strict arm includes exact clock in key; cert variant uses clock range predicate. Both have same fixed eight-entry buckets and same move ordering and no window narrowing, to isolate intervention. Fixed horizon not selective Jass, no claim of Elo or production effect.
Synthetic 100 random graphs, 51 clocks in random permutation, depth3–6, every returned interval checked at all compatible clocks against oracle. Then 64 near-clock actual game roots (frozen prior chapter34), replay exact history/clock, same D2 static model and independent scalar reference, h5/6 aspiration with previous value ±32. Test natural clock first, then deliberate repeated hypothetical clocks on same board/history (counterfactual query reuse, not real-game frequency) to exercise cross-clock soundness. No production modification.

## Proof
For fixed structural state s, horizon d and projected D2 set history H (projection safe for every C), a result interval [l,u] is accompanied by clock domain [a,b] such that for every C in the domain, true finite minimax V(s,d,H,C) lies in [l,u]. Terminal by lack of legal moves or already repeated gives full domain [0,50]. D25 alone gives [50,50]. Nonterminal or static leaf restricts [0,49]. A reversible successor translates C'=C+1, pullback [max(0,a−1),min(49,b−1)]. Irreversible child resets C'=0; its constraint is satisfied independently of C, but parent still requires [0,49]. Null/phantom reentry not included. At max fail-high retain only the witness child's pulled-back domain, at min fail-low dual; complete nodes intersect all domains and aggregate score bounds. Induction on depth yields contract, including compatibility of history quotient separately for every C. A TT hit is allowed only if current clock lies in stored interval AND score bounds answer the requested window. Two signed 8-bit integers suffice (domain 0..50); both arms use identical fixed 8-entry map bucket, no extra allocation for condition. Does not cover Jass path+clock semantics or selective search. 

## Experiments
Synthetic 100 random graphs, 40,800 requests to strict/cert arms, every compatible alternative clock checked against memoized oracle: 844641 domain checks, zero violations; strict 367721→60253 nodes (−83.61%) in artificially exhaustive clock queries, average domain width 41.40/51.

Natural actual positions, previously frozen near-clock 64, h6: 24 completed, 40 reference caps, 526888→497331 nodes (−5.61%), 61800→51900 reads (−16.02%), 49873 cross-clock TT hits, no discrepancies. Independent opening-disjoint holdout seed 24122036 from original high-clock pool excluding chapter34 opening ids, 32 + 23 available (55), h5 52 complete, h6 33 complete. h5 single-round unique counts 532479→515159 nodes (−3.25%), 62926→58279 reads (−7.38%); h6 643222→619322 (−3.72%), 57148→50615 reads (−11.43%), 69304 cross-clock hits; 0 divergence in exact scores and first-best moves, including all aspiration windows. Four completely sequential alternating-arm rounds on cores2/3: CPU h5 −11.33% pooled / −11.52% median, 7/8 favorable; h6 −3.89% pooled / −4.77% median, 6/8 favorable. Short/noisy (one h6 round −34.48% benefit), not a strong engine speed estimate. Earlier timing runs overlapped a compile/test and are not used in CPU result. Node/score receipts identical across repeats.

Counterfactual stress on actual boards and same history set, fixed h4: vary initial clock across original and 0,10,20,30,40,44,47,49, intentionally not all legal game histories, preserve D2 full history for reference. 560 queries (all complete) strict 837787→191537 nodes (−77.14%), absolute reads119609→28447 (−76.22%), 11089 cross-clock hits; exact scores and moves. This is diagnostic of parameter reuse, NOT normal Jass speed. 

Conclusion: retain mathematical certificate and prototype. Unlike previous global clock guard, the mechanism itself proves applicability in its fixed-horizon model. To transfer, develop separate exact clock/repetition contracts for selective bound witnesses; no production modification. Jass regular path_contains scans only suffix capped by clock and null/phantom reentry complicate its semantics. Do not equate this prototype's gain with production Elo.

## Sequential independent timing receipts (complete cases, nodes, reads, CPU, cross hits, total domain width, stores)
```text
timing_h5_elo_400_0_0.log 31 351739.0 41043.0 0.265145 0.0 10835360.0 222691.0
timing_h5_elo_400_0_1.log 31 340018.0 38110.0 0.21385 22681.0 10060621.0 207169.0
timing_h5_elo_400_1_0.log 31 351739.0 41043.0 0.279143 0.0 10835360.0 222691.0
timing_h5_elo_400_1_1.log 31 340018.0 38110.0 0.231735 22681.0 10060621.0 207169.0
timing_h5_elo_400_2_0.log 31 351739.0 41043.0 0.225231 0.0 10835360.0 222691.0
timing_h5_elo_400_2_1.log 31 340018.0 38110.0 0.215439 22681.0 10060621.0 207169.0
timing_h5_elo_400_3_0.log 31 351739.0 41043.0 0.251256 0.0 10835360.0 222691.0
timing_h5_elo_400_3_1.log 31 340018.0 38110.0 0.216587 22681.0 10060621.0 207169.0
timing_h5_elo_confirm_400_0_0.log 21 180740.0 21883.0 0.123158 0.0 5178020.0 108017.0
timing_h5_elo_confirm_400_0_1.log 21 175141.0 20169.0 0.125706 11624.0 4817437.0 100791.0
timing_h5_elo_confirm_400_1_0.log 21 180740.0 21883.0 0.124772 0.0 5178020.0 108017.0
timing_h5_elo_confirm_400_1_1.log 21 175141.0 20169.0 0.122096 11624.0 4817437.0 100791.0
timing_h5_elo_confirm_400_2_0.log 21 180740.0 21883.0 0.135231 0.0 5178020.0 108017.0
timing_h5_elo_confirm_400_2_1.log 21 175141.0 20169.0 0.121493 11624.0 4817437.0 100791.0
timing_h5_elo_confirm_400_3_0.log 21 180740.0 21883.0 0.134713 0.0 5178020.0 108017.0
timing_h5_elo_confirm_400_3_1.log 21 175141.0 20169.0 0.117352 11624.0 4817437.0 100791.0
timing_h6_elo_400_0_0.log 19 414531.0 36887.0 0.264861 0.0 10174144.0 214858.0
timing_h6_elo_400_0_1.log 19 397577.0 32299.0 0.232604 48133.0 9103253.0 193388.0
timing_h6_elo_400_1_0.log 19 414531.0 36887.0 0.272494 0.0 10174144.0 214858.0
timing_h6_elo_400_1_1.log 19 397577.0 32299.0 0.26227 48133.0 9103253.0 193388.0
timing_h6_elo_400_2_0.log 19 414531.0 36887.0 0.281664 0.0 10174144.0 214858.0
timing_h6_elo_400_2_1.log 19 397577.0 32299.0 0.24738 48133.0 9103253.0 193388.0
timing_h6_elo_400_3_0.log 19 414531.0 36887.0 0.253008 0.0 10174144.0 214858.0
timing_h6_elo_400_3_1.log 19 397577.0 32299.0 0.246417 48133.0 9103253.0 193388.0
timing_h6_elo_confirm_400_0_0.log 14 228691.0 20261.0 0.16335 0.0 5576722.0 121478.0
timing_h6_elo_confirm_400_0_1.log 14 221745.0 18316.0 0.166643 21171.0 5088971.0 111701.0
timing_h6_elo_confirm_400_1_0.log 14 228691.0 20261.0 0.152422 0.0 5576722.0 121478.0
timing_h6_elo_confirm_400_1_1.log 14 221745.0 18316.0 0.14361 21171.0 5088971.0 111701.0
timing_h6_elo_confirm_400_2_0.log 14 228691.0 20261.0 0.126199 0.0 5576722.0 121478.0
timing_h6_elo_confirm_400_2_1.log 14 221745.0 18316.0 0.169714 21171.0 5088971.0 111701.0
timing_h6_elo_confirm_400_3_0.log 14 228691.0 20261.0 0.150547 0.0 5576722.0 121478.0
timing_h6_elo_confirm_400_3_1.log 14 221745.0 18316.0 0.131219 21171.0 5088971.0 111701.0

```
