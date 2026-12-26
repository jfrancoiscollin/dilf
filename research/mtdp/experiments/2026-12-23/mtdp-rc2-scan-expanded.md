# Expanded independent teacher — 26 Dec 2026

No promotion. Follow-up to the near-parity (−2.61 Elo) SCAN_TREE25 pilot. Same audited 256k RC2 corpus, new game-disjoint roots selected score-blind by phase; 2,000 train and 350 validation. Prior test excluded. Native H4/6/8 all-legal labels: 2,350 roots, 742,580,550 nodes, 1,282 train and 223 validation fully numeric; 452 forced, 393 terminal/mate/cap. TreeQ: 1,242 train/216 validation, 126,425 leaves, 14,968 actions, 47 terminal exclusions. Independent Scan at nominal 50k/200k: 1,458 roots, 3,043,556,235 observed progressive nodes, 1,221 numeric, 1,149 stable near-optimum intersection, 151 serious disagreements; 237 invalid/mate. Combined train 1,541 eligible (563 previous +978 new), 171 new validation only.

Same 600 steps, LR .001, anchor .02 output anchor .08, static/tree loss at lambda .25, seeds 20270231–33, 132,724 train-only active coordinates. Six exports and all native parity checks exact; all label and model hashes checked. Native qualification 1,368 searches on 171 fresh teacher-validation roots:

| Model | raw regret cp | clipped persistent cp | exact best |
|---|---:|---:|---:|
| A CURRICULUM |14.2924|7.6023|70|
| Previous ScanTREE |16.8830|8.6140|66|
| STATIC31 |16.8187|9.9240|58|
| STATIC32 |19.0819|10.0000|58|
| STATIC33 |19.1637|9.3041|63|
| TREE31 |17.9883|9.3509|65|
| TREE32 |16.7836|8.5263|59|
| TREE33 |16.0702|8.3216|66|

All six improved broad WDL NLL, none met frozen criterion (both real-search regret measures <= A and previous model, at least one strict vs both). **No candidate selected, no Elo tournament.** Previous model also does not generalize its decision-metric gain to this new validation cohort, despite near-parity play. Increasing label count alone is insufficient; next investigate using independent teacher data to improve selective search or a smaller calibrated correction, not merely expanding static fit. Preserve champion weights. No claim that Scan scores are ground truth.
