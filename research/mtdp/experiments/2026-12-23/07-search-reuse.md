# Journal expérimental MTDP — 23–24 décembre 2026

Compilation des notes scientifiques de la session ; résultats historiques, non déployés et à interpréter sous les hypothèses indiquées. Les résultats isolés ou négatifs sont conservés. Les références aux opérations de connexion et aux chemins de stockage privé sont omises.

## 23 décembre, 22 h 32 — E_capture dans la recherche complète : gain non établi

Test factoriel borné sur 16 racines légales inédites (8 avec dames, 8 sans), quatre seeds 19973, 39829, 64283, 95131 ; aucune racine commune avec les cinq lots géométriques précédents. Profondeur 8, limite exacte 8 000 nœuds/racine, TT 4 Mio, un thread et poids CURRICULUM authentifiés. Quatre bras : témoin, AB (plans binaires + table int16), E (seule génération des captures de dames par rayons binaires), ABE. Quatre répétitions, quatre cohortes et deux cœurs CPU épinglés, ordre de Williams.

Parité exacte sur les quatre bras et chaque répétition : 82 800 nœuds, 38 291 évaluations, scores, coups et PV, profondeur, arrêt. Digest statique identique sur 5 306 visites : 17751616991326829427 ; reçu SHA-256 cb101996da195331549b44f4882a064d80e68f52c2341267ec9e4452fbf1f62b.

| Bras | Ratio CPU médian / témoin | Ratio CPU cumulé | Paires favorables |
|---|---:|---:|---:|
| AB | 0,9571 | 1,0147 | 17/32 |
| E | 1,0370 | 1,0487 | 14/32 |
| ABE | 0,9971 | 0,9945 | 17/32 |

ABE/AB : CPU cumulé 0,9801, médiane 1,0420, 14/32 favorables ; ratio ABE/témoin sur cœur 4 = 0,9175, sur cœur 5 = 1,0995. Les coups sont strictement conservés, mais pas de gain global robuste. Le gain isolé de 45–50 % de la génération ciblée des rafles ne peut donc pas être extrapolé au moteur entier.

**Nouvelle borne de portée (modèle de coût additif).** Si une étape représente une fraction f du temps initial et que son coût est multiplié par r, à travail et autres coûts identiques le ratio total est 1−f(1−r). Ainsi r=0,5 ne peut économiser 5 % du temps total que si f≥0,10 ; si f=0,02, le gain maximal attendu est 1 %. Avec une surcharge normalisée δ, le gain net vaut f(1−r)−δ. Cette borne ne mesure pas f dans Jass et suppose l'absence d'interactions microarchitecturales ; les timings actuels ne permettent pas d'identifier f. Prochain : mesurer la fréquence réelle des appels et le coût des rafles de dames dans la recherche, distinguer nœuds avec dames / sans dames et viser un phénomène fréquent ; conserver E comme optimisation exacte, sans l'intégrer sur foi du microbenchmark.

Artefacts reproductibles : géométrie ABE, seed et protocole dans probe.cpp et run_factorial.py ; traces et huit reçus de parité conservés avec les quatre binaires dans le dossier expérimental geometry_abe_small. Aucune modification du moteur de production.

## 23 décembre, 22 h 37 — Profilage et réutilisation exacte des coups (Q)

Sur les 16 racines ABE (82 800 nœuds, 38 291 évaluations), instrumentées sur deux cœurs : 78 839 générations, 25 687 avec prise, 13 156 avec dame au trait, 13 164 départs de rafle de dame, 25 094 appels DFS internes ; 25 144 tests d'existence de capture, dont 2 842 avec dame. Ces comptes se reproduisent exactement. Les chronos instrumentés ralentissent le moteur de 1,66× à 2,86× : proportions indicatives seulement. Les rafles de dames occupent 1,11–2,86 % du temps instrumenté ; évaluation, application des coups, génération générale et ordre dominent selon les cohortes.

**Lemme de transfert déterministe.** Soit G(s,π) la liste ordonnée de coups légaux avec politique immuable π. Deux appels adjacents à G(s,π) sans changement de s ou π peuvent partager la liste sans changer le résultat. Dans Jass, negamax génère la liste puis quiescence la régénère à h≤0 ; le passage par pointeur constant supprime le second calcul ET l'allocation, sans hachage ni approximation. Le même transfert vaut pour le razoring avant réordonnancement. Arrêt, compteurs, trace, majorité, terminal, évaluation et exploration des descendants restent inchangés. Politiques TB/DSSD figées nécessaires.

Q + E_capture vs E_capture, mêmes 16 racines de découverte, h8/cap8 000, TT4 Mio, un thread, CURRICULUM ; quatre répétitions, quatre cohortes, deux cœurs. Élimine 17 359 appels et allocations redondants (22,02 %). Reçus identiques sur 82 800 nœuds, 38 291 évaluations ; SHA-256 cb101996da195331549b44f4882a064d80e68f52c2341267ec9e4452fbf1f62b. CPU médiane ratio 0,9149, cumulé 0,9436 (−5,64 %), 21/32 favorables, ratios cumulés par cœur 0,9270 / 0,9595. Réplication sur nouvelles racines nécessaire.

Transition directe bitboard : retirer origine de sa catégorie, ajouter destination à catégorie finale, effacer ensemble capturé des deux bitboards adverses. Hash : XOR clés origine/destination/types, capturés classés par type, trait ; retour origine de même type s'annule. Horloge zéro si pion/capture, sinon +1. Diagnostic 129 083 transitions/16 000 positions (5 409 prises, 9 612 coups de dame, un retour origine) sans divergence bitboards, trait, hash, horloge. Variante compilée sans changement de classe dans recherche : mêmes reçus, CPU cumulé +0,55 %, médiane +2,64 % ; pas de gain global robuste. Microbenchmark côte-à-côte avec déclaration de membre ajoutée à une copie d'en-tête (sans changement de disposition) non probant pour la production.

Artefacts : profile_jass (analyze.py et mesures), after_bulk (formule, benchmark, reçus), reuse_qsearch (search.cpp, probe.cpp, compare.py, temps et reçus). Aucun changement production. Priorité : réplication Q + AB, puis génération différée en quiescence calme avec garde d'immobilisation, budgets et traces.

## 23 décembre, 22 h 41 — Q : confirmation des calculs économisés, gain temporel non robuste

Réplication disjointe : 16 racines légales (8 avec dames), seeds 40529, 71983, 93103, 27361, aucune racine commune avec les six lots précédents. h8, cap8 000, TT4 Mio, un thread, CURRICULUM, quatre répétitions et quatre cohortes sur deux cœurs. E_capture commun aux quatre bras (E, ABE, EQ, ABEQ). Après correction du contrôle de chargement des poids packed dans les probes, tous les reçus strictement identiques : 95 763 nœuds, 44 937 évaluations, 6 209 visites statiques, digest 10160237521005940201. SHA-256 6907696916095c4a419a93bfec9495f428e768d984c98eb855cd27290396e1ff. Q évite 20 598 générations complètes et allocations, indépendamment de AB ; total sur les deux lots 37 957 générations économisées pour 178 563 nœuds, zéro différence des décisions, PV et arrêts.

| Bras | Ratio CPU médian / E | Ratio CPU cumulé | Favorables |
|---|---:|---:|---:|
| ABE | 0,9782 | 1,0005 | 17/32 |
| EQ | 0,9738 | 1,0167 | 19/32 |
| ABEQ | 0,9791 | 1,0341 | 18/32 |

ABEQ/ABE : médiane 1,0013, cumulé 1,0336, 16/32 favorables. Deux cœurs : EQ/E total 1,0494 / 0,9836. Sur les deux lots Q/E ensemble, médiane 0,9654, total 0,9794 (−2,06 %), 40/64 favorables. Réduction structurelle certaine du travail de génération, temps global dépendant du lot et du cœur ; conserver comme candidat exact, ne pas annoncer un gain cumulé robuste.

**Prochaine piste Q2.** Dans la quiescence calme, si forcing_left≤0 et promo_left≤0, le parcours générique des coups calmes construit chaque position fille alors qu'aucune ne peut satisfaire is_sac ni is_promo ; la branche SAC sélective distincte reste à exécuter. Garde exacte : ne parcourir la boucle que si l'un des deux budgets est strictement positif. Avant extension plus ambitieuse, vérifier fréquence et parité, y compris si les deux budgets sont activés ; ensuite exploiter les prédicats d'existence de coup calme pour différer génération seulement si la liste n'est pas consommée et sans altérer terminalité/trace. Artefacts reuse_qsearch_holdout : sources, huit reçus, chronos JSON et logs. Aucun changement production.

## 23 décembre, 22 h 44 — Q2/Q3 : calcul des successeurs et listes différés, préservation exacte

**Q2 (enfants non explorés).** Si budgets forcing_left et promo_left sont nuls ou négatifs, la boucle générique du cas calme calcule des positions filles dont les deux prédicats sont faux ; on peut supprimer la boucle entière (et ses applications de coups). Si forcing_left≤0 mais promo_left>0, le prédicat de promotion dépend de la position mère et du coup, donc peut être calculé avant de construire la fille, qui n'est créée que si le prédicat est vrai. Lorsque forcing_left>0, garder le calcul de la fille et le test de capture. La branche SAC sélective séparée, la menace, les traces et les budgets ne changent pas.

16 racines légales nouvelles (8 avec dames), seeds 32099, 57809, 81203, 99733 ; aucune intersection avec les sept lots antérieurs. h8, cap8 000, TT4 Mio, un thread, CURRICULUM, E+Q témoin vs E+Q+Q2 ; quatre répétitions, quatre cohortes, deux cœurs. Parité stricte 97 253 nœuds, 44 144 évaluations, 6 040 visites statiques, digest 6873824198104862737, score, coup, PV, budget, compteurs de quiescence, terminal, TT, coups recherchés et cutoffs. SHA-256 3b1a63c202418e607de3ecb7809214da2c90449b5c44a30b7b7343f4560a0eab. Q1 réutilise 20 661 listes ; Q2 évite 66 043 constructions de filles (6 212 boucles supprimées), nombres identiques sur les deux cœurs. CPU cumulé Q2/Q = 0,9584 (−4,16 %), médiane 1,0085, 15/32 favorables ; deux cœurs 0,9205 / 1,0032. Gain temporel incertain.

**Q3 (existence de coup calme).** Si aucune prise n'existe, une liste de coups calmes est non vide ssi le masque des destinations de pions en avant OU l'ensemble des voisins diagonaux des dames rencontre l'ensemble des cases libres. Preuve : chaque déplacement calme d'une dame a un premier pas diagonal libre ; réciproquement ce pas seul est déjà un mouvement légal. Pour les pions les décalages de bitboard dans les deux directions avant sont exactement les destinations légales. Le prédicat s'écrit ((shift_av1(M) ∪ shift_av2(M) ∪ reach_all_dirs(K)) ∩ E)≠∅. La prise majoritaire reste prioritaire grâce au test has_any_capture. Vérifié sur 32 000 états (16 000 marches légales et 16 000 synthétiques, seeds 41863/79087) : 17 302 avec capture, 14 524 calmes, 174 terminaux, zéro divergence par rapport au générateur complet.

Dans la quiescence, ne différer la liste que si aucune liste héritée de Q, aucune trace, forcing/promo≤0, menace inactive ou hors limite de ply. Vérifier absence de capture et existence de coup calme ; sinon générer normalement (terminalité/majorité conservées). En cas positif, le code calme peut évaluer et éventuellement appeler scan_add_sacs sans consommer la liste. Q2 garantit que la boucle générique n'est pas parcourue. À mêmes 16 racines en contrôle ciblé E+Q+Q2 vs E+Q+Q2+Q3 : 15 688 listes et allocations supplémentaires évitées sur 30 647 tests ; Q1+Q3 total 36 349 listes évitées. Q3 est exact sur les 97 253 nœuds mêmes et compteurs ; CPU cumulé ratio 0,9856, médiane 0,9833, 17/32 favorables ; par cœur 0,9608/1,0174. Ne pas additionner pourcentages temporels ni recompter les 21 497 enfants évités via les listes non produites (compteur Q2 apparent 44 546 chez Q3).

Tests d'options indépendants sur 8 racines chacun h6/cap2 000, même ensemble de positions entre bras : promo_depth=2 et forcing=0, 14 306 nœuds/6 298 évaluations, Q2 évite 20 459 filles, Q3 1 018 listes ; promo=2 et forcing=1, 14 518 nœuds/6 739 évaluations, Q2 évite 21 584 filles, Q3 873 listes. Les reçus étendus sont identiques pour les trois bras SHA-256 respectifs 5587049bc28c77e06ee30a3906e7f398c63add4ba5beeaf8aa3ad17b56b7e299 et bd5f836c65509c92d67579763c58b509f80a64fc151e61d692799ed11a158123. Pas de test spécifique de trace active ; Q3 la désactive explicitement, vérification à compléter. Le coût net mérite réplication sur nouvelles racines et compilation non instrumentée.

Artefacts : qsearch_unused (search_q2.cpp, probe.cpp, compare.py, reçus et chronos) et qsearch_unused/lazy_qsearch (search_q3.cpp, check_quiet.cpp et logs). Aucun changement production/distant. Prochain : isoler le coût de Q3 et tester Q+Q2+Q3 contre témoin original avec A+B, sur seeds nouvelles ; démontrer le prédicat d'origine de prise par pion pour réduire les appels DFS improductifs.

## 23 décembre, 22 h 47 — Cumul Q1–Q3 sans instrumentation et masque exact des origines de prise (F)

16 racines légales inédites dont 8 avec dames, seeds 21799, 69109, 84979, 95393, disjointes des huit lots précédents. h8/cap8 000, TT4 Mio, un thread et CURRICULUM. Quatre bras témoin, AB, Q (Q1+Q2+Q3 réunis, sans compteurs), ABQ ; générateur original commun, sans E. Quatre répétitions, quatre cohortes, deux cœurs, ordre de Williams. Parité stricte sur 80 802 nœuds, 38 400 évaluations, 6 860 visites statiques, digest 14612412180302293367 ; reçus étendus identiques, SHA-256 02462fa9fb65adc6160d19e53c97125f4af00a33e6bde6669b741470ad8efddc.

| Bras | Ratio CPU médian / témoin | Ratio CPU cumulé | Favorables |
|---|---:|---:|---:|
| AB | 1,1128 | 1,0339 | 14/32 |
| Q1–Q3 | 1,0363 | 0,9772 | 15/32 |
| ABQ | 0,9960 | 0,9880 | 16/32 |

ABQ/AB : ratio médian 0,8929, cumulé 0,9556, 24/32 favorables ; deux cœurs ABQ/témoin 1,0579 / 0,9176. Pas de gain global robuste. Maintenir Q1–Q3 : réduction structurelle prouvée, effet réel variable. Contrôle de trace active supplémentaire : 32 racines de marches légales, deux seeds 46349/51797, h1/cap2 000, chaque racine en mode par défaut puis forcing=1/promo=2 (64 recherches, historique externe non fourni). Tous les champs DepthOneMoveTrace et LeafEvalTrace sérialisés ; 2 994 nœuds, 620 traces de coups et 1 307 feuilles identiques, digest SHA-256 0309fb00b5e4db7445be84fefcc3232709fc048d507baa18342b790c99ebd8a1. La garde trace de Q3 préserve le calcul complet nécessaire à la trace.

**Théorème F : prédicat exact de départ d'une prise de pion.** Notons S_d le décalage d'une case dans la diagonale d, E les vides, A les adversaires, M les pions du trait. Pour un départ s, une prise initiale dans d exige une case adverse s+d et une case vide s+2d. En remontant depuis le vide, l'ensemble des départs valides est M∩⋃_d S_{−d}(A∩S_{−d}(E)). Les décalages masqués aux bords garantissent les deux adjacences. Contrairement au préfiltre de simple proximité de l'adversaire, le masque ne contient aucun départ sans prise possible. Supprimer ces départs ne peut émettre ni supprimer une rafle : au premier appel DFS, captured_count=0 et aucun prolongement implique aucune émission. On conserve l'énumération ascendante des origines restantes et l'ordre des directions ; majorité, promotion, captures multiples et obstacles demeurent inchangés.

Contrôle sur deux nouvelles marches légales de 8 000 positions (seeds 28859/74363) et deux cohortes synthétiques de 8 000 positions. Égalité du masque avec le test naïf par pion/direction/voisin, et égalité exacte des 194 037 coups générés (nombre, contenu, ordre). Marches légales : 10 479 origines candidates par proximité → 4 906 réellement capturantes, −53,18 % d'appels initiaux DFS pion ; 3 301 recherches de prise entièrement inutiles évitées sur positions sans dame au trait. Synthétiques : 39 327 → 20 506, −47,86 %. Microbenchmark générateur complet 12 répétitions alternées × 6 parcours, deux cœurs : légales ratio CPU médian 0,8120 / 0,8597 (−18,80 / −14,03 %), total 0,8918 / 0,9006 ; 9/12 et 8/12 favorables. Synthétiques médiane 0,9915 / 0,9223, cumulé 0,9244 / 0,9263. Gain isolé prometteur, reste à mesurer en recherche complète.

Artefacts qsearch_cumulative (quatre bras, résultats et trace.cpp) et movegen_f (f.cpp, bench.cpp, logs). Aucun changement production. Priorité : test F dans recherche réelle (témoin, F, Q1–Q3 et cumul F+Q) ; réduire ensuite les départs de dame sans prise par prédicat géométrique si coût net justifié.

## 23 décembre, 22 h 49 — F+Q dans la recherche réelle

16 racines légales inédites (8 avec dames), seeds 38083, 65713, 80677, 97501, aucune intersection avec les neuf lots antérieurs. h8/cap8 000, TT4 Mio, un thread et CURRICULUM. Quatre bras sans instrumentation : référence, F (origines exactes des prises de pion), Q (Q1–Q3), FQ ; aucun AB/E. Ordre de Williams, quatre répétitions, quatre cohortes, deux cœurs. Parité stricte sur 113 796 nœuds, 52 408 évaluations, 6 521 visites statiques, digest 365158118867650200. Reçus étendus identiques (score, PV, décisions, depth, arrêt, compteurs de quiescence, coups, terminaux, TT/cutoffs), SHA-256 fdc5c32c85c870a0ef222855d4ab69c8074d5ec79e88d67cb92f3c9375cc80ae.

| Bras | Ratio CPU médian / témoin | Ratio CPU cumulé | Favorables |
|---|---:|---:|---:|
| F | 0,9556 | 0,9656 | 19/32 |
| Q1–Q3 | 0,9178 | 0,9004 | 24/32 |
| FQ | 0,9074 | 0,9025 | 23/32 |

FQ/Q : médiane 0,9841, total 1,0024, 17/32 favorables. Deux cœurs : Q/témoin 0,8378 / 0,9839 ; FQ/témoin 0,8469 / 0,9767. Le candidat Q1–Q3 non instrumenté sur les deux lots disjoints (194 598 nœuds/bras, 32 racines) a désormais un ratio CPU médian de 0,9544 et total 0,9395 (−6,05 %), 39/64 paires favorables. FQ est favorable ici, mais son apport marginal sur Q n'est pas établi. Conserver F exact et Q ; ne pas additionner les gains, ni déclarer robustesse inter-machine/profondeur sans nouveau contrôle. 

Artefacts : movegen_f_search, run_factorial.py, huit reçus, probes et times.json. Aucun changement production. Prochaine direction : profil de tailles de listes et coût des allocations, petite capacité de liste inline avec repli sans troncature (préserver ordre et cas pathologiques) ; en parallèle, utiliser masque inverse exact des origines de rafle de dames quand adversaires rares.

## 23 décembre, 22 h 55 — Réutilisation des buffers de coups (P)

Profil sur 16 racines qsearch_cumulative : 80 802 nœuds, mêmes reçus. Sur 75 849 générations témoin / 46 368 avec Q, tailles maximales (avant effacements de rafles plus courtes) ≤8 pour 51,61/59,34 %, ≤12 pour 75,38/78,57 %, ≤16 pour 90,51/90,99 %, ≤24 pour 99,57/99,67 %, ≤32 pour 100 %. Maximum observé 30, pas une borne du jeu. Prototype inline 16/24 (296/424 octets) avec repli vectoriel, 32 000 positions (seeds 64217/90787, marches légales et synthétiques), 195 259 coups exactement identiques, 20 000 opérations contrôlées de copie/clear/push et listes jusqu'à 58 coups. Microbenchmark génération avec nouvelle liste : ratio cumulé inline16 sur marches 0,9186/0,9784, inline24 0,9296/1,0981, médianes variables. Pas de gain robuste, ne pas intégrer.

**Lemme de durée de vie.** Pour des listes mutables dont les intervalles de vie sont emboîtés, une pile de buffers stables de taille D (nombre maximum de listes actives) suffit à simuler N constructions indépendantes, mêmes séquences et ordre. À l'acquisition effacer le buffer ; listes actives distinctes ; rendre à la sortie, jamais relire une liste inactive. Par induction sur acquisitions/libérations, contenu et ordre préservés. D n'est pas nécessairement le ply : reentry et razoring peuvent réutiliser le même ply, SAC garde plusieurs listes. Pool local par Searcher, unique_ptr dans vecteur (références stables), RAII LIFO, capacité vectorielle inchangée, pas de troncature. Le pointeur de Q1 vers liste mère reste valide durant quiescence. Root/PV et sites hors pool inchangés.

P : negamax, génération locale de quiescence et liste SAC. 50 201 acquisitions pour **174 buffers créés**, max 14 simultanément (99,65 % de créations de buffers évitées dans ces sites ; hors allocations d'objets/pool/rebonds de capacité et autres sites). Parité stricte 80 802 nœuds, 38 400 évaluations, 6 860 visites statiques, même score, PV et compteurs, SHA-256 02462fa9fb65adc6160d19e53c97125f4af00a33e6bde6669b741470ad8efddc. Test P+Q vs Q sans compteur par acquisition (total/max à destruction seulement), 32 paires alternées sur deux cœurs : CPU médiane ratio 0,9820, cumulé 0,9293 (−7,07 %), 19/32 favorables, par cœur 0,9132 / 0,9489. Trace h1 riche (64 recherches, 2 994 nœuds, 620 traces de coups, 1 307 feuilles) byte-identique à témoin et Q. Assertions LIFO/absence de liste active à destruction passées. À répliquer sur racines inédites avant cumul A+B/F.

Artefacts : move_list_profile, move_list_inline, move_list_pool (sources, compteurs, reçus, chronos, trace). Aucun changement moteur de production. Prochaine priorité : contrôle factoriel Q/P sans instrumentation sur nouveau lot, puis interaction F et AB.

## 23 décembre, 23 h 04 — P/Q : réplication indépendante sans instrumentation

16 racines légales nouvelles (8 avec dames), seeds 14767, 38219, 72553, 89387, aucune intersection avec les dix lots précédents. h8/cap8 000, TT4 Mio, un thread et CURRICULUM. Quatre bras témoin, P seul, Q1–Q3 seuls, PQ (pool et quiescence). Générateur original commun, sans F/E/AB. Ordre de Williams, quatre répétitions, quatre cohortes, deux cœurs. Tous les reçus étendus identiques : 91 480 nœuds, 41 657 évaluations, 5 315 visites statiques, digest 14436465992440644071 ; SHA-256 097a97c063eec2fa6c5448bc9c4801b4827ae72021e3c0e9c50e4ecac4303c18.

| Bras | Ratio CPU médian / témoin | Ratio CPU cumulé | Favorables |
|---|---:|---:|---:|
| P | 0,9142 | 0,9009 | 20/32 |
| Q1–Q3 | 0,9091 | 0,9154 | 21/32 |
| PQ | 0,9106 | 0,9300 | 23/32 |

P seul : ratios cumulés par cœur 0,9132 / 0,8874 ; PQ 0,9191 / 0,9420. PQ/Q médiane 0,9541, cumulé 1,0160 (18/32 favorables). Sur deux lots, P marginal par rapport à Q : médiane 0,9723, cumulé 0,9686 (−3,14 %), 37/64 favorables. P reproduit un gain mesurable contre témoin et préserve exactement les décisions ; l'apport marginal sur Q varie. Garder P et Q, ni addition ni robustesse inter-machine revendiquée.

**Prochain théorème R (tri dégénéré).** Jass ordonne les coups par tri de sélection strictement décroissant (comparateur >). Pour une liste de prises uniques (générateur majoritaire déduplique Move), order_score vaut zéro partout, sauf éventuellement l'unique coup de la TT (score 1 000 000). Si absent, le tri est l'identité ; si présent à l'indice j, le seul échange du tri est entre les indices 0 et j, puis tous les scores restants sont égaux. Le remplacement par un scan + swap (pas un déplacement stable qui changerait l'ordre des égalités) est exact. Liste de taille ≤1 : identité quel que soit le score. Cette réduction de complexité O(n²)→O(n) ne s'applique pas aux listes de coups calmes de scores arbitraires. Vérifier la parité ordre sur cas synthétiques et recherche réelle, mesurer la fréquence réelle des listes concernées, puis envisager l'évitement de la mise à zéro du tableau temporaire de 256 scores (chaque case lue est préalablement affectée ; cas de dépassement dynamique inchangé).

Artefacts : move_list_pool_holdout, deux variantes et probes, run_factorial.py, reçus et chronos. Aucun changement production/distant.

## 23 décembre, 23 h 06 — R : tri exact des listes de prises

Test synthétique exhaustif des n=0..128 et de chaque emplacement TT éventuel, complété par n=257/512/1024 : 8 400 cas, 37 514 080 comparaisons du tri de sélection de référence, aucune différence d'ordre avec un scan puis échange unique. R1 : retour sur taille ≤1 et, sur une liste de prises uniques, swap de l'unique coup TT vers l'indice 0 si présent. R2 : ne pas initialiser à zéro le tableau de 256 scores, car tous les indices lus ont été écrits par order_score (repli vectoriel conservé au-delà de 256).

16 racines légales inédites (8 avec dames), seeds 17657, 39679, 62189, 86959, aucune intersection avec les onze lots précédents. h8/cap8 000, TT4 Mio, un thread et CURRICULUM. PQ commun aux quatre bras (PQ, PQ+R1, PQ+R2, PQ+R1R2). Générateur original, sans F/E/AB. Ordre de Williams, quatre répétitions, quatre cohortes, deux cœurs. Parité stricte sur 100 548 nœuds, 46 183 évaluations, 5 367 visites statiques, digest 5692853371612860168, reçus étendus SHA-256 f80eea1069fdbf0a75b6b24591f6c84766b88032b41dab4e76f7535e15457ca8. Profil séparé : 16 848 appels order_moves, 3 687 listes ≤1, 943 listes de prises ≥2. 4 630 tris complets évités (27,48 %), 2 384 comparaisons de sélection supprimées dans les prises ; en compensation 352 tests d'identité du coup TT. Le profil conserve les mêmes reçus.

| Bras | Ratio CPU médian / PQ | Ratio CPU cumulé | Favorables |
|---|---:|---:|---:|
| R1 | 1,0879 | 1,0835 | 11/32 |
| R2 | 1,0149 | 1,0196 | 14/32 |
| R1R2 | 0,9635 | 0,9551 | 19/32 |

R1R2/PQ, par cœur 1,0582 / 0,8555. Gain cumulé 4,49 % sur ce lot, instable ; variantes isolées non favorables. Conserver exactitude et candidat R1R2, pas de gain robuste. Artefacts order_r (source conditionnelle et profil, probes, huit reçus, chronos JSON). Aucun changement production.

**Extension théorique L : tri paresseux à scores figés.** Le tri de sélection de Jass construit un ordre par échanges successifs. Les k premiers échanges seulement produisent rigoureusement le même préfixe de k coups que le tri intégral. Pour un alpha-bêta coupant après k éléments, la suite n'a pas besoin d'être triée, si tous les scores sont évalués et figés AVANT la première descente (history et killers peuvent être modifiés par les enfants ; recalculer au moment de lire casserait la parité). On conserve les scores des suffixes entre échanges. Coût des comparaisons pour préfixe k : k(2n−k−1)/2 vs n(n−1)/2. Le gain est nul si tous les coups sont consommés. Dans Jass, singular, probcut et multicut lisent la liste avant la boucle principale : garde initiale conservatrice, repli sur tri complet dès qu'une telle branche pourrait être active. Captures via R1, >capacité fixe via tri complet, pas de troncature. Trier premier élément avant best_move, puis un élément au début de chaque itération (y compris les coups ignorés par LMP). Tester la fréquence des coupures et la consommation effective du suffixe, et comparer avec/parité sans élagage supplémentaire.
