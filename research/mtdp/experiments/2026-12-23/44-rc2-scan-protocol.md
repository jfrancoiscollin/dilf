# 44 — Duel RC2 vs Scan 3.1

Lancé le 24 décembre à 18:00:26 (Paris), après fusion et CI postmerge de RC2. Aucun résultat de force à ce stade. Jass est l'arm opt et Scan l'arm base dans les journaux. Les deux moteurs utilisent leur propre évaluation, pas de livre ni bases de finales. 400 parties prévues.

# RC2 versus Scan 3.1 — 24 Dec 2026
User authorized benchmark after NMP promotion. Jass RC2 develop 376bad580bf710944ecd14780c680dfa2629c9cc, search.cpp blob 8f7c6c6a400f6920225ab0891ce871111465757b; same CURRICULUM weights 319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1. Jass driver only adds LEGAL listing protocol, compiled portable x86-64-v3 with same objects and tactical search object. Scan 3.1 Hub verified handshake, binary SHA a634cbb44c9528eab277cdf6cdf8d29d506318ce5fba3f9bc69c2025b5941864, normal eval SHA 0e7161c38af605f5e367f3f8fe17525d1c40db722714c68921971b386e58abba. Both one thread, TT16 MiB, book and tablebases off, no pondering (go think, no ponder). 200ms nominal per move, max depth64. 200 newly sampled openings, 50 in each of 4/6/8/10 plies, fixed seeds 7139211,8263423,9387317,10452739, disjoint from all 600 prior FENs/hashes, clock zero at start. Pair colors. Jass authoritative move legality incl compulsory majority capture, repetition and 25 move draw, cap300 plies; Scan sends full move history from opening FEN. Capture endpoints alone accepted only if uniquely legal; supplied capture list must exactly match mask and count; any ambiguity or failed legal move aborts, never impute. Both external wall milliseconds command-to-answer, Jass internal wall also logged, Scan protocol info reported where provided. Cores2/3 solely, paired bootstrap 20k replicates, relative Elo only. Shadow first-overrun at 200/240/300ms as sensitivity, not strict match. No selfplay/training or other changes. Smoke both colors 60 plies, 15/14 captures, no errors; repeated after timer logging update. 
16f804d428997560fc164dbcf5cd927ba42afd3052986f8371fe67840b3c9d4e  driver_opt
e3e62db592c7c962d2489cb4c62c7b067a978988bbddd0ee7a16d410e8d01638  driver.cpp
d2ab02db3efc258b70a59daefbc88c91a32de177acc1c52898373a21baa9f0ae  match.py
26654d4708a9e8ade23048110cfec73deb075c928fa73f56919d2ed3e3fe5529  report.py
7fd726b3591834f012ab15ca47d839518d88b68acdf746355b4f7f80aab8c9d2  openings.json
fe7fe681a1c3c202407c7a6e3d177b08e01629ff5b9ea367f9c49c81bb4ddfb8  PROTOCOL.md
319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1  ../curriculum.pjtw.raw
a634cbb44c9528eab277cdf6cdf8d29d506318ce5fba3f9bc69c2025b5941864  ../loss_diagnostics/scan31/scan_linux
0e7161c38af605f5e367f3f8fe17525d1c40db722714c68921971b386e58abba  ../loss_diagnostics/scan31/data/eval
OPENINGS 200 7fd726b3591834f012ab15ca47d839518d88b68acdf746355b4f7f80aab8c9d2
SMOKE True DCAP 60 captures 18
SMOKE False DCAP 60 captures 16
