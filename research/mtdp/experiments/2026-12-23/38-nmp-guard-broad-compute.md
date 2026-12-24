# 38 — Broad compute audit of frozen tactical NMP guard

Frozen candidate from chapter 37: skip NMP only while legal moves mandate capture. Compare RC1+direct in both arms (same CURRICULUM, same eval); no other modifications. Generate 48+48 fresh legal random roots (seeds 490117,373447,831931,750037 and 621311,992431,124507,361993; 24 with kings per cohort). Exact node cap 32000, max depth10, fresh TT4MiB. On each core 2/3 identical per-arm receipts over 3 rounds ×12 groups, alternate order. Compare CPU per searched node to avoid differing count at depth cap; do not require baseline parity since search intentionally changes. No time-based strength claim. 

Pooled 2,065,520→2,069,638 nodes (+0.20%), eval 944894→947463; average completed depths 9.4583→9.53125, score changes 44/96, move changes 15/96, completed depth changes 13/96. CPU/node ratio 1.05385 (+5.39%); individual lots +6.99% and +4.05%, medians +2.80% and +3.03%. One core/lot slightly faster, all others slower. More than half group ratios unfavorable. Search cost tradeoff against improved tactical decisions; not a reason to reject without equal-time Elo test. No production modification; propose separate 400 paired games portable build at nominal 100ms, same weights and exact seed/opening protocol, isolate guard compared to matching RC1 engine. User approval requested; no heavy tournament launched here. 

## Receipts
```text
READY 0 2 READY 984266 447560 READY 983696 448694
READY 0 3 READY 984266 447560 READY 983696 448694
core 0 n 72 CPU per node ratio 1.0699418016280828 median 1.0279742454529708 wins 28
core 2 n 36 CPU per node ratio 1.0296815674317468 median 1.0130566075018999 wins 17
core 3 n 36 CPU per node ratio 1.10905805223955 median 1.0707735938083265 wins 11
READY 1 2 READY 1081254 497334 READY 1085942 498769
READY 1 3 READY 1081254 497334 READY 1085942 498769
core 0 n 72 CPU per node ratio 1.0405232117014958 median 1.0303132828758488 wins 25
core 2 n 36 CPU per node ratio 1.0889023996745284 median 1.017348697534683 wins 11
core 3 n 36 CPU per node ratio 0.98949955782205 median 1.0387401895767723 wins 14

lot 0 movesdiff 8 score diff 19 depth diff 7
nodes,evals,mean completed,mean effective 984266 447560 9.458333333333334 9.8125
nodes,evals,mean completed,mean effective 983696 448694 9.5625 9.875
lot 1 movesdiff 7 score diff 25 depth diff 6
nodes,evals,mean completed,mean effective 1081254 497334 9.458333333333334 9.8125
nodes,evals,mean completed,mean effective 1085942 498769 9.5 9.8125
CPU per node pooled 1.0538543622597611

```
