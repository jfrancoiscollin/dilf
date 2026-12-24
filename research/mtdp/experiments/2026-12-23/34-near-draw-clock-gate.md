# Targeted near-draw clock gate, exploratory
Do not globally reject mismatched TT history (5/96 changes, independent Scan mixed). Clock-only gate: refuse score cutoff if accepted source halfmove clock differs and either source/current clock >=40 (last ten real king moves before D25). Preserve move ordering and all other logic. This is a conservative heuristic for near-rule threshold, not a fully certified TT. Does not use nominal depth as universal bound. Select before scores 32 distinct opening ids per cohort from real games, pre-move positions >=30 halfmoves since last capture/man move; current FEN not seen earlier in this game, kings present, <=12 pieces. Replay verified full history and same clock. Fixed h10 cap 32k. Compare unguarded shadow vs targeted clock guard vs full path guard separately; no time claims due shadow overhead. Document any score/move differences and independently compare with Scan if warranted. No production modification.

## Results
Pool before scores: 2658 and 1825 eligible pre-move positions, 32 distinct opening ids per cohort, clocks 30–49 and 30–47 respectively. Replay actual legal moves from generated opening; exact FEN/hash and clock checked; root not repeated. 64 cases complete at h10 cap32k (completed depth may vary). Unguarded 1,418,114 nodes, 593,763 evals. Full history gate 1,914,480 nodes (+35.00%), 958319 evals, 36 move differences, 5 same completed depth, 52 depth differences. Clock-only gate 1,564,301 nodes (+10.31%), 680607 evals, 29 scores different, 24 moves different, 11 completed depth differences, 18 changed moves at same completed depth. This establishes search sensitivity, not strength. Full gate remains unattractive. Targeted gate differs only when accepted score's source clock differs and either >=40. No full history or proof-level guarantee. 

Independent Scan 3.1 at 50k/200k/800k for the 18 same-completed-depth move disagreements, full game history from opening state. Compare root and both child scores (negated to root perspective). At 800k, 17 nonmate-band child pairs: 3 favor guarded by strictly >0.05 pawn, 0 favor baseline by >0.05, 14 near equal, mean +0.017 pawn; 1 mate-type case excluded from numeric comparisons. Root agreement 3 guard vs 1 baseline, rest neither; child completed depths equal for 10 nonmate cases, so not exact regret. 50k: 2/0/16; 200k: 3/0/14 plus mate-type. This is weak directional evidence on a purposely enriched sample, not general Elo and not sufficient to justify node cost. **Archive, do not integrate.** Keep cases for selective improvement and compare against common fixed depths / time control. No production modification.

## Receipts
```text
mtdp_models/actual_tt_context_rc1/clock_guard/elo_400_base.log:READY 627066 258890
mtdp_models/actual_tt_context_rc1/clock_guard/elo_400_base.log:CONTEXT probes=160013 cut=96735 exact=4271 lower=81760 upper=10704 missing=0 same=26008 clockdiff=0 pathdiff=39182 both=31545 plydiff=29790 nulldiff=464 end=96735 enddiff=70727 zero=4541 stores=127327 accepted=122815 unmatched=0 pending_lost=4512
mtdp_models/actual_tt_context_rc1/clock_guard/elo_confirm_400_base.log:READY 791048 334873
mtdp_models/actual_tt_context_rc1/clock_guard/elo_confirm_400_base.log:CONTEXT probes=208422 cut=127423 exact=5643 lower=109478 upper=12302 missing=0 same=31900 clockdiff=0 pathdiff=53443 both=42080 plydiff=39898 nulldiff=505 end=127423 enddiff=95523 zero=5586 stores=163355 accepted=155720 unmatched=0 pending_lost=7634
mtdp_models/actual_tt_context_rc1/clock_guard/elo_400_full.log:READY 898444 446690
mtdp_models/actual_tt_context_rc1/clock_guard/elo_400_full.log:CONTEXT probes=254681 cut=191247 exact=9797 lower=134606 upper=46844 missing=0 same=30772 clockdiff=0 pathdiff=80616 both=79859 plydiff=82796 nulldiff=428 end=191247 enddiff=160475 zero=13523 stores=214226 accepted=159196 unmatched=0 pending_lost=55019 guard_block=178910
mtdp_models/actual_tt_context_rc1/clock_guard/elo_confirm_400_full.log:READY 1016036 511629
mtdp_models/actual_tt_context_rc1/clock_guard/elo_confirm_400_full.log:CONTEXT probes=289465 cut=218662 exact=11120 lower=157091 upper=50451 missing=0 same=35625 clockdiff=0 pathdiff=93248 both=89789 plydiff=91036 nulldiff=980 end=218662 enddiff=183037 zero=15116 stores=246873 accepted=186712 unmatched=0 pending_lost=60150 guard_block=202876
mtdp_models/actual_tt_context_rc1/clock_guard/elo_400_clock.log:READY 717057 306929
mtdp_models/actual_tt_context_rc1/clock_guard/elo_400_clock.log:CONTEXT probes=198476 cut=127777 exact=6975 lower=102089 upper=18713 missing=0 same=30170 clockdiff=0 pathdiff=45144 both=52463 plydiff=53637 nulldiff=376 end=127777 enddiff=97607 zero=7850 stores=151433 accepted=133532 unmatched=0 pending_lost=17899 guard_block=34138
mtdp_models/actual_tt_context_rc1/clock_guard/elo_confirm_400_clock.log:READY 847244 373678
mtdp_models/actual_tt_context_rc1/clock_guard/elo_confirm_400_clock.log:CONTEXT probes=233413 cut=154101 exact=8112 lower=123710 upper=22279 missing=0 same=33958 clockdiff=0 pathdiff=57588 both=62555 plydiff=62291 nulldiff=658 end=154101 enddiff=120143 zero=7477 stores=181421 accepted=156862 unmatched=0 pending_lost=24555 guard_block=52544

```
## Scan receipts (scores child perspective)
```text
elo_400 60 False 38 50000 2-16 2-19 (9, '-0.89', 30312, 'done move=2-19 ponder=50-22') (9, '0.90', 34197, 'done move=50-28 ponder=16-7') (9, '0.89', 37097, 'done move=50-22 ponder=19-41')
elo_400 60 False 38 200000 2-16 2-19 (12, '-0.90', 143627, 'done move=2-19 ponder=50-22') (11, '0.91', 132301, 'done move=50-28 ponder=16-7') (12, '0.90', 193139, 'done move=50-22 ponder=19-41')
elo_400 60 False 38 800000 2-16 2-19 (15, '-0.90', 695825, 'done move=2-19 ponder=50-22') (13, '0.91', 447440, 'done move=50-28 ponder=16-7') (14, '0.90', 724222, 'done move=50-22 ponder=19-41')
elo_400 84 True 34 50000 24-13 24-47 (11, '-0.68', 47136, 'done move=24-15 ponder=6-1') (11, '0.73', 49294, 'done move=25-20 ponder=13-9') (10, '0.67', 30713, 'done move=6-1 ponder=47-24')
elo_400 84 True 34 200000 24-13 24-47 (13, '-0.68', 134856, 'done move=24-15 ponder=6-1') (13, '0.73', 146608, 'done move=25-20 ponder=13-9') (13, '0.67', 172934, 'done move=6-1 ponder=47-24')
elo_400 84 True 34 800000 24-13 24-47 (17, '-0.68', 724072, 'done move=24-15 ponder=6-1') (16, '0.73', 645779, 'done move=25-20 ponder=13-9') (16, '0.67', 682836, 'done move=6-1 ponder=47-24')
elo_400 29 False 41 50000 23-1 23-28 (10, '0.00', 38196, 'done move=23-18 ponder=35-30') (11, '0.00', 41746, 'done move=35-13 ponder=1-29') (10, '0.00', 29765, 'done move=35-13 ponder=28-33')
elo_400 29 False 41 200000 23-1 23-28 (14, '0.00', 173725, 'done move=23-18 ponder=35-30') (14, '0.00', 153084, 'done move=35-13 ponder=1-29') (14, '0.00', 139606, 'done move=35-13 ponder=28-23')
elo_400 29 False 41 800000 23-1 23-28 (17, '-0.01', 690318, 'done move=23-18 ponder=35-30') (16, '0.01', 573217, 'done move=35-30 ponder=1-6') (19, '0.00', 794733, 'done move=35-13 ponder=28-5')
elo_400 78 False 37 50000 4-10 4-15 (10, '0.33', 32344, 'done move=6-1 ponder=2-19') (10, '-0.33', 32853, 'done move=2-8 ponder=6-1') (10, '-0.33', 33380, 'done move=2-19 ponder=15-33')
elo_400 78 False 37 200000 4-10 4-15 (13, '0.33', 163279, 'done move=6-1 ponder=2-19') (13, '-0.33', 142101, 'done move=2-8 ponder=6-1') (13, '-0.33', 148270, 'done move=2-19 ponder=15-33')
elo_400 78 False 37 800000 4-10 4-15 (16, '0.33', 596459, 'done move=6-1 ponder=2-19') (16, '-0.33', 567838, 'done move=2-8 ponder=6-1') (16, '-0.33', 544667, 'done move=2-19 ponder=15-33')
elo_400 82 True 45 50000 7-2 7-11 (9, '0.90', 36259, 'done move=7-11 ponder=17-21') (9, '-0.90', 33859, 'done move=17-28 ponder=6-1') (9, '-0.91', 31622, 'done move=17-8 ponder=11-28')
elo_400 82 True 45 200000 7-2 7-11 (12, '0.91', 199642, 'done move=7-11 ponder=17-21') (12, '-0.90', 177657, 'done move=17-28 ponder=6-1') (11, '-0.91', 117680, 'done move=17-8 ponder=11-28')
elo_400 82 True 45 800000 7-2 7-11 (14, '0.91', 635338, 'done move=7-11 ponder=17-21') (14, '-0.90', 535171, 'done move=17-28 ponder=6-1') (14, '-0.91', 708174, 'done move=17-8 ponder=11-28')
elo_400 111 False 40 50000 17-8 17-12 (9, '-8.07', 39476, 'done move=17-33 ponder=10-4') (11, '8.52', 37255, 'done move=10-5 ponder=8-24') (10, '8.28', 44842, 'done move=10-5 ponder=12-29')
elo_400 111 False 40 200000 17-8 17-12 (12, '-8.69', 192382, 'done move=17-33 ponder=10-5') (12, '99.87', 134536, 'done move=10-5 ponder=8-30') (13, '8.99', 181245, 'done move=10-5 ponder=12-34')
elo_400 111 False 40 800000 17-8 17-12 (19, '-9.36', 702940, 'done move=17-33 ponder=10-5') (14, '99.87', 677435, 'done move=10-5 ponder=8-30') (18, '98.32', 684586, 'done move=10-5 ponder=12-40')
elo_400 98 True 40 50000 2-16 2-7 (11, '-0.45', 36394, 'done move=2-19 ponder=6-1') (10, '0.45', 30006, 'done move=6-1 ponder=16-32') (10, '0.46', 27727, 'done move=6-1 ponder=7-11')
elo_400 98 True 40 200000 2-16 2-7 (14, '-0.45', 151600, 'done move=2-19 ponder=6-1') (13, '0.45', 143895, 'done move=6-1 ponder=16-32') (13, '0.46', 167686, 'done move=6-1 ponder=7-11')
elo_400 98 True 40 800000 2-16 2-7 (18, '-0.45', 701971, 'done move=2-19 ponder=6-1') (17, '0.45', 693517, 'done move=6-1 ponder=16-32') (16, '0.46', 733504, 'done move=6-1 ponder=7-11')
elo_confirm_400 37 True 34 50000 30-48 30-24 (12, '0.27', 35148, 'done move=30-13 ponder=46-23') (12, '-0.27', 38664, 'done move=46-23 ponder=48-39') (12, '-0.27', 38227, 'done move=46-23 ponder=24-33')
elo_confirm_400 37 True 34 200000 30-48 30-24 (17, '0.27', 163580, 'done move=30-13 ponder=46-23') (17, '-0.27', 183874, 'done move=46-23 ponder=48-39') (17, '-0.27', 185031, 'done move=46-23 ponder=24-33')
elo_confirm_400 37 True 34 800000 30-48 30-24 (23, '0.27', 701481, 'done move=30-13 ponder=46-23') (23, '-0.27', 788043, 'done move=46-23 ponder=48-39') (22, '-0.27', 682946, 'done move=46-23 ponder=24-33')
elo_confirm_400 47 False 35 50000 30-25 30-43 (9, '4.83', 40160, 'done move=30-34 ponder=28-5') (9, '-4.82', 37688, 'done move=28-19 ponder=3-17') (9, '-4.82', 32136, 'done move=28-19 ponder=43-38')
elo_confirm_400 47 False 35 200000 30-25 30-43 (12, '4.85', 163286, 'done move=30-34 ponder=28-5') (12, '-4.85', 136943, 'done move=28-19 ponder=3-17') (12, '-4.85', 162950, 'done move=28-19 ponder=43-38')
elo_confirm_400 47 False 35 800000 30-25 30-43 (14, '4.87', 768544, 'done move=30-34 ponder=28-32') (14, '-4.82', 501685, 'done move=28-19 ponder=25-34') (15, '-4.90', 783725, 'done move=28-19 ponder=43-38')
elo_confirm_400 43 True 34 50000 9-22 9-18 (10, '-0.61', 38950, 'done move=9-18 ponder=37-42') (9, '0.61', 36943, 'done move=37-42 ponder=22-39') (9, '0.61', 34552, 'done move=41-36 ponder=18-34')
elo_confirm_400 43 True 34 200000 9-22 9-18 (12, '-0.61', 131204, 'done move=9-18 ponder=37-42') (12, '0.61', 164138, 'done move=37-42 ponder=22-39') (12, '0.61', 169574, 'done move=37-42 ponder=18-22')
elo_confirm_400 43 True 34 800000 9-22 9-18 (15, '-0.61', 650091, 'done move=9-18 ponder=37-42') (15, '0.61', 734859, 'done move=37-42 ponder=22-39') (15, '0.61', 689974, 'done move=37-42 ponder=18-22')
elo_confirm_400 96 True 38 50000 5-19 5-28 (11, '0.46', 41228, 'done move=36-41 ponder=21-17') (11, '-0.46', 39143, 'done move=21-16 ponder=36-41') (11, '-0.46', 34269, 'done move=21-38 ponder=36-41')
elo_confirm_400 96 True 38 200000 5-19 5-28 (14, '0.46', 177144, 'done move=36-41 ponder=21-17') (14, '-0.46', 157552, 'done move=21-16 ponder=36-41') (14, '-0.46', 158561, 'done move=21-38 ponder=36-41')
elo_confirm_400 96 True 38 800000 5-19 5-28 (17, '0.46', 633264, 'done move=36-41 ponder=21-17') (17, '-0.46', 595184, 'done move=21-16 ponder=36-41') (17, '-0.46', 596621, 'done move=21-38 ponder=36-41')
elo_confirm_400 35 False 40 50000 11-39 11-44 (12, '0.26', 41451, 'done move=11-6 ponder=32-23') (12, '-0.26', 43654, 'done move=32-10 ponder=39-33') (12, '-0.26', 42803, 'done move=32-19 ponder=44-33')
elo_confirm_400 35 False 40 200000 11-39 11-44 (16, '0.26', 157965, 'done move=11-6 ponder=32-23') (16, '-0.26', 158828, 'done move=32-10 ponder=39-33') (17, '-0.26', 195946, 'done move=32-19 ponder=44-33')
elo_confirm_400 35 False 40 800000 11-39 11-44 (21, '0.26', 655697, 'done move=11-6 ponder=32-23') (23, '-0.26', 757198, 'done move=32-10 ponder=39-33') (23, '-0.26', 765024, 'done move=32-19 ponder=44-33')
elo_confirm_400 26 True 33 50000 2-7 2-19 (10, '0.20', 30469, 'done move=20-25 ponder=49-43') (12, '-0.18', 49775, 'done move=49-16 ponder=7-23') (11, '-0.20', 40249, 'done move=49-38 ponder=20-25')
elo_confirm_400 26 True 33 200000 2-7 2-19 (14, '0.24', 191842, 'done move=20-24 ponder=49-38') (16, '-0.18', 196098, 'done move=49-16 ponder=7-23') (14, '-0.25', 172768, 'done move=49-38 ponder=20-25')
elo_confirm_400 26 True 33 800000 2-7 2-19 (18, '0.25', 728276, 'done move=20-24 ponder=49-38') (18, '-0.25', 796883, 'done move=49-16 ponder=7-34') (20, '-0.25', 756821, 'done move=49-38 ponder=20-25')
elo_confirm_400 21 False 40 50000 24-29 24-20 (9, '-0.64', 34882, 'done move=24-8 ponder=41-37') (10, '0.66', 46373, 'done move=36-31 ponder=29-34') (9, '0.66', 32435, 'done move=36-31 ponder=20-33')
elo_confirm_400 21 False 40 200000 24-29 24-20 (12, '-0.61', 199928, 'done move=24-42 ponder=41-19') (11, '0.66', 99096, 'done move=36-31 ponder=29-34') (12, '0.66', 191146, 'done move=36-31 ponder=20-33')
elo_confirm_400 21 False 40 800000 24-29 24-20 (15, '-0.61', 737817, 'done move=24-42 ponder=41-19') (15, '0.66', 762847, 'done move=36-31 ponder=29-38') (14, '0.66', 597190, 'done move=36-31 ponder=20-33')
elo_confirm_400 99 False 34 50000 41-19 41-32 (10, '-0.62', 43241, 'done move=41-36 ponder=18-23') (9, '0.61', 36180, 'done move=11-16 ponder=19-8') (9, '0.65', 37567, 'done move=11-16 ponder=32-10')
elo_confirm_400 99 False 34 200000 41-19 41-32 (12, '-0.62', 123212, 'done move=41-36 ponder=18-23') (11, '0.67', 147663, 'done move=11-17 ponder=19-41') (12, '0.67', 181757, 'done move=11-16 ponder=32-10')
elo_confirm_400 99 False 34 800000 41-19 41-32 (15, '-0.62', 715704, 'done move=41-36 ponder=18-23') (14, '0.73', 589045, 'done move=11-17 ponder=19-32') (14, '0.67', 529694, 'done move=11-16 ponder=32-10')
elo_confirm_400 15 True 35 50000 6-28 6-44 (10, '-0.47', 40993, 'done move=6-28 ponder=26-31') (9, '0.47', 27565, 'done move=26-31 ponder=28-33') (9, '0.47', 30424, 'done move=26-12 ponder=44-50')
elo_confirm_400 15 True 35 200000 6-28 6-44 (12, '-0.47', 128898, 'done move=6-28 ponder=26-31') (12, '0.47', 168045, 'done move=26-31 ponder=28-33') (12, '0.47', 179219, 'done move=26-12 ponder=44-50')
elo_confirm_400 15 True 35 800000 6-28 6-44 (15, '-0.47', 612143, 'done move=6-28 ponder=26-31') (14, '0.47', 494170, 'done move=26-31 ponder=28-33') (14, '0.47', 534318, 'done move=26-12 ponder=44-50')
elo_confirm_400 66 True 40 50000 38-16 38-29 (10, '-0.91', 39067, 'done move=38-47 ponder=22-36') (9, '0.93', 42348, 'done move=14-23 ponder=16-21') (9, '0.91', 49135, 'done move=41-47 ponder=29-12')
elo_confirm_400 66 True 40 200000 38-16 38-29 (12, '-0.91', 152962, 'done move=38-47 ponder=22-36') (11, '0.93', 182640, 'done move=14-23 ponder=16-21') (10, '0.91', 113413, 'done move=41-47 ponder=29-12')
elo_confirm_400 66 True 40 800000 38-16 38-29 (14, '-0.91', 537811, 'done move=38-47 ponder=22-36') (13, '0.93', 619675, 'done move=14-23 ponder=16-21') (13, '0.91', 756782, 'done move=41-47 ponder=29-12')
elo_confirm_400 193 True 37 50000 2-16 2-24 (9, '0.65', 29159, 'done move=35-30 ponder=14-3') (8, '-0.62', 36199, 'done move=14-3 ponder=12-23') (9, '-0.66', 46533, 'done move=14-10 ponder=35-30')
elo_confirm_400 193 True 37 200000 2-16 2-24 (12, '0.67', 165973, 'done move=35-30 ponder=14-3') (11, '-0.62', 110065, 'done move=14-3 ponder=12-23') (12, '-0.69', 197173, 'done move=14-10 ponder=35-30')
elo_confirm_400 193 True 37 800000 2-16 2-24 (13, '0.67', 302239, 'done move=35-30 ponder=14-3') (14, '-0.66', 666520, 'done move=14-25 ponder=16-32') (14, '-0.71', 529871, 'done move=14-10 ponder=35-30')

```
## Sampling and Scan scripts
```python
import json,pathlib,random
root=pathlib.Path('../..');rng=random.Random(24122032)
for name in ['elo_400','elo_confirm_400']:
 p=root/name;pool=json.loads((p/'openings.json').read_text());candidates=[]
 for f in p.glob('games_*.jsonl'):
  for line in f.open():
   g=json.loads(line);op=pool[g['id']];b={};parts=op['state'].split()[-1].split(':');trait=parts[0];seen=set();clock=0;has_reset=False
   for side in parts[1:]:
    for v in side[1:].split(','):
     if v:b[int(v[1:] if v.startswith('K') else v)]=(side[0],v.startswith('K'))
   for i,m in enumerate(g['moves']):
    fen=trait+':'+':'.join(c+','.join(('K' if k else '')+str(s) for s,(x,k) in sorted(b.items()) if x==c) for c in ('W','B'))
    if has_reset and 30<=clock<50 and len(b)<=12 and any(k for c,k in b.values()) and fen not in seen:candidates.append((g,op,i,fen,clock))
    seen.add(fen)
    f0,t,nc,prom,mask=map(int,m[1].split());c,k=b.pop(f0);caps=[sq for sq in range(1,51) if mask>>(sq-1)&1];assert len(caps)==nc and all(b[sq][0]!=c for sq in caps)
    for sq in caps:del b[sq]
    if nc or not k:clock=0;has_reset=True
    else:clock+=1
    b[t]=(c,k or bool(prom));trait='B' if trait=='W' else 'W'
 rng.shuffle(candidates);out=[];seen=set()
 for row in candidates:
  g,op,i,fen,clock=row
  if g['id'] in seen:continue
  seen.add(g['id']);out.append(row)
  if len(out)==32:break
 with open(f'roots_{name}.txt','w') as f:
  f.write(str(len(out))+'\n')
  for g,op,i,fen,clock in out:
   f.write(f"{op['seed']} {op['plies']} {i} {g['id']} {int(g['opt_white'])} {fen} {clock}\n")
   for m in g['moves'][:i]:f.write(m[1]+'\n')
 print(name,len(candidates),len(out),min((r[4] for r in out),default=0),max((r[4] for r in out),default=0))
import sys,json,re
from pathlib import Path
sys.path.insert(0,str(Path('../../loss_diagnostics').resolve()))
from scan_reference import Scan,hubpos,hubmove
def hm(s):return hubmove(s.replace(',',' '))
def parse(lines):
 a=[x for x in lines if x.startswith('info ') and 'score=' in x]
 return a[-1] if a else None
s=Scan();out=[]
try:
 for lot in ('elo_400','elo_confirm_400'):
  base={(int(r.split()[1]),bool(int(r.split()[2]))):r.split() for r in Path(f'{lot}_base.log').read_text().splitlines() if r.startswith('ROOT')}
  guard={(int(r.split()[1]),bool(int(r.split()[2]))):r.split() for r in Path(f'{lot}_clock.log').read_text().splitlines() if r.startswith('ROOT')}
  pool=json.loads(Path(f'../../{lot}/openings.json').read_text())
  games={(g['id'],g['opt_white']):g for f in Path(f'../../{lot}').glob('games_*.jsonl') for line in f.read_text().splitlines() for g in [json.loads(line)]}
  lines=Path(f'roots_{lot}.txt').read_text().splitlines();i=1
  while i<len(lines):
   seed,op,nm,oid,ow,fen,clock=lines[i].split();i+=1+int(nm);key=int(oid),bool(int(ow));a,b=base[key],guard[key]
   if a[20]==b[20] or a[7]!=b[7]:continue
   g=games[key];initial=hubpos(pool[g['id']]['state'].split()[-1]);history=[hubmove(m[1]) for m in g['moves'][:int(nm)]];ba=hm(a[20]);ga=hm(b[20])
   for budget in (50000,200000,800000):
    results={}
    for typ,child in [('root',None),('base',ba),('guard',ga)]:
     results[typ]=s.search(initial,history+([child] if child else []),budget,64)
    r=dict(lot=lot,id=key[0],opt_white=key[1],fen=fen,clock=int(clock),base_move=ba,guard_move=ga,budget=budget,**results)
    out.append(r);Path('scan_clock.json').write_text(json.dumps(out,indent=2))
    print(lot,key,budget,ba,ga,*(parse(results[x]) for x in ('root','base','guard')),flush=True)
finally:s.close()

```
