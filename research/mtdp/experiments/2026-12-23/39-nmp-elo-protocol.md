# NMP tactical guard vs RC1, paired independent Elo, 24 Dec 2026
User explicitly approved 400 games at 16:30 Paris. Frozen A: only add `&& !tactical` to NMP eligibility of RC1. Both portable x86-64-v3, same evaluation, unchanged CURRICULUM weights, same RC1 components; no direct-diagonal experiment integrated. Use same driver and same compilation flags as portable preflight. Compare 200 fresh openings, each twice swapping colors, strata 4/6/8/10 plies 50 per stratum, fixed seeds 1251207,2426059,3926273,5141321; exclude all prior 400 opening FENs/hashes. 100 ms nominal per move, TT16 MiB, 1 thread per engine, 2 workers (cores 2,3), no opening book; depth cap 64, game cap 300 plies, existing Jass rules/driver agreement check. No paid resources or prod deployment. Primary 200-pair Elo with paired 95% bootstrap (20k draws), positive only if lower bound >0; negative if upper <0; otherwise inconclusive. Measure depth, wall, CPU, NPS and cap draws; secondary shadow-referee first violation at 100/120/150 ms, not a strict clock tournament. On errors stop and verify; never impute losses or replace binaries mid-run. Separate from interrupted ALL+D_K confirmation. No training.

a62d102cba9fcbc3b774894c09254edffa554d7582b202276dba7cc7cfce231a  driver_base
173533626a4b66f7d8cd8c4861e3241e13232c3507366db7aebe90c331ab91ee  driver_opt
319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1  ../curriculum.pjtw.raw
563a5e724c428552e9ba46fa5a2e687bbc12c8a0eef018e995cd3de2034da76b  openings.json
d8119a90402daabf9451ce88f96c7a4fa4d9f5feb9999c682fcc67e3d7420576  match.py
43237022755efad66d30fc1dd39f2e9aa803c72406b7cf19176f491729614017  driver.cpp
d2a56305bdf43246f0cc59ae61927dd80353d4bf86a20d22e216f39f2139193d  report.py
5a8c777bcfd1ed886cdb758cf7af0084c604c215a25f1911f588c6fb887cd88c  PROTOCOL.md
22d9584dd76e00356130c19c58a3b7f454ce9e0a1029004ddfdb0d9e2c9e309b  search_tactical.cpp

OPENINGS 200 563a5e724c428552e9ba46fa5a2e687bbc12c8a0eef018e995cd3de2034da76b
SMOKE 2 True DCAP
SMOKE 2 False DCAP


Lancement effectif 2026-12-24 16:31:52 Paris. Contrôle FEN/hash : 200 nouveaux uniques, zéro recoupement avec les deux pools précédents. À 16:33 Paris, 6 jeux enregistrés. Aucun résultat de force à ce stade.
