# Frozen NMP tactical gate candidate, 24 Dec 16h24
Discovery: case195 opponent node after 13-18. Baseline 200k -9cp h17 36-31; 800k -69cp h18 50-44. NMP disabled alone +387/+403 cp, 28-22. Candidate A: do not run NMP when mandatory capture (!tactical already computed from legal list). A +370/+393 cp and 28-22 at 200k/800k. B opponent threat gate and C both also recover; choose A before examining remaining 12 cases due no new capture scan, simpler guard. This doesn't prove a mandatory capture always makes NMP wrong, but pass is especially suspect there. No global NMP disable. Test original 4 pivots+controls for regression and remaining 12+12 frozen from first tournament. Independent comparison Scan first all remaining 12 cases and matched controls, then same fixed node budgets Jass base vs A at root and played/best child, no other changes. Measure decisions using common Scan reference, distinguish coincident choices, possible tactical errors, and depth/no exact regret. No production modification; separate Elo only if candidate promising and user approves. Independent 200ms tournament remains incomplete and not used for validation. No timing claims from search selective change at equal nodes.

## Local candidate result
All three guards recover the specific case195 at 200k/800k; tactical-only selected before reading other Scan results (uses existing legal moves, no new scan). 200k +370 cp depth15 28-22; 800k +393 cp depth19 28-22. Baseline -9/-69 cp. The fact mandatory captures already computed means the condition itself adds no expensive move generation; altered search can change total work. No extrapolation from one case.

## Frozen matched cases and holdout
Same CURRICULUM, exact node budget 200k and 800k, fresh TT4MiB, RC1+direct both arms. Full 16 suspects +16 controls root and 16 suspects after played move. 96 receipts per arm. Outcomes compare chosen move identity (including capture mask converted to Hub notation) to independent Scan 3.1 at same node budget, not exact regret. Holdout excludes 4 discovery cases and their matched controls, leaving 12+12 (two case roots same opening 173, so not independent per position). Selection enriched in failures, not general population/strength. 

| 800k holdout (n=12 each) | Baseline Scan agreement | Guard Scan agreement |
|---|---:|---:|
| suspect before decision | 5 | 8 |
| control root | 7 | 8 |
| opponent after historical mistake | 8 | 11 |

At 200k same holdout before decision 5→8, opponent 8→11, controls 6→4 (a negative data point). At 800k historical large loss played again among holdout 2→0, all 3→0, defined as baseline/guard actually selecting played move where Scan separate played/alternative child difference >1 pawn, differing horizons not exact regret. In all 16 at 800k root agreement 6→9, controls 9→10, opponent response 9→15; in matched pairs no formerly agreeing case root/opponent loses agreement at these two budgets, but others remain unknown. No statistical confidence or Elo inferred. Candidate warrants broad compute/time check and separate long paired match if authorized. No change develop/production/weights.

## Patch
```diff
--- a/src/search.cpp
+++ b/src/search.cpp
@@ -1103,6 +1103,7 @@
         const int NMP_MIN_DEPTH  = params.nmp_min_depth;
         const int NMP_MIN_PIECES = params.nmp_min_pieces;
         if (depth >= NMP_MIN_DEPTH
+            && !tactical
             && !was_null
             && !is_mate_score(beta)
             && !(eg && params.eg_no_nmp)) {     // endgame regime: NMP off (zugzwang)

```
## Counts
```text
200000 all case 0 16 [6, 10] bothno,newonly,oldonly,bothyes [6, 4, 0, 6] bad [3, 0]
200000 all control 0 16 [7, 6] bothno,newonly,oldonly,bothyes [7, 2, 3, 4] bad [0, 0]
200000 all case 1 16 [8, 14] bothno,newonly,oldonly,bothyes [2, 6, 0, 8] bad [0, 0]
200000 holdout case 0 12 [5, 8] bothno,newonly,oldonly,bothyes [4, 3, 0, 5] bad [2, 0]
200000 holdout control 0 12 [6, 4] bothno,newonly,oldonly,bothyes [5, 1, 3, 3] bad [0, 0]
200000 holdout case 1 12 [8, 11] bothno,newonly,oldonly,bothyes [1, 3, 0, 8] bad [0, 0]
800000 all case 0 16 [6, 9] bothno,newonly,oldonly,bothyes [7, 3, 0, 6] bad [3, 0]
800000 all control 0 16 [9, 10] bothno,newonly,oldonly,bothyes [5, 2, 1, 8] bad [0, 0]
800000 all case 1 16 [9, 15] bothno,newonly,oldonly,bothyes [1, 6, 0, 9] bad [0, 0]
800000 holdout case 0 12 [5, 8] bothno,newonly,oldonly,bothyes [4, 3, 0, 5] bad [2, 0]
800000 holdout control 0 12 [7, 8] bothno,newonly,oldonly,bothyes [3, 2, 1, 6] bad [0, 0]
800000 holdout case 1 12 [8, 11] bothno,newonly,oldonly,bothyes [1, 3, 0, 8] bad [0, 0]

```
## Jass receipt first fields (case/control, id, side, budget, root/child, score, depth, nodes, stop, move)
```text
base
47 case 47 0 200000 0 2 13 200000 1 17_21_0_0_0
47 case 47 0 200000 1 353 15 200000 1 28_22_0_0_0
47 case 47 0 800000 0 4 16 800000 1 17_21_0_0_0
47 case 47 0 800000 1 368 18 800000 1 28_22_0_0_0
47 control 50 1 200000 0 14 15 200000 1 31_26_0_0_0
47 control 50 1 800000 0 14 18 800000 1 31_26_0_0_0
52 case 52 1 200000 0 103 14 200000 1 37_31_0_0_0
52 case 52 1 200000 1 327 15 200000 1 24_29_0_0_0
52 case 52 1 800000 0 100 17 800000 1 37_31_0_0_0
52 case 52 1 800000 1 310 19 800000 1 24_29_0_0_0
52 control 33 0 200000 0 148 15 200000 1 18_23_0_0_0
52 control 33 0 800000 0 159 19 800000 1 18_23_0_0_0
195 case 195 0 200000 0 28 18 200000 1 13_18_0_0_0
195 case 195 0 200000 1 -9 17 200000 1 36_31_0_0_0
195 case 195 0 800000 0 -2 20 800000 1 13_18_0_0_0
195 case 195 0 800000 1 -69 18 800000 1 50_44_0_0_0
195 control 138 1 200000 0 0 15 200000 1 21_16_0_0_0
195 control 138 1 800000 0 16 19 800000 1 43_39_0_0_0
68 case 68 1 200000 0 -30 17 200000 1 45_40_0_0_0
68 case 68 1 200000 1 29989 11 200000 1 30_8_0_0_0
68 case 68 1 800000 0 -31 24 800000 1 45_40_0_0_0
68 case 68 1 800000 1 29989 15 800000 1 30_8_0_0_0
68 control 133 1 200000 0 -20 13 200000 1 4_36_0_0_0
68 control 133 1 800000 0 -19 17 800000 1 4_22_0_0_0
191 case 191 0 200000 0 13 13 200000 1 21_26_0_0_0
191 case 191 0 200000 1 -11 16 200000 1 32_21_1_0_67108864
191 case 191 0 800000 0 17 18 800000 1 21_27_0_0_0
191 case 191 0 800000 1 -13 20 800000 1 32_21_1_0_67108864
191 control 56 0 200000 0 10 14 200000 1 20_24_0_0_0
191 control 56 0 800000 0 16 19 800000 1 20_24_0_0_0
173 case 173 1 200000 0 10 12 200000 1 41_37_0_0_0
173 case 173 1 200000 1 303 15 200000 1 25_30_0_0_0
173 case 173 1 800000 0 -2 16 800000 1 41_37_0_0_0
173 case 173 1 800000 1 301 18 800000 1 25_30_0_0_0
173 control 70 0 200000 0 3 12 200000 1 15_20_0_0_0
173 control 70 0 800000 0 -3 15 800000 1 15_20_0_0_0
7 case 7 1 200000 0 -192 14 200000 1 31_22_1_0_67108864
7 case 7 1 200000 1 183 15 200000 1 24_30_0_0_0
7 case 7 1 800000 0 -190 17 800000 1 31_22_1_0_67108864
7 case 7 1 800000 1 195 17 800000 1 24_30_0_0_0
7 control 111 1 200000 0 74 14 200000 1 32_23_1_0_134217728
7 control 111 1 800000 0 62 19 800000 1 32_23_1_0_134217728
154 case 154 1 200000 0 2 13 200000 1 34_30_0_0_0
154 case 154 1 200000 1 202 12 200000 1 22_28_0_0_0
154 case 154 1 800000 0 2 15 800000 1 34_30_0_0_0
154 case 154 1 800000 1 2 15 800000 1 10_14_0_0_0
154 control 121 1 200000 0 5 14 200000 1 31_27_0_0_0
154 control 121 1 800000 0 3 17 800000 1 31_27_0_0_0
48 case 48 1 200000 0 -65 17 200000 1 42_38_0_0_0
48 case 48 1 200000 1 156 16 200000 1 17_21_0_0_0
48 case 48 1 800000 0 -68 19 800000 1 42_38_0_0_0
48 case 48 1 800000 1 159 20 800000 1 17_21_0_0_0
48 control 25 0 200000 0 73 16 200000 1 8_12_0_0_0
48 control 25 0 800000 0 95 19 800000 1 8_12_0_0_0
66 case 66 1 200000 0 -14 14 200000 1 39_34_0_0_0
66 case 66 1 200000 1 200 13 200000 1 13_19_0_0_0
66 case 66 1 800000 0 -8 17 800000 1 28_23_0_0_0
66 case 66 1 800000 1 11 16 800000 1 21_26_0_0_0
66 control 16 1 200000 0 -20 14 200000 1 24_19_0_0_0
66 control 16 1 800000 0 -23 18 800000 1 24_19_0_0_0
114 case 114 1 200000 0 -22 14 200000 1 43_38_0_0_0
114 case 114 1 200000 1 25 14 200000 1 5_10_0_0_0
114 case 114 1 800000 0 -23 17 800000 1 43_38_0_0_0
114 case 114 1 800000 1 24 16 800000 1 4_10_0_0_0
114 control 109 0 200000 0 -17 14 200000 1 15_20_0_0_0
114 control 109 0 800000 0 -15 18 800000 1 15_20_0_0_0
71 case 71 0 200000 0 -341 14 200000 1 24_22_2_0_402653184
71 case 71 0 200000 1 346 16 200000 1 27_7_2_0_2099200
71 case 71 0 800000 0 -344 18 800000 1 24_22_2_0_402653184
71 case 71 0 800000 1 362 18 800000 1 27_7_2_0_2099200
71 control 3 1 200000 0 -9 14 200000 1 28_37_1_0_2147483648
71 control 3 1 800000 0 -11 19 800000 1 28_37_1_0_2147483648
32 case 32 0 200000 0 20 17 200000 1 29_34_0_0_0
32 case 32 0 200000 1 -3 17 200000 1 28_22_0_0_0
32 case 32 0 800000 0 10 21 800000 1 29_34_0_0_0
32 case 32 0 800000 1 248 19 800000 1 28_23_0_0_0
32 control 60 0 200000 0 2 16 200000 1 6_11_0_0_0
32 control 60 0 800000 0 20 21 800000 1 21_26_0_0_0
131 case 131 0 200000 0 -19 15 200000 1 11_16_0_0_0
131 case 131 0 200000 1 180 15 200000 1 24_19_0_0_0
131 case 131 0 800000 0 -3 18 800000 1 13_18_0_0_0
131 case 131 0 800000 1 208 18 800000 1 24_19_0_0_0
131 control 82 0 200000 0 -18 13 200000 1 14_19_0_0_0
131 control 82 0 800000 0 -18 17 800000 1 8_13_0_0_0
72 case 72 1 200000 0 -9 14 200000 1 5_46_0_0_0
72 case 72 1 200000 1 157 13 200000 1 50_45_0_0_0
72 case 72 1 800000 0 -9 18 800000 1 5_46_0_0_0
72 case 72 1 800000 1 200 17 800000 1 50_45_0_0_0
72 control 90 1 200000 0 44 12 200000 1 49_35_0_0_0
72 control 90 1 800000 0 3 17 800000 1 49_35_0_0_0
173 case 173 0 200000 0 -14 16 200000 1 11_16_0_0_0
173 case 173 0 200000 1 145 15 200000 1 32_27_0_0_0
173 case 173 0 800000 0 -13 19 800000 1 19_24_0_0_0
173 case 173 0 800000 1 180 20 800000 1 32_27_0_0_0
173 control 10 1 200000 0 -29 14 200000 1 42_38_0_0_0
173 control 10 1 800000 0 -42 18 800000 1 42_38_0_0_0
tactical
47 case 47 0 200000 0 7 13 200000 1 17_21_0_0_0
47 case 47 0 200000 1 424 16 200000 1 28_23_0_0_0
47 case 47 0 800000 0 -2 17 800000 1 17_21_0_0_0
47 case 47 0 800000 1 421 19 800000 1 28_23_0_0_0
47 control 50 1 200000 0 12 15 200000 1 31_26_0_0_0
47 control 50 1 800000 0 7 19 800000 1 31_26_0_0_0
52 case 52 1 200000 0 105 13 200000 1 37_31_0_0_0
52 case 52 1 200000 1 416 14 200000 1 24_30_0_0_0
52 case 52 1 800000 0 105 18 800000 1 37_31_0_0_0
52 case 52 1 800000 1 465 18 800000 1 24_30_0_0_0
52 control 33 0 200000 0 148 15 200000 1 18_23_0_0_0
52 control 33 0 800000 0 119 18 800000 1 18_23_0_0_0
195 case 195 0 200000 0 -13 16 200000 1 9_14_0_0_0
195 case 195 0 200000 1 370 15 200000 1 28_22_0_0_0
195 case 195 0 800000 0 -24 19 800000 1 16_21_0_0_0
195 case 195 0 800000 1 393 19 800000 1 28_22_0_0_0
195 control 138 1 200000 0 11 15 200000 1 43_39_0_0_0
195 control 138 1 800000 0 14 19 800000 1 43_39_0_0_0
68 case 68 1 200000 0 -30 17 200000 1 45_40_0_0_0
68 case 68 1 200000 1 29989 11 200000 1 30_8_0_0_0
68 case 68 1 800000 0 -31 24 800000 1 45_40_0_0_0
68 case 68 1 800000 1 29989 15 800000 1 30_8_0_0_0
68 control 133 1 200000 0 -20 13 200000 1 4_36_0_0_0
68 control 133 1 800000 0 -19 17 800000 1 4_22_0_0_0
191 case 191 0 200000 0 19 14 200000 1 21_26_0_0_0
191 case 191 0 200000 1 328 15 200000 1 31_22_1_0_67108864
191 case 191 0 800000 0 13 18 800000 1 21_26_0_0_0
191 case 191 0 800000 1 328 17 800000 1 31_22_1_0_67108864
191 control 56 0 200000 0 19 15 200000 1 20_24_0_0_0
191 control 56 0 800000 0 19 18 800000 1 20_24_0_0_0
173 case 173 1 200000 0 1 12 200000 1 41_36_0_0_0
173 case 173 1 200000 1 306 15 200000 1 25_30_0_0_0
173 case 173 1 800000 0 -3 16 800000 1 41_37_0_0_0
173 case 173 1 800000 1 307 18 800000 1 25_30_0_0_0
173 control 70 0 200000 0 1 12 200000 1 15_20_0_0_0
173 control 70 0 800000 0 0 15 800000 1 15_20_0_0_0
7 case 7 1 200000 0 -185 13 200000 1 31_22_1_0_67108864
7 case 7 1 200000 1 192 14 200000 1 24_30_0_0_0
7 case 7 1 800000 0 -191 16 800000 1 31_22_1_0_67108864
7 case 7 1 800000 1 198 18 800000 1 24_30_0_0_0
7 control 111 1 200000 0 73 15 200000 1 32_23_1_0_134217728
7 control 111 1 800000 0 73 15 800000 1 32_23_1_0_134217728
154 case 154 1 200000 0 6 12 200000 1 49_44_0_0_0
154 case 154 1 200000 1 208 13 200000 1 22_28_0_0_0
154 case 154 1 800000 0 4 16 800000 1 50_44_0_0_0
154 case 154 1 800000 1 198 17 800000 1 22_28_0_0_0
154 control 121 1 200000 0 7 13 200000 1 43_39_0_0_0
154 control 121 1 800000 0 3 15 800000 1 31_27_0_0_0
48 case 48 1 200000 0 -56 17 200000 1 42_38_0_0_0
48 case 48 1 200000 1 156 16 200000 1 17_21_0_0_0
48 case 48 1 800000 0 -117 18 800000 1 42_38_0_0_0
48 case 48 1 800000 1 121 17 800000 1 17_21_0_0_0
48 control 25 0 200000 0 63 16 200000 1 13_18_0_0_0
48 control 25 0 800000 0 73 21 800000 1 13_18_0_0_0
66 case 66 1 200000 0 3 14 200000 1 41_37_0_0_0
66 case 66 1 200000 1 187 13 200000 1 13_19_0_0_0
66 case 66 1 800000 0 1 18 800000 1 41_37_0_0_0
66 case 66 1 800000 1 196 17 800000 1 13_19_0_0_0
66 control 16 1 200000 0 -24 14 200000 1 24_19_0_0_0
66 control 16 1 800000 0 -20 16 800000 1 24_19_0_0_0
114 case 114 1 200000 0 -35 12 200000 1 40_34_0_0_0
114 case 114 1 200000 1 183 14 200000 1 16_21_0_0_0
114 case 114 1 800000 0 -38 16 800000 1 40_34_0_0_0
114 case 114 1 800000 1 175 18 800000 1 16_21_0_0_0
114 control 109 0 200000 0 -20 14 200000 1 15_20_0_0_0
114 control 109 0 800000 0 -16 16 800000 1 1_7_0_0_0
71 case 71 0 200000 0 -21 15 200000 1 24_22_2_0_402653184
71 case 71 0 200000 1 17 15 200000 1 27_7_2_0_2099200
71 case 71 0 800000 0 -26 19 800000 1 24_22_2_0_402653184
71 case 71 0 800000 1 16 20 800000 1 27_7_2_0_2099200
71 control 3 1 200000 0 -9 16 200000 1 28_37_1_0_2147483648
71 control 3 1 800000 0 -6 18 800000 1 28_37_1_0_2147483648
32 case 32 0 200000 0 1 17 200000 1 29_34_0_0_0
32 case 32 0 200000 1 238 15 200000 1 28_23_0_0_0
32 case 32 0 800000 0 -6 21 800000 1 29_34_0_0_0
32 case 32 0 800000 1 257 18 800000 1 28_23_0_0_0
32 control 60 0 200000 0 -4 15 200000 1 10_15_0_0_0
32 control 60 0 800000 0 54 19 800000 1 12_17_0_0_0
131 case 131 0 200000 0 -15 14 200000 1 13_18_0_0_0
131 case 131 0 200000 1 198 13 200000 1 24_19_0_0_0
131 case 131 0 800000 0 -16 18 800000 1 13_18_0_0_0
131 case 131 0 800000 1 222 16 800000 1 24_19_0_0_0
131 control 82 0 200000 0 -22 13 200000 1 9_13_0_0_0
131 control 82 0 800000 0 -13 18 800000 1 14_20_0_0_0
72 case 72 1 200000 0 -9 14 200000 1 5_41_0_0_0
72 case 72 1 200000 1 169 14 200000 1 50_45_0_0_0
72 case 72 1 800000 0 -9 17 800000 1 5_41_0_0_0
72 case 72 1 800000 1 200 18 800000 1 50_45_0_0_0
72 control 90 1 200000 0 7 12 200000 1 3_21_0_0_0
72 control 90 1 800000 0 8 16 800000 1 3_17_0_0_0
173 case 173 0 200000 0 -17 17 200000 1 11_16_0_0_0
173 case 173 0 200000 1 65 18 200000 1 32_27_0_0_0
173 case 173 0 800000 0 -34 20 800000 1 19_24_0_0_0
173 case 173 0 800000 1 183 20 800000 1 32_27_0_0_0
173 control 10 1 200000 0 -27 14 200000 1 27_21_0_0_0
173 control 10 1 800000 0 -5 18 800000 1 42_38_0_0_0

```
