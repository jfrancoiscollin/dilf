# Broad WDL and decision loss — 26 December 2026
Previous 511-root-only learned challenger [lost −86 Elo](mtdp-rc2-weight-duel-400-final.md). Instead of adding compute blindly, leverage **all 34,707 audited WDL training records** plus 511 fully labeled decision roots. Validation 4,878 WDL records and 87 decision roots; already-opened test excluded entirely from this development run, not reused as a final test. Same base CURRICULUM and RC2 corrected search, no production changes.

Three losses: WDL (λ=0), MIX25 (λ=.25), MIX50 (λ=.50); objective (1−λ) mean WDL BCE + λ expected clipped H8 regret + λ-independent L2 anchor. WDL batch 256, independent regret-root batch 32, 600 Adam steps, LR .003, L2 .002, ε10cp, τ=.25 pawn, seeds 20270132–34. Each arm shares deterministic sampling schedule by seed; 68,274 active training-only canonical coordinates. Exact fold and 24-position native baseline and each candidate gate (216 candidate checks): max error zero. All nine weights exported separately; hashes and native loads verified. [Code](mtdp-rc2-fit-broad-wdl.py) / [raw metrics](mtdp-rc2-broad-wdl-fit-results.json).

| Model | Validation full WDL NLL | Raw regret cp | Clipped regret cp |
|---|---:|---:|---:|
| A frozen | .383629 | 70.178 | 6.960 |
| WDL mean | .376487 | 84.527 | 7.136 |
| MIX25 mean | .374008 | 63.115 | 6.862 |
| MIX50 mean | .374662 | 53.715 | 6.356 |

MIX50 lowers broad validation NLL by 2.34%, raw regret by 23.46%, clipped regret by 8.67%. All 3 seeds improve each of those metrics relative to frozen A. WDL alone reduces NLL but worsens decisions. This is meaningful development evidence, not independent test or Elo evidence. Candidate MIX50-20270133 selected by minimum validation raw regret among candidates with broad NLL and clipped regret ≤ A, same selection criterion as before (broad WDL now all 4,878 validation records). Candidate NLL .375046, raw regret 50.448 cp, clipped 6.253 cp, SHA-256 9b6c3e9d24b6aabd2ceb700ebc446554876dc80d53e5db9ea215d87ba377b9fc.

New exploratory 400-game paired duel started from 200 independently generated openings, seed 20270141, SHA-256 72722410bbb968c2bd512cb52e8602f2a0e8853d09fb891126cd3e9a13d0609a. Excludes exact canonical root states from all pilot traces, H4/6/8 action child labels and first weight tournament openings. Exact 80k nodes, max depth12, max300 plies, same native strict driver, one thread/16MiB TT, no book. Report paired Elo interval and sensitivity to unresolved caps. No promotion without a real independently confirmed force gain.
