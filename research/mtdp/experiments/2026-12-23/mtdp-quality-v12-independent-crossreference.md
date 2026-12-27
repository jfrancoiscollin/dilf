# MTDP V12 — cross-reference quality labels (27 Dec 2026)

## Protocol and integrity
48 score-blind V12 decisions, four distinct games per producer × phase stratum, seed 20270502, plus the seven previously identified stable Scan proxy gaffes, zero overlap. All 55 roots with exact source prefix replayed by the native search diagnostic, all legal children evaluated using CURRICULUM, conservative H8/H10, exact per-child cap 1.6M nodes. All six result hashes, selection hash, driver and champion weights SHA, exact root and move sets, zero worker stderr verified. 143,723,770 nodes. Selection SHA 84764eab5c2aa8d1a1b983be826f85f4b8bab2ea451217d8f4123e21896369a4. 18/48 score-blind roots ineligible for numeric comparison (17 mate, one terminal, one incomplete; reasons may overlap); all seven enriched roots eligible. No imputed numeric score for mate/terminal/incomplete; coverage explicitly reported. No training or production changes.

## Score-blind comparison
Valid 30/48 roots across 22 games. Scan calibrated 150k best action and CURRICULUM H10 best action intersect in 13/30 (43.3%, cluster bootstrap by game, 20k replicates seed 20270503 CI [27.3%,59.3%]); mean Spearman rank agreement .646 [0.459,0.799]. Jass H8/H10 best-action intersection 18/30. Played action is optimal under Scan in 11/30 and under Jass in 12/30. Mean regret 0.00747 expected-score proxy under Scan vs 6.27 cp under Jass, not comparable units. No root has same alternative stable by Scan ≥0.15 expected-score and Jass ≥30cp (a descriptive severity threshold, not an equivalence mapping). Six games per producer and incomplete roots make source-level comparisons weak.

| Producer | Eligible of 12 | Scan/Jass best agreement | Mean rank rho | Mean H10 Jass regret cp |
|---|---:|---:|---:|---:|
| CURRICULUM | 6 | 2 | .800 | 2.33 |
| MTDP | 8 | 4 | .592 | 12.38 |
| Scan equal | 7 | 3 | .751 | 2.57 |
| Scan asym | 9 | 4 | .509 | 6.33 |

## Enriched diagnostic: seven stable Scan proxy gaffes in two MTDP games
Mean Scan 150k proxy regret .24184; seven valid Jass roots, mean H10 regret 9.57cp; two played moves are H10 optimal. No same alternative clears the stable 30cp H8/H10 criterion. That is **reference disagreement**, neither confirmation that the seven are gaffes nor proof Scan is wrong. Scan's estimated expected-score loss is calibrated on its own self-play and not a universal value; Jass's shallower conservative depth and different evaluation are also not an oracle.

| Source game | Ply | Played | Scan 50k/150k proxy regret | Jass H8/H10 regret cp |
|---|---:|---|---|---|
| rc2-4-790 | 23 | 21-26 | .3556/.3182 | 16/0 |
| rc2-4-790 | 78 | 26-21 | .3089/.1968 | 17/14 |
| rc2-3-716 | 48 | 31-27 | .1985/.2005 | 11/9 |
| rc2-4-790 | 24 | 32-27 | .3386/.3143 | 0/3 |
| rc2-4-790 | 48 | 48-42 | .1630/.1921 | 38/24 |
| rc2-4-790 | 68 | 32-27 | .1925/.1563 | 25/0 |
| rc2-4-790 | 73 | 17-22 | .1876/.3148 | 37/17 |

Example: ply 78 in rc2-4-790, W plays 26-21, both references agree 32-27 as best, but disagree on error severity. Ply 23, B plays 21-26, Scan finds multiple substantially preferable alternatives while Jass H10 ranks played best. This is precisely why one engine's scores must not determine self-play rejection. Next: verify strategically characterized human positions and lines (DILF/FMJD independently of engines), compare depth versus evaluation and retain confidence/abstention. The five axes remain descriptive opportunity-normalized diagnostics; no automatic score filtering or promotion. Pause heavy PC jobs pending justified next experiment. Local verified-analysis.json contains all roots, exact FENs and candidate moves.
