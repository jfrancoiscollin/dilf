# CONTEXT30 + native witness loss (V3), 26 December

Preregistered in [timed100 report](mtdp-rc2-native-witness-timed100.md). Same 506765 train WDL positions and 1531 teacher trees, same scratch checkpoint, optimizer and 3 seeds. Historical CTX1 11-dimensional tanh model, 5 whole-game out-of-fold predictions, train fold-only RMS, final mapper train only, all 6 fits converged. OOF MSE .168144 vs state-blind .938286. Train target .7 terminal outcome + .3 conditional, shuffle control within fold/black WDL/side-to-move preserves exact train marginal and no fixed point (permutation SHA 07ad45f8a00f27f9ee68f80bb7bb2a9b826c1309e2345214c15a0e8f776f682e).

Fresh validation cohort seed20270361, selection SHA b0970a9a494441e436dd2d62092c87c816e148563e9ffdc7cc262086d512c2a1. 450 selected, 305 numeric full H4/6/8, 74 forced,71 terminal/mate/cap; 147882162 nodes. 301 nonterminal complete H2+capture closure trees, 26608 leaves,3135 actions, SHA 1dc99100c45a5e84ee68c91d605b26c7c605861de5320f2eb92df889d40238a4. 9 fits, all hashes verified, native parity <=1cp, zero certificate violations; 17x301 real native80 searches checked for full count, hashes, zero stderr. No locked test was read. Eligibility fixed in advance: same-seed NATIVE10 nondegraded native raw and clipped regrets, one strictly improved, true WDL NLL <=1.02 × control. Two eligible, selected CTX30_NATIVE-20270312.

| seed 20270312 | H8 raw regret cp | clipped cp | H8 optimal /301 | true WDL native NLL |
|---|---:|---:|---:|---:|
| WDL | 6.997 | 3.738 | 141 | 0.148365 |
| CTX30 | 7.757 | 3.625 |142|0.148114|
| NATIVE10 | 7.967 | 3.611 |148|0.148814|
| CTX30_NATIVE |6.850|3.419|150|0.148864|
| SHUFFLE30_NATIVE |7.728|3.761|145|0.154095|

Champion reference on these roots: raw5.635 clipped2.618 optimal176/301. NLL .195608. Candidate selected independently of match results. Candidate SHA588e1c4fec18e92bfc034718b277672ee0f3e88751b613ccebdc663b314e8ab7; matched native SHA611fe5f810cd9598bf2b4de6c9a1925155e9f8b2a696bfcbe143264548f42385; shuffle SHA0444698be94e45c28a59a128cd07ba005c5c266bd927a7e89ee6c9fed2582ba5.

Common 200 fresh openings seed20270371 SHA c5165f8ec6205c2df04ae427138ef6509b5c90890ebcf373c597bf81a7e189cc. Exclusion all corpora, ten prior opening pools, labels and 419184 tree leaf occurrences. Exact80k nodes/depth12, colors reversed, cap300, identical RC2 search. 16 result files SHA checked, 16 workers exit0, no stderr. Pair bootstrap20k seed20270372:
- Aligned vs no-context native: 183W45D172L, **+9.56 Elo [−9.56,+28.73]**, 1,598,228,969 nodes. Excluding 6 capped pairs: +8.06 [−10.75,+27.82].
- Aligned vs shuffled context: 182W44D174L, **+6.95 [−13.90,+27.85]**, 1,572,183,910 nodes. Excluding 9 capped pairs: +8.19 [−13.65,+29.17].

Both positive estimates, neither statistically established. Candidate remains experimental; no promotion. Next preregister fresh 800 paired openings (1600 games per contrast), same three frozen weights, exact80k protocol and disjoint exclusion sets including this pool. Evaluate both independently and pool with original only after reporting both, preserving paired opening units. Do not select or change weight after seeing results. If aligned effect remains inconclusive, retain as possible marginal gain only; prioritize informative training coverage.
