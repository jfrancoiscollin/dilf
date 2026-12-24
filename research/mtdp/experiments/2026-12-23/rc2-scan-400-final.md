# Jass RC2 vs Scan 3.1 — duel indépendant de 400 parties, 24–25 décembre 2026

**Résultat terminé à 00:17:55 (heure de Paris), le 25 décembre.** Le contrôle de force compare RC2 original (PR #1097) à Scan 3.1, avec CURRICULUM inchangé ; il ne teste pas le correctif ultérieur de métadonnée de promotion (#1098). Aucune nouvelle formation des poids ni modification de production.

## Résultat principal (200 paires)
- Jass : 48 victoires, 52 nulles, 300 défaites ; score 18,5 %.
- Écart Elo relatif : 400 log10(0,185 / 0,815) = −257,59.
- IC 95 % bootstrap par paires d'ouverture (20 000 rééchantillonnages) : [−291,32 ; −226,26] Elo.
- 100 paires perdent les deux parties, 52 produisent 0,5 point sur 2 et 48 produisent 1 point sur 2 ; aucune paire au-delà.
- Score Jass selon couleur : Blancs 12,25 %, Noirs 24,75 %. Ce déséquilibre est lié au pool/couleurs et ne doit pas être interprété causalement sans contrôle.
- Écart selon profondeur de l'ouverture (50 paires par strate) : 4 plies −330,23 ; 6 plies −281,68 ; 8 plies −224,97 ; 10 plies −209,91 Elo.

Le tournoi a été suspendu à 338 parties lors du changement de processeur AMD vers Intel, puis repris uniquement après retour à AMD EPYC 9V74, vérification des empreintes, tests natifs et contrôles de légalité dans les deux couleurs. Les deux journaux finaux contiennent exactement 200 parties chacun, sans duplicata (id ouverture, couleur) ; les 200 paires sont complètes. Aucun résultat de la session initiale interrompue n'entre dans ce bilan.

## Limites et interprétation
Le protocole est à **200 ms nominaux**, pas une adjudication stricte du temps : 37 coups Jass ont dépassé 300 ms, contre aucun Scan. Les simulations de première violation à 240 et 300 ms donnent respectivement −253,31 et −273,92 Elo ; la simulation à exactement 200 ms est dominée par le faible surcoût mesuré des réponses Scan et n'est pas une mesure de force utile. Ces scénarios post hoc ne sont pas un nouveau tournoi. La profondeur et le nombre de nœuds de deux moteurs différents ne sont pas directement comparables. L'intervalle de confiance porte sur ce protocole/pool et ne garantit ni un Elo absolu ni le résultat à une autre cadence. On ne peut additionner causalement l'écart de ce duel et les gains du duel RC1/RC2 pour extrapoler contre Scan.

Le point de départ avant le réentraînement est donc RC2/CURRICULUM à environ −258 Elo face à Scan dans ce protocole. Prochaines étapes : rerun chronométrage strict à matériel égal, analyser les défaites par alternatives forcées et comparaisons d'évaluations à budget égal, puis évaluer des poids réentraînés contre CURRICULUM dans la même architecture. Tenir à part les ouvertures de contrôle de la calibration WDL. Le corpus brut et l'environnement reproductible sont conservés en archive privée ; la somme SHA-256 du ZIP permet d'attester la version finale sans exposer de poids.

## Reçu reproductible exact

```text
d496e1ace69c23b656af424155cd8153169d8d6530fefdce8042fc892e717b5a  ../RC2-Scan-resultats-checkpoint.zip
# RC2 vs Scan 3.1 independent restart, 24 Dec 2026
Previous run interrupted by server reinitialization: local journals gone, no games reused or pooled. RC2 commit 376bad580bf710944ecd14780c680dfa2629c9cc, search source blob 8f7c6c6a400f6920225ab0891ce871111465757b. CURRICULUM same exact raw SHA 319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1. Scan binary/eval match original. Compile portable x86-64-v3 with same flags; fresh build, 27881 assertions passed. New frozen 200-opening pool, 50 in each 4/6/8/10 plies, seeds 19067231,24879311,37861571,49116337. Excludes archived old-openings.json and duplicates; prior nonarchived pools lost, no claim of disjointness with them. Colors swapped: 400 games, cap300 plies, 200 ms nominal both, single thread, TT16 MiB, book/bitbases off, no ponder, cores2/3. Jass authoritative legal moves, exact mask for Scan captures; if endpoints-only only accept unique legal move, never guess. Repetition and draw rules as previous match. All measured wall times include request-to-answer; record CPU, nodes, depth and sens 200/240/300 ms, no strict clock claim. Primary paired bootstrap 20k reps. Scan arm base; Jass arm opt. No weight change or production modifications. Save checkpoints in durable private Library or research branch regularly.
2e756d1a28bb80ccf332c551a463c502cb8fe5793866b0bb5cb9ccb93f9bd811  ../jass/driver
81f0ab20481b7c8e94f5d084f47a34c3936259f36a83447ef6f607d89624f621  ../jass/driver.cpp
4f189d53908ef392a8699f3ab9f0984ba760b6243d47b127f40270ef6b1ab0ac  ../jass/Makefile.recovery
319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1  ../curriculum.pjtw.raw
a634cbb44c9528eab277cdf6cdf8d29d506318ce5fba3f9bc69c2025b5941864  ../scan31/scan_linux
0e7161c38af605f5e367f3f8fe17525d1c40db722714c68921971b386e58abba  ../scan31/data/eval
55b324788a36388fe9b2e91f540379aea45938205f2f1a234765bc330bba685c  match.py
2510bbdba48209375159eee40008f1dde1a2d7255c6307d9b42058095dfe0d79  report.py
994b2b6267d5a7893f7df558e1d6d6b37552721b7375199980c863d64709f730  openings.json
5b812590f74e52aa99eac6449dcb500ed35f15512198777a347d88a3c0f271f2  old-openings.json
249417271e58c271ebec154c3e609d46b7da8fb984e633dbacc2b14c3f081fba  PROTOCOL.md
GAMES 400 PAIRS 200 UNPAIRED 0
PAIRED WDL 48 52 300 score 0.185 elo -257.59435213478514 pair boot95 -291.3157405671028 -226.261814021246
PENTANOMIAL {0.0: 100, 0.25: 52, 0.5: 48}
TERMINATION {'D3': 4, 'W': 149, 'B': 199, 'D25': 42, 'DCAP': 6}
COLOR OPT_W 0.1225 OPT_B 0.2475
base {'nodes': 20531900780, 'depth': 464473, 'wall': 4266610.458791945, 'cpu': 4247850.0, 'plies': 26907, 'late_240': 11, 'late_300': 0} avg depth 17.262162262608243 NPS 4812227.640255079 avg wall 158.5687909760265 max_wall 285.02935500000603
opt {'nodes': 12033771122, 'depth': 557216, 'wall': 3971994.030787995, 'cpu': 3962499.066, 'plies': 26764, 'late_240': 39, 'late_300': 37} avg depth 20.8196084292333 NPS 3029654.885864128 avg wall 148.40808663831996 max_wall 6929.390151000007
STRATUM 0 pairs 50 score 0.13 elo -330.2303601247127
STRATUM 1 pairs 50 score 0.165 elo -281.68101250787834
STRATUM 2 pairs 50 score 0.215 elo -224.97247873185887
STRATUM 3 pairs 50 score 0.23 elo -209.9051556619556
SHADOW first violation limit_ms 200 WDL 353 0 47 score 0.8825 elo 350.27073898084194 pair boot95 304.7609469401415 401.9195531527076 violations {'base': 353, 'opt': 47} changed 315
SHADOW first violation limit_ms 240 WDL 53 45 302 score 0.18875 elo -253.30709980287992 pair boot95 -289.68453730720796 -219.86876874730967 violations {'opt': 27, 'base': 9} changed 16
SHADOW first violation limit_ms 300 WDL 45 47 308 score 0.17125 elo -273.91718449934655 pair boot95 -309.9970924555256 -240.82399653118495 violations {'opt': 26} changed 8
OVERSHOOT base over200 count 21125 excess_ms 21309.797579947626 over240 11 over300 0
OVERSHOOT opt over200 count 5466 excess_ms 120033.36815599944 over240 39 over300 37

```
