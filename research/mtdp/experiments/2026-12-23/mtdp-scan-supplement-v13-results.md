# V13 — transfert Scan vs RC2, dernière expérience séparée
27 décembre. V13 ne fait pas partie de la lignée pure G0→G1→G2 demandée par JF à 09h26.

3 200 parties Scan equal, 256 000 positions brutes, 394 388 plies audités, 240 452 positions nouvelles après canonisation et exclusion antérieure. 18,615 milliards de snapshots nœuds, zéro cap. Corpus base V8 identique 720 615 positions, compléments RC2 et Scan exacts de 195 000 (60k début / 75k milieu / 60k finale), donc 915 615 positions par bras. Même architecture, poids initiaux nuls, WDL, 100 L-BFGS, L2=1e-4. WDL des compléments non forcé : RC2 W93 819/D8 292/L92 889; Scan W68 887/D57 995/L68 118. Vérification des hashes poids, sélections, données et parité native au maximum 1 cp.

## Duels indépendants
200 ouvertures nouvelles communes, couleurs échangées, 80k exact depth12, cap300, bootstrap par paire 20k seed20270508. 1 200 parties, 24 journaux/exits/sha et stderr vérifiés, ouvertures canoniques disjointes des précédentes.
| Comparaison | V/N/D | Elo | IC95 | hors paires avec cap |
|---|---:|---:|---:|---:|
| Scan vs RC2 (primaire) | 161/57/182 | −18,26 | [−37,49; +0,87] | −19,62 [−38,46; −0,89], 195 paires |
| Scan vs V8 mixed | 172/58/170 | +1,74 | [−19,13; +22,62] | 0 [−21,86; +21,86], 191 paires |
| Scan vs Curriculum | 94/36/270 | −164,07 | [−193,17; −136,97] | −164,25 [−196,47; −136,18], 193 paires |

Ce complément Scan ne démontre aucun gain face à RC2 à volume égal. Ce n'est pas une preuve d'inefficacité générale des données Scan, mais une clôture justifiée du transfert actuel. La lignée autonome demandée par JF n'utilise aucun de ces poids ni corpus. Aucune promotion de production.
