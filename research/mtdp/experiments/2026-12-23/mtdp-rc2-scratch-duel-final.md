# RC2 zero-initialized first tournament — final
400/400 games, 200 novel color-paired openings seed20270281, identical engine and search parameters: 80k exact node/12 depth/300 cap. Champion and candidate SHA256 in manifest, all 8 worker exits zero, per-shard SHA verified, no stderr. All 400 entries unique, each opening played in both colors. No model promotion.

Candidate 89 wins, 35 draws, 276 losses: score 26.625%, **−176.10 Elo**, 95% pair-bootstrap [−206.25 ; −148.23] (20k repetitions, seed20270282). Excluding 5 cap pairs: 195 pairs, −175.73 Elo [−206.65 ; −147.19]. 45,982 plies, 1,663,511,352 nodes. Termination reasons 365 no legal moves, 25 threefold, 5 25-move, 5 ply cap. The lower WDL log-loss (−10.5%) does not translate to strength, and 134k training positions is an extremely small subset relative to CURRICULUM's historical 6M.

## Next learning curve scale
Generate 768,000 additional raw WDL positions (8×96,000, seeds2027029002–09), on the same RC2 CURRICULUM teacher, unchanged 80k exact node budget, 12/16/20 opening randomization stratified across train shards, 16 in held-out shards. Combined with original 256k raw, 1.024M generated, not 1M train. Whole-game legality audit, canonical exact state key, new holdout and previous holdout exclusion, prior six tournament opening pools excluded; deduplicate sample positions within each split. Train from zero on merged audited training samples. Fresh validation from independently generated games, old and new models evaluated there, new test stays locked. Same 100 L-BFGS iterations and ridge levels 1e-5,1e-4,1e-3 to compare fixed-budget learning curve; then consider convergence, context labels, and matched games. This is staged, controlled data growth, not a promise of superiority. No production changes.
 
Manifest opening SHA: f09ba68a3b308ca02bc6cc30747c1789b6f7318e391748b2176b80f5ecde0dd7. Candidate: 98fef6d8f4f0fb7487fe52756586c74a8a30e4777571da8c4f3648092ff00078. 
Raw per-shard SHA256:
- games-2.tsv: 8036122bca247e2c330042ba3c87b66413a16319ba7f7789f9766b2c36e43ea8
- games-5.tsv: 74fb41a4511ba31cd02d6c5bf63deed5a5c91c423dbdc56a0390722e1f7947a0
- games-0.tsv: 6835eaecec23733c385acfc77cc41ea7c5206933ea6558067c6a009c294aa901
- games-4.tsv: 2688af3ddadb7ead16345f87f5dc96ee8c4ef46e8b815177aecd5a3ffbfafeb2
- games-6.tsv: 664dc94117e3e722adcb5bdc153c2ba672f91985f52c116fb7f614ea49c354f5
- games-7.tsv: 8f077980beb75c3de1b92e1a450f56a56098018a742d687a8ec8c129a781b53f
- games-1.tsv: 75a7d8c1bf1748fa17dad970ac2bb181e04340c633e9ef42fb74eb2599017c22
- games-3.tsv: ae6056acf302c475ab832dc173051724261afef4cd8533ee0764952668ce19a0
