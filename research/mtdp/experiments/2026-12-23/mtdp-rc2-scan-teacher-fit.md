# Independent Scan teacher — RC2, 26 December 2026

**Qualification, not Elo or promotion.** The previous 256k fit improved static losses but lost 114 Elo; the Jass-H8 teacher was biased toward the incumbent. This experiment targets persistent disagreements against an independent engine at two budgets.

## Protocol
- 850 score-blind train/validation roots selected from the audited 256k RC2 self-play corpus, one per game, with exact opening and move history. No previously consumed test positions used for selection. Scan 3.1 HUB, 1 thread, book off, bb0, tt24, 50k/200k nominal node limits; retain last progressive score within allowed budget tolerance, not an exact final node count.
- 8,687 legal actions, 1,766,885,210 reported progressive snapshot nodes, 149 roots excluded for invalid/mate scores. 701 fully numeric roots (593 train,108 validation), 663 with nonempty intersection of moves within 10 cp of best at both budgets (563/100). 73 serious stable disagreements with Jass H8 optima. These labels are a teacher estimate, not ground truth.
- Warm-start A=CURRICULUM; 6 fits, SCAN_STATIC25 and SCAN_TREE25, seeds 20270202–4, 600 Adam steps, learning rate .001, anchor .02 and RMS logit penalty .08, 122,840 active train-only coordinates. Broad WDL and clipped persistent teacher regret min(r50k,r200k), clip 50cp; sample 3x stable Jass disagreement >=50cp. Tree model uses fixed two plies and mandatory capture closure, differentiating active leaves. All six exported weights passed exact native parity checks.
- Frozen qualification: real native RC2 search 80k exact node budget, max depth 12, cold TT, exact history. On eligible 100 validation roots, require WDL NLL <= A and both raw Scan200k regret and clipped persistent regret <= A with at least one strict; minimize raw then clipped. Initial gate reader failed due to missing clock/ply fields in Scan manifest. Corrected the reader by joining audited H4/6/8 records, asserting root and legal move set match; no alteration to criterion/datasets. All 700 searches finished, zero stderr, all hashes verified.

| Model | raw regret (cp) | clipped persistent (cp) | Scan200k optimal | WDL NLL |
|---|---:|---:|---:|---:|
| A |15.25|9.90|37/100|.270031|
| STATIC25 seed20270202 |14.73|9.05|42|.263404|
| STATIC25 seed20270203 |15.65|9.18|40|.262910|
| STATIC25 seed20270204 |13.06|8.32|46|.263519|
| TREE25 seed20270202 |12.52|8.14|42|.261003|
| TREE25 seed20270203 |15.74|9.17|43|.260354|
| TREE25 seed20270204 |11.76|7.74|52|.261079|

**Selected:** SCAN_TREE25-20270204 SHA256 edbd97e08fafd1fc0ea0ddcd5d0e85b55f7f41131c131be17d67a06bdf388c3d. Raw regret −22.89%; clipped −21.82%; best move agreement +15 points. This is a validation-selected model, hence optimistic by construction: only independent paired matches establish playing strength. Native candidate gate can improve despite static greedy score worsening, so keep evaluating true search.
Next: 400 games at equal 80k-node budget (200 fresh paired legal openings; exclude all prior corpus states, labeled children, and 800 prior openings); seed 20270211. Champion unchanged. No promotion or generalization claimed.
