# MTDP V12 — quality reference and phase calibration results (27 December 2026)

## Integrity and coverage
24 preselected score-blind games (6 per producer), 2,689 source plies. 2,659 exact common-rule plies independently replayed and source prefix checked, 30 moves after native third repetition in one RC2 MTDP draw not scored. All 24 game hashes and source manifest, scores/signs, legal move sets, forced flags, clock and terminal checks passed; no stderr. 464 forced moves excluded, 2,195 nonforced decisions fully scored, 24,155 legal alternatives, 71,532 actual Scan searches and 933 terminal shortcut evaluations at 10k/50k/150k nominal nodes/child. Reported snapshot nodes 3,912,358,192 (not exact final node counters). All numeric; no missing reference. Sample SHA 1e304de79036a7e56a09ea720af00ea56a8c93340a3794a9b99a0349f4ee6a9e.

## Predeclared uncalibrated proxy q = sigmoid(pawn score)
Scores below are decision-weighted at 150k, not human ratings or Elo; the same Scan reference generates part of the cohort, so source rankings are biased and the set of six games per producer is small. Opportunity counts are essential.

| Diagnostic | Score /100 | Opportunities | Games with opportunities |
|---|---:|---:|---:|
| All decisions | 96.20 | 2195 | 24 |
| Tactical-context proxy | 96.29 | 626 | 24 |
| Quiet-context proxy, NOT strategic quality | 96.17 | 1569 | 24 |
| Exploitation | 49.24 | 3 | 2 |
| Resistance | 93.51 | 435 | 20 |
| Conversion/preservation of advantage | 98.68 | 880 | 23 |

Game-weighted overall score 96.52 at 50k vs 96.41 at 150k; mean per-game absolute change 0.39 points; paired change CI [-0.30,+0.09]. Mean absolute decision regret difference .00397. Stable gaffes: only 3; all in 2 RC2 MTDP games; 3 exploitation opportunities. With slope .5 and 2, gaffe counts 1 and 11, exploitation opportunities 1 and 9: **threshold strongly depends on calibration**. Quiet deep candidates 0 at primary slope, 2/.5 and 1/2; not validated strategic decisions. The saturated near-100 score alone would hide this lack of opportunity coverage. E.g. MTDP game rc2-4-790 draw is 86.23 overall, 80.99 tactical, 39.42 exploitation; common-rule prefix only. Uncalibrated decision-weighted overall Scan equal 98.81, asym 97.48, CURRICULUM 96.83 and MTDP 91.62; descriptive only. No claims of human strategic quality or true gaffe rate.

## Independent expected-score calibration by phase
Because q scale controls the thresholds, fit symmetric monotone logistic links to actual Scan V10 outcomes, independent opening groups excluding all 12 V12 Scan groups and one cap game. Root score is finite Scan pawn score at nominal 70/80/90k; y=1/0.5/0 for eventual win/draw/loss side to move. Each game equally weighted inside each equally weighted opening group. No holdout from V8 or V11 accessed. Opening group split 223/74/75 (train/development/test), seed20270500, 68,993/22,951/23,441 scored positions. Train global slope and phase-specific (pieces >24, 13–24, ≤12) slope; select on development expected-score log loss, test evaluated once. Test is held-out for this calibration only. Not a WDL probability model and not proof of optimal play.

| Link | Dev NLL | Test NLL | Test Brier |
|---|---:|---:|---:|
| Fixed q(s)=sigmoid(s) | .289852 | .283961 | .021313 |
| Global slope 1.18983 | .292975 | .281086 | .019818 |
| Phase slopes 2.17983 / 1.69735 / .48310 | .255107 | .246171 | .015242 |

Development selects phase. Test improvement −.037789 NLL (−13.31%), paired opening bootstrap 20,000 CI [-.054562,-.024094]; Brier −28.49%. This indicates phase-specific conversion from evaluation to expected game score matters; the same pawn advantage is less predictive of conversion in endgame under this population/adjudication. Not a universal claim about game-theoretic values. 
Apply frozen link to V12 child FEN phases as an exploratory transfer (different depth budgets/source/child distribution; requires independent validation). 7 stable gaffes over 2,195 decisions, all 7 opportunities in 2 MTDP games, exploitation score 43.63; overall game-weighted 96.79→96.89 when budget increases 50k→150k, mean absolute per-game change .28. Resistance score sensitive to phase link (13 vs 20 games with opportunity), so retain support and confidence. Producer decision-weighted overall scores 98.92/96.81/97.58/92.95 for equal/asym/CURRICULUM/MTDP. No robust quiet deep candidate at selected calibrated link. Quality score is not strategy. 
## Next
Do not use these numbers to filter or reweight training. Need independent expert human strategic labels and known clean/gaffe/counter-gaffe test cases, explicit phase-aware plan trajectories, diverse opponents and cross-reference engine agreement. In particular exploit/resistance metrics need more relevant opportunities and outcome-sensitive validation. The V12 reference computation is complete and no heavy PC task is required until the next justified protocol. Local reproducibility: quality_reference_v12.py, quality_analysis_v12.py, quality_calibrate_v12.py, quality_analysis_v12_calibrated.py, output quality-reference-v12/{selected-traces,reference-manifest,quality-analysis,calibration,calibration-split,quality-analysis-calibrated}.json. No production modification.
