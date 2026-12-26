# MTDP — protected decisions failed native qualification (2026-12-26)

All six protected TREEQ fits completed; 1,368 native searches (8×171 development roots), zero stderr, all row hashes verified. Existing test data excluded. The development cohort is not independent because previous fits were evaluated on it.

| Model | High-budget regret (cp) | clipped persistent regret (cp) | stable-A high-budget regret (cp; n=133) | WDL NLL |
|---|---:|---:|---:|---:|
| CURRICULUM A | 14.2924 | 7.6023 | 3.7895 | .270031 |
| PROTECT025-20270261 | 17.7076 | 9.4327 | 10.1504 | .261148 |
| PROTECT025-20270262 | 19.6901 | 9.6316 | 11.9624 | .261359 |
| PROTECT025-20270263 | 16.0351 | 8.3860 | 9.9098 | .260575 |
| PROTECT100-20270261 | 17.3099 | 9.2222 | 8.8947 | .261519 |
| PROTECT100-20270262 | 17.2749 | 8.2690 | 10.2180 | .261462 |
| PROTECT100-20270263 | 18.6550 | 9.4094 | 11.4286 | .260873 |
| prior ScanTREE | 16.8830 | 8.6140 | 9.9323 | .261079 |

No candidate meets the frozen qualification. Stable-group deterioration persists despite hinge protection of shallow surrogate margins: the mathematical bound does not transfer directly to actual deeper selective search. WDL improvement alone is not sufficient. No Elo tournament, no promotion, no change to champion.

## Next experiment: selective challenger, equal node budget
Fixed challenger is the previous near-parity ScanTREE (SHA edbd97e08fafd1fc0ea0ddcd5d0e85b55f7f41131c131be17d67a06bdf388c3d), not selected using the current development set. Use same exact replay on 1,541 training roots and 171 development roots. Native champion search at 10k and 20k nodes (separate cold TT), then 50k nodes with either A or B, so the total never exceeds 80k. Baseline A80k and staged A-only/B-only controls. Predetermined switch rules: change of best move, absolute score variation >=20,40,80cp, or OR of these. No teacher signals at runtime. Choose rule only on training if total regret, clipped and stable-subgroup mean regret/clipped are all no worse than A80, total raw regret strictly better; select lowest raw then clipped. Development cohort used descriptively, a positive result necessitates new independent positions and then paired match at equal budget. No actual strength gain assumed; the overhead of repeated cold searches is accounted for in node budget but wall time not yet benchmarked. All hypotheses reversible and isolated.
