# RC2 scratch learning curve — 506,765 train positions, 400-game duel (2026-12-26)
 
**Outcome:** 95 wins / 37 draws / 268 losses, score 28.375%, **−160.85 Elo**, 95% paired bootstrap CI [−190.85, −131.94]. Excluding all 10 opening pairs with a capped game: 190 pairs, 28.026%, −163.84 Elo [−195.76, −134.32]. All 400 games, 200 opposite-colour opening pairs, all eight worker exit codes 0 and zero stderr. All game TSV SHA-256 values independently matched the manifest. 46,655 plies, 1,689,796,081 nodes.

- Candidate `full-wdl-1e-5`, zero-initialized, WDL outcome-prediction training only, 506,765 deduplicated training records. Selected by frozen native validation NLL before tournament.
- RC2 engine `037f8edd52c034edc7748bff5f0d65e63125bce4`; unchanged champion and same exact 80k node budget, depth 12, 300-ply cap, same duel driver as previous matches.
- Seed20270301, 200 fresh openings, each played twice with reversed colours; all four dataset traces, prior labelled children and six preceding opening pools excluded. Opening SHA-256 `85e2de5cb2e8b2021148ec8dcb0a0e48c5a6181517ae90bee2eaaa44a1d95cf9`.
- Paired bootstrap 20,000 draws over openings with replacement, seed20270302. Score uses win=1, draw=.5, loss=0; Elo=400 log10(p/(1-p)).
 
The prior 134k scratch model was −176.10 Elo [−206.25, −148.23]. The current point estimate is 15.25 Elo higher, but because the tournaments used different openings, and both intervals overlap substantially, this is **not** a demonstrated improvement between the scratch models. The same fresh dev cohort showed a 2.11% NLL improvement over 134k and 24.09% over CURRICULUM; this has not translated into playing strength. Outcome prediction alone does not optimize the decisions made by search.
 
**Decision:** retain CURRICULUM untouched. Next compare WDL-only with WDL + exact minimax-tree regret and WDL + convex strategy-witness regret on matched training/validation data, initializations and budgets. Fresh locked test remains untouched. 
[Audit](mtdp-rc2-million-audit.md) · [Fit](mtdp-rc2-million-fit.md) · [Raw duel metrics](mtdp-rc2-million-duel-final.json).
