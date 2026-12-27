# MTDP — FMJD strategic human anchors V2 (27 Dec 2026)

## Source reliability and independence
Seed 20261227, from 195 previously identified Dubois trait-B candidate conflicts in imported diagram metadata: sample 8 per tome, distinct pages, exclude 5 already manually checked. All 24 visually inspected published board diagrams and adjacent captions correspond to the earlier exact occupancy match; **24/24 actually Black to move**, not White as imported. All pieces are ordinary men in this sample. This is a stratified audit of candidates, not an estimate of all 195 or of reader precision. No production edits. Additional five diagrams independently read from *S1 Judging positions* (physical pages 7,16,31,36,37), source board visual plus dark-square pixel extraction. All 29 unique under color rotation, none overlap the earlier 12 complete game histories or 5 previous anchor roots. 
Source provenance: Dubois T1 SHA256 fa2fd4b8c665c43a3ba3992bd395e3c723276493e9f19eae4cd90caf0c45519a; T2 104fd68f1a3442923a25ac9d08d735dff1b58c086e32ad008c13d7a22b0dd2e2; T3 e62547aa8088f200d4c21538f8ad5b9010197ae1d9342c4a522b43f30f42fc88. Judging source verified in earlier report, physical page anchors. Before engine output, source labels parsed as 11 explicit recommendations, 2 explicit defenses, 12 illustrated plans, 3 constrained defensive choices and 1 played-only descriptive example (not a gold best move). 397 main-line and 73 alternative plies legally replayed via RC2, including capture masks, with source diagram trait verified. Do not equate illustrative move, recommendation, only playable losing move and unique objectively best. Thirteen explicitly discouraged first alternatives from the source. Prepared SHA afed4f2ffa800085d35193939b06852cb2d1b20313e556fc595230178473118a; analysis SHA 0c38a8a66cd4169a2365c26a574d7323295826315c1f7c020e04bf02410dcde2. Three further contextual opportunities derived from verified source trajectories (not independent extra games), 12 main and 26 alternative plies replayed, total 508.

## New anchors (source pages, Black unless otherwise stated)
| Source | Human move | Role / plan |
|---|---|---|
| T1 p48 d2 | 17–22 | pressure weak pawn36 |
| T1 p139 d1 | 12–17 | preserve draw against gambit; alternatives 12–18 / 3–8 |
| T1 p17 d2 | 17–22 | progressive central control |
| T1 p7 d2 | 18–22 | defensive draw, avoid premature 19–23 |
| T1 p70 d3 | 12–17 | coordinate centre and wing |
| T1 p54 d2 | 8–12 | force structural weakening through tactical threats |
| T1 p33 d3 | 23–29 | Ghestem initiative, reserve tempi, anticipate blockade |
| T1 p60 d1 | 3–8 played | descriptive dilemma, golden pawn required on both wings |
| T2 p11 d3 | 17–22 | occupy strategic square27 |
| T2 p71 d2 | 15–20 | constrained defense, 18–23 punished |
| T2 p76 d2 | 23–29 | tactical conversion after quiet setup |
| T2 p114 d2 | 24–29 | Ghestem timing under tactical threats |
| T2 p8 d2 | 12–17 | advance because adversary tactical response is unavailable |
| T2 p117 d3 | 17–21 | constrained defense against royal shot |
| T2 p70 d3 | 15–20 | constrained defense, 18–23 punished |
| T2 p104 d1 | 14–19 | gradual centre conquest |
| T3 p53 d2 | 18–23 | timely centre attack (source numbers discontinuous, sequence verified) |
| T3 p90 d2 | 17–22 | central installation by exchanges |
| T3 p89 d2 | 17–22 | central installation by exchanges |
| T3 p112 d3 | 14–20 | occupation of 24, anti-encirclement |
| T3 p20 d2 | 12–17 | tactical restriction of opponent |
| T3 p14 d1 | 22–28 | maintain advanced outpost |
| T3 p87 d2 | 11–17 | exploit opponent wing weakness before classical structure |
| T3 p52 d1 | 18–23 | avoid premature Roozenburg setup vulnerable to Drost attack |
| Judging p7 Kuperman, W | 50–45 | Olympic formation in closed classical |
| Judging p16 Sloot, W | 33–28 | arrow lock and outpost |
| Judging p31 Thijssen, W | 30–24 | seize third strategic square, 33–29 misses chance |
| Judging p36 Ludwig, B | 18–23 | exploit weak opposing centre |
| Judging p37 Jansen, W | 27–22 | exploit split formation |

## Engine comparisons
Unchanged Jass RC2 CURRICULUM and Scan3.1 independent reference, root 50k/200k nodes, all legal children Jass conservative H4/H10/H12 and Scan 50k/200k after native forced closure. 828 Jass child calls, 255,220,360 nodes, 55.278 CPU seconds; 552 Scan child calls, 58,460,026 last-info node snapshots. 29 roots all exact legal alternatives; one Jass incomplete/non-numeric root excluded from H10/H12 comparison, all Scan valid. Roots where moves merely illustrate a plan not assumed unique. Original failed logging field 'theme' before any saved Jass result fixed mechanically, no result-based rerun.

| Source cohort | N | Jass exact 50k / 200k | Scan exact 50k / 200k | Jass human move within 10 cp both deep | Scan within .1 pawn both budgets |
|---|---:|---|---|---|---|
| All labeled (excl. played-only) | 28 | 16 /15 | 19/19 | 23/27 | 23/28 |
| Explicit recommendation/defense | 13 | 8/8 | 9/10 | 12/13 | 13/13 |
| Illustrated plan | 12 | 7/6 | 9/8 | 10/11 | 9/12 |
| Constrained defense | 3 | 1/1 | 1/1 | 1/3 | 1/3 |

Thirteen source-discouraged pairwise alternatives: Jass human recommendation ≥30cp superior at both H10/H12 in 6/13; Scan ≥.3 pawn at both in 8/13; root selected a documented bad move in 3/28 Jass and 4/28 Scan at 50k, 2/28 and 3/28 at 200k. Nine stable deeper separations among 27 complete labeled roots with shallow ≤10cp difference for the SAME alternative; one strong rank reversal (shallow favors alternative ≥30cp, deep favors human ≥30cp). Descriptive small non-random, mostly Black-to-move sample; not an Elo benchmark or proof of human uniqueness. 

**Thijssen–Chmiel, Judging physical p31:** W:W27,28,30,32,33,37,47:B9,11,13,16,18,21,26. Human 30–24 occupies 24,27,28; the actual move 33–29 was explicitly criticized. Both root engines select 33–29 at both 50k and 200k. Jass H4/H10/H12 child 30–24: +40/+75/+71 cp vs 33–29 +88/+149/+183. Scan child 30–24 +2.03/+2.96 pawns vs 33–29 +2.02/+1.13. Thus all-child 200k Scan sees +1.83 pawn contrast despite choosing 33–29 at 200k root; separate branch budgets are not root-budget equivalent. This is a concrete strategic choice / horizon allocation diagnostic, not proof either reference is infallible. 
**T2 p114 Van der Wal–Van Leeuwen:** source 24–29 prevents tactics; Scan selects discouraged 8–12 even at 200k, all-child +.4 advantage for 8–12 against source; Jass H10/12 prefers alternatives too. Need compare exact published winning shot vs engine best defenses, not override source automatically. 
**T1 p139 defense:** 12–17 preserves draw; Scan selects at both budgets, Jass 200k selects discouraged 3–8, Jass H10/12 treats these equal; Scan child human vs 3–8 +2.26/+2.42 pawns.
**Three same-source diagnostic decisions (not part of root counts):** 18,984,127 Jass nodes, 84 child calls. Sloot after 33–28 13–18: human 28–22 vs actual equalizing 31–27; Jass depth contrast 2/27/71cp, Scan .42/.81 pawn; Scan roots recognize human while Jass roots choose 42–38, not the criticized move. Dubois T1 p54 after 8–12 43–38 12–17: White 48–42 creates structural weakness but is the best available defense under both all-child references (Scan −3.44/−3.67, 48–43 −99.81 both; Jass H4/H10/H12 −51/−213/−225 vs −176/−214/−273). The bad-looking structural move is not a decision error. T3 p20 after 12–17: human 36–31 vs 38–33 and 28–23; both strongly dislike 38–33, but prefer 28–23 at deeper budget, so human 'only playable' needs further verification. 

## A strategic metric that is a trajectory, not a feature sum
All 29 source mainlines and alternate branches tracked using the actual DILF geometry, structure and formation modules, with native hypothetical legal-move sets for each side (turn sensitivity retained). Eight pre-specified source goal occupancy checks verified: Black pawn27 after 7 plies T2 p11; Black pawn24 after 3 plies T3 p112; White 40/45 Olympic pair after 1 ply in Kuperman; White outpost22 after 5 plies Sloot; White 24/27/28 after 1 ply Thijssen. **DILF's generic outpost detector misses Sloot's source-called strong outpost at 22**, because its proxy requires immediate support and excludes recapture dynamics. It also does not label the strategic square footholds at 27 and 24. The formation dictionary lacks the actual 40/45 Olympic pair (it instead recognizes overlapping unrelated signatures); the generic backward-pawn detector checks starting-row men, missing source's 9 and 15 after golden pawn 3–8 in T1 p60. These are concrete detector limitations, not bugs to fix by blindly expanding static signatures. Centre occupancy alone is insufficient: T2 p11 takes 27 at ply7 but final centre count Black 4→0 after conversion; the plan worked through the temporary center occupation. Likewise T1 p33 tempo changes raw Black−White −5 to +2, compared with author's 4-tempo initial lag, so tempo counting definition and actual context must be retained.

Define strategic opportunities by source-confirmed *context*, specific plan/avoidance predicate G, allowed trajectories and time window H, e.g. attain defended square24/27, secure Olympic support, create exploitable immobilization, maintain resistance without giving up necessary tactical viability. Measure status observed / contradicted / unknown per decision and phase, relative to available alternatives; validate predicates on separate annotated lines. Do not reward occupancy/material/tempo independent of context; constrained loss of structure may be best, and temporary successful formation can disappear in conversion. Strategic axis S is **not** numerically validated yet; keep tactic, strategy, exploitation, resistance, conversion and pedagogical value I separate with opportunity/support. Store exact source and corrected FEN and allow alternate good plans. Next diagnostic: compare common leaf/horizon and source alternatives for Thijssen and Van der Wal, source-corrected negative lines, then independent source themes and explicit defensive opportunities. No production corrections, self-play filtering or champion promotion. V13 from-scratch generation runs separately on PC.

Local artifacts: anchors_v2/{audit-selected,prepared,analysis,trajectories-features}.json, bench-0…3.json, scan_children-0…1.json, derived/{selected,bench,scan_children}.json and scripts; original source PDFs preserved. 
