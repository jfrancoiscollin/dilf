# Scan-TREE25 vs CURRICULUM — 400 games

26 Dec 2026. Both RC2, same exact 80k node limit, depth 12, 300-ply cap, 200 novel paired openings (seed20270211), candidate SHA edbd97e08fafd1fc0ea0ddcd5d0e85b55f7f41131c131be17d67a06bdf388c3d; champion unchanged. All eight workers exit zero; all eight game hashes match manifest; 400 unique game/color rows with both colors per opening.

**167 W / 63 D / 170 L**, 49.625%, **−2.61 Elo**, paired bootstrap 20,000 seed20270212 95% CI [−21.74;+16.52]. Excluding six whole capped pairs: 194 pairs, −2.69 Elo [−21.52;+16.13]. 50,543 plies, 1,893,055,345 nodes. No statistically demonstrated gain; no promotion. The teacher/true-search qualification markedly improves decision metrics but is not yet a substitute for Elo. This is closer to parity than the 64k/256k Jass-teacher candidates at their respective fresh openings; not a direct matched comparison between those candidates.

Next research: expand the independent, stable teacher information on new roots; keep test openings away from training. Preserve incumbent and investigate where teacher improvements fail to translate into match wins. No million-position blind scaling.
