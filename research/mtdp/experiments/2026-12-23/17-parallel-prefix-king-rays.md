# Parallel-prefix king rays — proof, candidate and initial benchmark

Reference: direct diagonal specialization (chapter 16), itself a separate experimental extension of released RC1. CURRICULUM unchanged.

## Directional disjointness theorem
Let K be kings, E empty playable squares, K∩E=∅. Fix a diagonal direction d. If two distinct source kings can reach x along this same direction, both lie on the same line behind x. The nearer king lies between the farther king and x, violating emptiness of that path. Thus each reachable square in a fixed direction has a unique source and distance, so frontiers F_i=S_d^i(K) with intermediate empty constraints are disjoint for different i. Therefore the sum of popcounts of consecutive frontiers can be replaced by popcount of their union, even with multiple kings. Do not OR the four directions before counting mobility, since different kings/directions can overlap. The original reach union feature still ORs directions unchanged.

Let P_d be the set of endpoints with last d squares empty, P_1=E, P_(2d)=P_d∩S^d(P_d). Initialize G=K. For d=1,2,4,8 update G := G∪(S^d(G)∩P_d), then update P for next stage. Inductively G is the set of all source and reachable squares at distances 0…2d−1: new endpoints add exactly d empty steps to each existing ray. Since maximum ray length on 10×10 is 9 <15, G∩E is the exact full reach. For even stride D in brick bit index the shift offset is 5 DR D+DC D/2, because source-row parity and destination-row parity agree; precomputed source-valid row/column masks prevent wrap. Valid for legal states with K∩E=∅, no use of learned values.

## Geometry checks
600 single-bit jump tests (50 squares ×4 directions ×3 strides), 5,000 single/two-king and blocker configurations plus 40,000 randomized occupancies (seed 20261224), verified 4 directional sets/counts plus aggregate against a coordinate-by-coordinate independent oracle. Zero divergence. This proof generalizes the singleton identity without falsely equating cross-direction unions with directional mobility.

## Engine results
Direct-specialized reference vs prefix; portable x86-64-v3 same six feature flags and weights. Discovery seeds 38231,69857,81673,45989; holdout 87121,26459,58787,93463. Both 32 roots (16 with kings), h9/cap16000, TT4MiB. Balanced 6×8×2 paired measurements per lot.
- Discovery 11,501 generated states, 375,551 exact searched nodes, 171,949 evals, receipt SHA b4d71916cffe40a8e2445112ae794024e9a7e41d85756b3de6b7175e6c2adc3a. Total ratio .96674, median 1.01841; core2 1.04955, core3 .87400 (mixed).
- Holdout 10,290 states, 335,264 nodes, 155,447 evals, SHA a745602776fd8ee4d76dd6d3f18eced2607a972049de8327021b09996c54170d. Total ratio .90190, median .94456; core2 .94149, core3 .86256 (both favorable).
- Pooled 710,815 identical nodes, 327,396 evals; CPU ratio .9316624 (−6.83%), median .9880974 (−1.19%) and 100/192 pairs faster. Exact tactical checks 12,533 and 13,842 nodes, receipts a8918882897b96bb7a41379dd393ae8ae1a555487550ffce3d7a9cb45ec7beb6 and b893ee7fe0fabbf62a516dceb36991f3ea99b7664e9c47f6481ba8d1694efb2a.
- **Pending**: fresh deeper three-arm RC1/direct/prefix paired timing launched for cumulative and incremental gain on equal work, not arithmetic addition of percentages. No deployment.
