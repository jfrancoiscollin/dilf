# MTDP — native-rounded witness learning V2, independent decision qualification

Nine new runs: same from-scratch 506,765-position WDL checkpoint and matched seed/steps/batches as [V1](mtdp-rc2-million-witness-v1.md), λ .05/.10/.25 × three seeds. Use the actual rounded H2+capture-closure teacher tree for full MAX/MIN witnesses; per-leaf native convex envelope from [the proven native rounding extension](mtdp-native-rounded-witness.md), anchor tangent at the common scratch weights, tolerance .01500001 in piece units (1.500001 cp). Reference cost from conservative H8 as before. No CURRICULUM initialization; no selective search equivalence. All exports exact fold, hashes independently checked, native parity 24/24 max0 and zero observed bound violations. Prior WDL continuations reused, no added training difference outside objective.

**Fresh decision validation:** 450 root samples, seed20270321, 150 per phase, from previously unlabelled games within the audited validation split (all V1 root game IDs excluded). 324 full numeric H4/6/8 labels, 59 forced, 67 terminal/mate/cap; 168,812,517 search nodes, then 313 nonterminal legal trees, 28,114 leaves, 3,272 actions. No fit on this cohort, no locked test read. 6,260 independent native 80k exact root searches (20 models ×313) with exact histories. All raw file and weight hashes matched, zero stderr.

| Model | Native root regret cp | Clipped 10cp | Native WDL NLL (unchanged broad dev) |
|---|---:|---:|---:|
| SCRATCH | 11.192 | 4.150 | 0.148491 |
| CURRICULUM | 5.773 | 2.575 | 0.195608 |
| NATIVE05-20270311 | 10.038 | 3.962 | 0.148303 |
| NATIVE05-20270312 | 10.764 | 3.818 | 0.148379 |
| NATIVE05-20270313 | 9.780 | 3.783 | 0.148350 |
| NATIVE10-20270311 | 9.240 | 3.891 | 0.148820 |
| NATIVE10-20270312 | 9.125 | 3.859 | 0.148814 |
| NATIVE10-20270313 | 8.687 | 3.783 | 0.148912 |
| NATIVE25-20270311 | 9.077 | 3.591 | 0.149562 |
| NATIVE25-20270312 | 10.425 | 3.933 | 0.149844 |
| NATIVE25-20270313 | 10.077 | 4.093 | 0.149893 |
| WDL-20270311 | 10.294 | 3.831 | 0.147939 |
| WDL-20270312 | 7.901 | 3.703 | 0.148365 |
| WDL-20270313 | 10.284 | 4.048 | 0.148081 |
| LTREE-20270311 | 10.070 | 3.818 | 0.148902 |
| LTREE-20270312 | 8.946 | 3.815 | 0.149288 |
| LTREE-20270313 | 10.486 | 3.824 | 0.149280 |
| LCERT-20270311 | 8.134 | 3.505 | 0.149491 |
| LCERT-20270312 | 9.693 | 3.728 | 0.149726 |
| LCERT-20270313 | 9.965 | 3.834 | 0.149865 |

Predeclared qualification: V2 only, raw and clipped native regret ≤ same-seed WDL continuation with at least one strict improvement, native WDL NLL ≤1.01× matched control (bounded experimental trade-off; not production gate). Two qualified: NATIVE05-20270313 and NATIVE10-20270313. Selected **NATIVE10-20270313**, SHA256 `14b0cd649d059961791cb036ac92a1c93b7a63e5c0e8153602a3fcb7ccba376d`: raw 10.284→8.687 cp (−15.53%), clipped 4.048→3.783 (−6.55%), 137→149 exact H8 optima/313, NLL 0.148081→0.148912 (+0.562%). The H8 teacher is CURRICULUM, not an optimal-play oracle. On this fresh cohort not all V1 improvements replicate. No inference of Elo yet.

Next: automatically run 400 games against the corresponding WDL-20270313 continuation on new 200 paired openings, seed20270331, 80k exact nodes depth12 cap300, exclude all corpus histories/prior benchmark roots and labelled children. Verify all new opening keys against derived tree leaves too. This match isolates the effect of loss versus WDL continuation; it is not against CURRICULUM and cannot justify production promotion. 

[Machine-readable metrics](mtdp-rc2-native-witness-v2.json).
