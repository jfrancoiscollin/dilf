# Journal expérimental MTDP — 23–24 décembre 2026

Compilation des notes scientifiques de la session ; résultats historiques, non déployés et à interpréter sous les hypothèses indiquées. Les résultats isolés ou négatifs sont conservés. Les références aux opérations de connexion et aux chemins de stockage privé sont omises.

## 23 décembre, 23 h 09 — L : préfixe du tri à la demande

Contrôle synthétique 17 108 cas (exhaustif n≤6, scores trivalents, chaque longueur de préfixe ; plus 10 000 cas aléatoires de tailles jusqu'à 80 scores avec égalités), 8 818 757 comparaisons de préfixe, zéro divergence vs tri complet. Les scores doivent être figés avant les explorations ; si l'historique change [5,4,0] en [5,4,6] après le premier coup, un recalcul choisirait le troisième plutôt que le deuxième, donc ne serait pas équivalent.

Candidat L : pour listes calmes de 2 à 48 coups, sans singular/probcut/multicut potentiellement actifs (gardes du code avant tri), calculer une fois les scores dans tableau de 48, sélectionner le premier avant best_move, puis chaque suivant au début de l'itération (même en cas de LMP). Repli sur tri R1R2 complet sinon ; aucun élagage ajouté. Nouveau lot 16 racines légales (8 dames), seeds 29387, 53987, 76729, 98389, disjoint des douze lots antérieurs. h8/cap8 000, TT4 Mio, un thread et CURRICULUM ; PQR1R2 témoin vs PQR1R2+L, 32 paires alternées (quatre répétitions, quatre cohortes et deux cœurs). Parité stricte sur 100 366 nœuds, 45 647 évaluations, 2 378 visites statiques, digest 17481583685636269526, SHA-256 25f6f1953cc7ff9f13376cdc8012bfde8a90e2a31329ee05a5e61e9b61181044. CPU médiane ratio 0,9855, cumulé 0,9849 (−1,51 %), 16/32 favorables ; deux cœurs 0,9929 / 0,9749. Profil distinct confirme 17 071 appels de tri, 11 773 éligibles, 814 689 comparaisons attendues du tri intégral de ces listes, 406 104 effectuées, 408 585 économisées (50,15 %). Économie structurelle exacte, gain temporel modeste et à répliquer.

Contrôles h6/cap2 000, huit racines : promo=2 13 847 nœuds ; promo=2/forcing=1 14 843 ; mêmes extensions avec singular, probcut et multicut seuil 2 : 15 363. Tous reçus étendus identiques entre bras, SHA respectifs f94d9c2676c865d68cd34031d540c16b2748d5c4198cdde9a1d61dd435ddb8f4, 4b3de9c7f5d2c02b555a67ae6900187107f3db89b1dedc2eec092ea7cf6cbc6e, 4eddaa0a74a1722e6a5d84f9f8f81b75017855a529389e899ae4872fcaa68122. Artefacts order_lazy, sources, profils, reçus et chronos. Aucun changement production.

**Nouvelle identité géométrique à tester (K).** En évaluation, king_slide_mobility compte les fronts atteignables par étape/direction, tandis que king_reach recalcule les mêmes rayons pour la mobilité sûre/interdite. Déplacement diagonal fixé et distance fixée sont injectifs, donc le comptage des fronts par distance est exactement le nombre total de déplacements par dame (recouvrements à distances différentes comptés séparément). Pour une dame, les quatre rayons ouverts sont disjoints : sa portée se partage entre cases attaquées et non attaquées. En configuration SCAN_EXACT_EVAL, mobilité totale des dames = safe+denied (sommes par dame). En mode union standard, calculer une seule fois les portées par dame, cumuler leurs cardinaux pour mobilité et leur union pour safe/denied ; ne jamais remplacer somme par union lorsque plusieurs dames atteignent la même case. Utiliser masques de rayons et obstacles déjà vérifiés, contrôler chaque extra et score exact sur configurations diagnostique et standard avant tout test moteur.

## 23 décembre, 23 h 11 — Premier test du cumul intégral 

Les optimisations exactes même modestes sont conservées et testées ensemble plutôt que d'additionner leurs pourcentages. Quatre bras : témoin original, PQ (pool et trois optimisations de quiescence), ALL = A+B+C+E_capture+F+P+Q1–Q3+R1R2+L, ALL+bulk = ALL avec transition directe bitboards/Zobrist, candidate exacte précédemment sans gain isolé. C et E partagent la table de rayons, F préfiltre les origines. Les variantes isolées rejetées (cache des préfixes, E_quiet, inline, quantification approximative) ne sont pas incluses. K pas encore testé.

16 racines légales inédites dont 8 avec dames, seeds 19079, 43261, 68371, 90281, aucune intersection avec les treize lots précédents. h8/cap8 000, TT4 Mio, un thread et CURRICULUM authentifié. 4 répétitions × 4 cohortes × 2 cœurs ; Williams. Reçus étendus identiques dans chacun des quatre bras et répétitions : 95 688 nœuds, 42 518 évaluations, 5 296 visites statiques, digest 15083110957348438965, SHA-256 17c56c5f5fa18be405684fd40f390d6ec1b4bbce10667002e3001636186063f1. Exactitude du score, PV, décisions, profondeur, arrêt, compteurs de quiescence, coups, terminaux, TT/cutoffs.

| Bras | Ratio CPU médian / témoin | Ratio CPU cumulé | Favorables |
|---|---:|---:|---:|
| PQ | 0,9363 | 0,9366 | 23/32 |
| ALL | 0,8838 | 0,8846 | 24/32 |
| ALL+bulk | 0,8404 | 0,8247 | 28/32 |

ALL+bulk économise **17,53 % du temps CPU** (≈1,21× débit à travail constant). Ratio cumulé par cœur : 0,8492 / 0,7942, positif sur les deux ; ALL 0,9127 / 0,8495. ALL+bulk/ALL médiane 0,9028, cumulé 0,9323, 21/32 favorables ; l'optimisation bulk qui n'était pas probante isolément apporte ici un gain synergique plausible, à répliquer. ALL/PQ cumulé 0,9445 (médiane 1,0046, 16/32), ALL+bulk/PQ cumulé 0,8805 (médiane 0,8664, 26/32). Résultat notable, mais lot unique, performance sur autre profondeur/machine non établie. Pas de changement en production. Prochain : réplication indépendante des quatre bras ou test à profondeur plus élevée après autorisation appropriée ; contrôler configurations de recherche, traces et poids avant intégration. L'amélioration cumulative observée valide l'intérêt de garder les petits candidats exacts, pas leur additivité automatique.

Artefacts : cumulative_all (movegen_all.cpp, probes, source recherche provenant de order_lazy, position_bulk de after_bulk, run_factorial.py, huit reçus et chronos).

## 23 décembre, 23 h 12 — Cumul intégral : réplication indépendante positive

Nouvelles seeds 21841, 51827, 72647, 94891, 16 racines légales (8 avec dames), aucune intersection avec les quatorze lots antérieurs. Même protocole et quatre binaires que le lot 23 h 11, probes reconstruits uniquement avec seeds différentes (h8/cap8 000, TT4 Mio, un thread, CURRICULUM, 32 comparaisons Williams sur deux cœurs). Reçus étendus identiques : 107 083 nœuds, 48 106 évaluations, 5 241 visites statiques, digest 3039487855341722055 ; SHA-256 daacd4f3d4faa01c414f065fbfe4cf16431c531007bdbc270f65e15a8ef2056c.

| Bras | Ratio CPU médian / original | Ratio CPU cumulé | Favorables |
|---|---:|---:|---:|
| PQ | 0,9916 | 0,9721 | 17/32 |
| ALL | 0,8745 | 0,9030 | 24/32 |
| ALL+bulk | 0,8827 | 0,9208 | 20/32 |

ALL et ALL+bulk accélèrent sur chacun des deux cœurs ; ALL/témoin 0,9382 / 0,8597 ; ALL+bulk 0,9274 / 0,9127. Bulk marginal moins bon sur ce lot (ALL+bulk/ALL cumulé 1,0197, médiane 1,0752, 14/32 favorables). Ensemble des deux lots indépendants :

| Bras | CPU médian | CPU cumulé | Mesures favorables |
|---|---:|---:|---:|
| PQ | 0,9512 | 0,9541 | 40/64 |
| ALL | 0,8816 | 0,8937 | 48/64 |
| ALL+bulk | 0,8481 | 0,8720 | 48/64 |

**ALL économise 10,63 % du temps CPU et ALL+bulk 12,80 %** au total sur 32 racines/202 771 nœuds par bras et 90 624 évaluations, décisions, scores, PV, arrêts et compteurs strictement identiques. Les deux candidats sont positifs sur deux lots et deux cœurs de la même machine ; pas encore un résultat inter-machine/profondeur. Bulk marginal cumulé ratio 0,9758, médiane 0,9732, 35/64 favorables ; conserver les deux variantes intégrales, ne pas annoncer un apport robuste de bulk séparément.

Artefacts : cumulative_all_holdout, mêmes objets que cumulative_all, nouvelles probes et seeds, reçus et chronos. Prochaine priorité : contrôle plus profond avec budget explicitement approuvé, ou réplication légère dans autres configurations d'évaluation. Vérifier le gain temps réel à qualité égale avant intégration ; pas de modification production. K (mobilité commune rayons de dames) reste piste théorique ouverte.

## 23 décembre, 23 h 14 — Validation en profondeur 10, cumul exact, gain 21 %

Contrôle planifié, limité à 32 racines inédites, profondeur 10, plafond exact 32 000 nœuds/racine/bras, local sans modification production. Seeds 14251, 46679, 78857, 92959 : quatre cohortes de huit, 16 avec dames, aucune intersection avec les quinze lots précédents. TT4 Mio, un thread et CURRICULUM. Les quatre mêmes binaires (original, PQ, ALL, ALL+bulk) ; seul probe adapté au budget plus profond. Quatre répétitions, deux cœurs, ordre de Williams ; parité exacte de chaque répétition.

**634 265 nœuds, 288 044 évaluations**, 15 459 visites statiques, digest 16020187198602527284. 20 racines achevées à h10, 8 à h9, 4 à h8 ; plafonds et arrêts identiques. Reçus étendus identiques (score, meilleur coup, PV, compteurs de quiescence, coups recherchés, terminal, TT, cutoffs, profondeur/arrêt) SHA-256 1ba9bd40ee42d47488e1441662f4c4c5ec2b7df4e9a250bfa7db01151bccfe29.

| Bras | Ratio CPU médian / original | Ratio CPU cumulé | Ratio wall cumulé | Favorables |
|---|---:|---:|---:|---:|
| PQ | 0,8834 | 0,8744 | 0,8724 | 25/32 |
| ALL | 0,8063 | 0,7898 | 0,7824 | 28/32 |
| ALL+bulk | 0,7978 | 0,7928 | 0,7867 | 28/32 |

ALL : **−21,02 % CPU cumulé, −21,76 % wall** (≈1,27× débit à travail constant), ratios CPU par cœur 0,7787 / 0,8031. ALL+bulk −20,72 % CPU, −21,33 % wall, par cœur 0,7902 / 0,7960. ALL/PQ cumulé 0,9032, médiane 0,9182, 26/32 favorables ; bulk marginal ALL+bulk/ALL cumulé 1,0039, médiane 0,9847 et 17/32 favorables. À ce budget, préférer ALL comme candidate la plus simple et la plus rapide en cumulé ; conserver ALL+bulk pour analyse ultérieure, son effet reste variable. Sur les trois lots cumulatifs, 64 racines et 837 036 nœuds par bras sans divergence (profondeurs 8/10). Le gain global est reproductible selon le budget et les cœurs sur cette machine. Ni test inter-machine, ni Elo ou gain à temps fixe directement mesuré ; pas d'intégration production à ce jour.

Artefacts : cumulative_all_deep, huit reçus, probes et scripts, chronos JSON. La prochaine étape est un contrôle des variantes/configurations d'évaluation et du fonctionnement à temps fixe (qualité réelle), puis préparation d'une branche expérimentale après validation. En parallèle, la piste K de factorisation des rayons de mobilité reste à explorer.

## 23 décembre, 23 h 17 — À temps de réflexion égal : plus de nœuds et de profondeur

Contrôle léger à temps fixe, indépendant du benchmark à budget de nœuds. 16 racines du lot profond (premières quatre de chacune des quatre cohortes, 8 avec dames, sélection identique pour chaque bras). Original, ALL et ALL+bulk, mêmes poids CURRICULUM, TT4 Mio neuve par recherche, un thread, profondeur maximale 10, plafond de sécurité 16 000 nœuds. Trois répétitions par cœur sur deux cœurs, 96 mesures par bras, ordre des trois bras contrebalancé (six permutations), ordre des racines pseudo-aléatoire partagé. Toutes les décisions retournées sont des coups légaux. Comparaison indicative au coup de référence à budget profond précédemment calculé ; ce n'est pas une vérité terrain/Elo.

Premier budget 12 ms : plafond de nœuds souvent atteint (49/96 original, 61 ALL, 62 ALL+bulk), donc mesurer le débit mais ne pas en déduire un gain de profondeur à temps égal. Nœuds totaux 1 155 771 / 1 224 062 / 1 222 433, temps moyen observé 7,015 / 5,278 / 5,840 ms ; dépassement ponctuel du budget (polling/ordonnancement), dont un outlier 45,67 ms avec bulk. Référence profonde : 82/84/83 coups sur 96 identiques.

Deuxième budget nominal 4 ms (plafond rarement atteint, respectivement 0/2/4). Protocole identique ; temps observé proche entre bras original et ALL+bulk, ALL est encore plus bref.

| Bras | Total nœuds | Temps moyen observé (ms) | Profondeur moyenne achevée | Débit agrégé nœuds/s |
|---|---:|---:|---:|---:|
| Original | 620 301 | 3,511 | 7,115 | 1 840 204 |
| ALL | 750 119 | 3,226 | 7,490 | 2 422 164 |
| ALL+bulk | 835 312 | 3,546 | 7,750 | 2 453 590 |

ALL+bulk +34,66 % de nœuds avec +1,0 % de temps réel moyen ; débit +33,33 %. ALL +20,93 % de nœuds avec −8,13 % de temps moyen, débit +31,62 %. Profondeur supérieure/égale/inférieure sur 96 mesures : ALL 37/45/14 ; ALL+bulk 43/42/11. Coup de référence profond concordant 78 / 81 / 79 sur 96 ; profondeur 10 achevée 16 / 17 / 19 fois. Les gains sont visibles sur chaque cœur. Temps courts et polling (maxima observés 8,51/6,55/6,91 ms) rendent les écarts de temps variables ; les mesures ne constituent ni un match ni une preuve de gain Elo. Le résultat confirme cependant le bénéfice attendu en débit et profondeur à budget de réflexion comparable.

Artefacts : cumulative_time et cumulative_time4 (probes, run_time.py, temps JSON/lignes de reçus). Les nœuds et la décision peuvent diverger en temps réel, contrairement aux contrôles à budget exact. Prochaine priorité : contrôle complémentaire à temps de réflexion réaliste (plus lourd, autorisation spécifique), comparaison de qualité contre référence plus forte ou partie appariée, et poursuite théorique K sans modifier production.

## 23 décembre, 23 h 20 — K : factorisation des zones de mobilité des dames

Pour une dame s, portée R(s) = union des quatre segments diagonaux libres avant le premier obstacle. À direction et distance fixées, le décalage d'un ensemble de dames est injectif (les positions distinctes restent distinctes), donc le comptage des fronts par étape/direction correspond exactement à Σ_s |R(s)|. Pour une dame, les rayons sont disjoints et chaque case est sûre ou interdite selon le masque adverse : |R|=|R∖A|+|R∩A|. En mode Scan exact, sommer safe/denied par dame ; en mode standard, conserver la somme de |R(s)| pour mobilité générale et utiliser l'union ∪_s R(s) pour safe/denied, sans confondre multiplicité et union. La portée est calculée une seule fois par dame, soit par fronts (K1), soit par segments géométriques avant obstacle (K2). Les mobilités pions sont les deux décalages avant intersectés avec cases vides ; en absence de dame ne pas appeler les boucles de mobilité des dames.

Vérification de toutes les caractéristiques float bit à bit : 36 000 positions en chacun des modes exact et standard, seeds 63521/84719, deux cohortes de 6 000 marches légales générales, deux 6 000 synthétiques, deux 6 000 marches légales filtrées sur présence de dame ; nombreuses configurations multidames. Zéro divergence K1 et K2. Microbenchmark du calcul intégral des extras, 12 répétitions alternées sur deux cœurs et 5 parcours. K2 sur positions légales avec dames : CPU médiane ratio 0,3513/0,4097 (−64,9/−59,0 %) mode exact ; 0,3294/0,3657 en mode standard. Synthétiques exact 0,5481/0,5097, standard 0,7641/0,7126 ; général légal exact 0,6623/0,6148. K1 est parfois plus lent en synthétique standard, privilégier K2. Test isolé ne préjuge pas du moteur.

Contrôle K2 dans le moteur (témoin, K2 seul, ALL, ALL+K2 ; mêmes flags Scan exact, CURRICULUM) sur 16 racines légales inédites dont 8 dames, seeds 15997, 47351, 71143, 89611, aucune intersection avec les seize lots précédents. h8/cap8 000, TT4 Mio, un thread, 32 paires Williams deux cœurs. Parité stricte pour 92 964 nœuds, 41 760 évaluations, 5 415 visites statiques, digest 687535329854288505, SHA-256 21d9122c8b46a9c7362b86c15db1926e30bcb5d9121cc61d07a4e239dee20692.

| Bras | Ratio CPU médian / original | Ratio CPU cumulé | Favorables |
|---|---:|---:|---:|
| K2 | 0,9743 | 0,9981 | 19/32 |
| ALL | 0,8376 | 0,9055 | 28/32 |
| ALL+K2 | 0,9288 | 0,9323 | 21/32 |

ALL+K2/ALL : médiane 1,0700, cumulé 1,0295, 12/32 favorables. K2 isolé ne franchit pas le garde de temps global ; conserver comme optimisation exacte non intégrée à ALL pour l'instant, sans extrapolation. ALL seul conserve un gain de 9,45 % sur ce quatrième lot cumulatif. Artefacts king_mobility_k (extras, microbench et logs des deux modes), king_mobility_search (scan_eval_k_plain/packed, probes, reçus et chronos). Prochaine piste : distances minimales géométriques, pré-calcul des boules de Chebyshev puis intersection pour obtenir la distance exacte au plus proche adversaire, en évitant les boucles sur toutes les pièces ; tester fréquence et coût.

## 23 décembre, 23 h 34 — Distance minimale exacte D_K

Soit D(s,t)=max(|r_s−r_t|,|c_s−c_t|), et B(s,d)={t:D(s,t)≤d}. Le minimum sur T est le premier rayon d tel que B(s,d)∩T soit non vide ; les boules étant emboîtées, une dichotomie est exacte. T vide conserve la sentinelle 9. Table précalculée 50×10 masques, avec accès direct sur singleton, test des rayons 1 puis 2 (y compris distance 0), puis dichotomie. 2 500 couples exhaustifs et 80 000 cas (40 000 issus de parties jouées légalement, 40 000 synthétiques ; seeds 22817,76537) concordent. Temps CPU médian hybride/référence 0,5803/0,6107 sur positions légales ; 0,3242/0,3076 synthétiques. 36 000 positions par mode pour tous les extras, égalité bit à bit ; temps global des extras variable, pas de gain robuste en position légale.

Moteur, 16 nouvelles racines (8 avec dames), seeds 27139,58403,73133,98297, profondeur 8, cap 8 000 nœuds, quatre bras, quatre répétitions par cohorte sur chacun des deux cœurs. 101 237 nœuds, 47 489 évaluations, 5 687 visites statiques, empreinte 6235143105528409433 ; SHA-256 reçu f6f4643eca0a57ac9fad60f73e03dd1436c5091fc635d2a3eaf35d51fdeef66b. Temps CPU total vs original : D_K 1,00454 ; ALL 0,93079 ; ALL+D_K 0,87561. Effet marginal 0,94072 (−5,93 %), médiane 0,96766, 17/32 comparaisons favorables ; deux cœurs 0,95039/0,93457, médiane deuxième cœur >1. Conserver variante exacte candidate, ne pas annoncer un gain répliqué. Aucun changement de production. Prochain contrôle indépendant sur nouvelles racines.

**Contrôle indépendant 23 h 36.** Même protocole, 16 racines nouvelles, 8 avec dames, seeds 17417,46993,75853,91249. 99 173 nœuds, 46 342 évaluations, 2 515 visites statiques, empreinte 13510383343872640494, SHA-256 reçu 1fd713fc4095c5dfabd18089efa017d93978a27b3315a6fd4dc0f5e992d2f65c ; parité exacte des quatre bras. CPU total relatif : D_K 0,97686 ; ALL 0,85423 ; ALL+D_K 0,81866. Marginal 0,95837 (−4,16 %), médiane 0,96652, 19/32 favorables, cœurs 0,92905 et 0,98152. Deux lots réunis : 200 410 nœuds, 93 831 évaluations, 32 racines ; ALL 0,89215, ALL+D_K 0,84687 (−15,31 % CPU vs original), marginal 0,94925 (−5,08 %), médiane 0,96766, 36/64 favorables ; deux cœurs 0,93940/0,95620. Retenir ALL+D_K comme candidat cumulatif testé, sans extrapolation au lot profond précédent ni à l'Elo. Production intacte.

## 23 décembre, 23 h 39 — Tournoi Elo préproduction approuvé et lancé

Témoin original contre ALL+D_K, mêmes poids CURRICULUM (SHA-256 319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1), même paramétrage, TT 16 Mio par moteur conservée entre coups et vidée entre parties, sans livre, un thread par recherche, temps nominal 100 ms/coup, profondeur maximale 64, deux cœurs (4/5). 200 ouvertures uniques, échantillonnées par tirage de coups légaux avec graines 371318/617419/831119/991211 (50 chacune, 4/6/8/10 demi-coups), jouées deux fois en inversant les couleurs et en équilibrant l'ordre. Hash SHA-256 pool dae950f1b8034cf748985c087a90fd429f7b16ca03b441c0e63e8232bb5fc77b. Arrêts Jass : absence de coups, trois répétitions, 50 demi-coups réglementaires implémentés, cap 300 demi-coups ; pas d'adjudication par score. 400 parties prévues ; logs complets des coups et temps, reprise sans doublon. Contrôle du résultat par ouverture appariée, IC95 % bootstrap par paire. Les premières parties montrent quelques dépassements de la limite nominale (endgames) : mesurer les temps réellement consommés avant interprétation ; ne pas assimiler sans contrôle à 100 ms strictes. Deux essais de validation du pilote hors tournoi ; résultats définitifs non disponibles. Aucun changement de production.

## 23 décembre, 23 h 42 — Distance collective par dilatation des masques (D_COL)

Proposition : sur les 50 cases jouables, la distance dans le graphe non obstrué des pas diagonaux égale la distance de Chebyshev D(s,t). Chaque pas change chaque coordonnée d'une unité : la borne inférieure est max(|Δr|,|Δc|). Les différences de coordonnées ont même parité. Pour atteindre cette borne, suivre la coordonnée à déplacement maximal de façon monotone, et dans l'autre coordonnée insérer des allers-retours d'une unité dans l'intervalle de 0 à 9 ; cela fournit un chemin de longueur D restant sur l'échiquier. Les obstacles ne sont pas pris en compte, comme dans la caractéristique de proximité de Jass, non comme pour la mobilité ou la légalité des rafles.

Avec T ensemble adverse, R_0=T, R_(d+1)=R_d ∪ shifts_NE,NW,SE,SW(R_d) (masques de bord), R_d est l'union des boules de rayon d autour de T. Pour K ensemble de dames, la somme exacte des proximités vaut Σ_{d=0..8} popcount(K∩R_d) = Σ_{s∈K}(9−min_{t∈T}D(s,t)), sentinelle T vide = 9. Version incrémentale : à chaque rayon compter les dames atteintes pour la première fois, ajouter (9−d)×popcount, retirer ces dames de K et arrêter lorsque K est vide. Propagation simultanée pour toutes les dames, donc coût dépendant du rayon maximal exploré plutôt que du nombre de paires dame–adversaire. Ne pas confondre avec une équivalence décisionnelle de jeu : c'est une factorisation exacte du calcul d'une caractéristique.

Vérification légère indépendante hors ordinateur du tournoi : 25 000 appartenances aux boules (50 sources × 10 rayons × 50 destinations), 10 000 ensembles disjoints pseudo-aléatoires (1–8 dames, 1–20 ennemis, graine 5731997), aucune différence avec l'énumération des distances ; T vide renvoie zéro. Moyenne 2,8697 expansions par ensemble sur cette distribution synthétique. Garder D_COL comme candidate, comparer en priorité avec D_K sur les finales à plusieurs dames ; hypothèse d'accélération encore non mesurée, inutile de perturber le tournoi Elo en cours. Tester après le match la fréquence réelle des finales à plusieurs dames et le seuil adaptatif (singleton → D_K ; ensemble → D_COL seulement si profitable).

## 24 décembre, 00 h 27 — Axe MTDP : mathématique de l'apprentissage décisionnel

Objectif : apprendre à préserver les actions ε-optimales, plutôt que seulement minimiser l'erreur quadratique sur des scores. Pour un état s (historique, trait, horizon fixés), Q(s,a) est la valeur minimax de a, M=max_a Q(s,a), et Gε(s)={a : M−Q(s,a)≤ε}. Pour les scores prédits fθ(s,a), définir ℓ=max(0, m+max_{a∉Gε} fθ(s,a)−max_{a∈Gε} fθ(s,a)), marge m>0 ; si aucun mauvais coup, ℓ=0. Si ℓ=0, tout argmax de fθ est dans Gε, donc son regret ≤ε. La perte ne privilégie pas arbitrairement un optimum parmi des coups équivalents. En complément, si |fθ−Q|≤δ uniformément alors regret de l'argmax ≤2δ, par deux applications de la borne d'erreur ; l'approche décisionnelle ne requiert pas cette approximation uniforme.

Exemple : deux positions abstraitement proches peuvent évaluer A,B,C à (0,80 ; 0,79 ; 0,10) et (0,79 ; 0,80 ; 0,20). Avec ε=0,02, A et B sont tous deux acceptables ; apprentissage du coup unique crée une contradiction artificielle. En cas d'incertitude, utiliser Cε={a : max_b U_b−L_a≤ε} pour des bornes valides L≤Q≤U. La même perte sur Cε non vide donne la même garantie de regret ; si Cε vide, ne pas inventer le meilleur coup. Un coup est certainement non ε-optimal si max_b L_b−U_a>ε. Attention : les bornes alpha-bêta d'un horizon fixé ne certifient pas un horizon supérieur ; la stabilité multi-profondeur est un critère empirique, non une preuve. Les 48/54 conflits stricts devenant pertes forcées aux deux coups à profondeur 8 illustrent l'intérêt de ne pas sur-apprendre les classements peu stables.

Contrôle synthétique léger : 20 000 vecteurs Q/f aléatoires (graine 13247, 2–11 actions, ε=0,1, m=0,05), aucun contre-exemple parmi 4 459 états à perte nulle. Avec intervalles simulés valides, 14 538 ensembles certifiés non vides (5 462 vides), 2 704 pertes nulles sans contre-exemple. Ces nombres testent l'implémentation du critère, pas l'efficacité du training.

Protocole futur (après tournoi et sans le perturber) : scorer les coups racine à plusieurs horizons/budgets, avec valeurs ou bornes réellement admissibles ; mesurer couverture Cε, stabilité et regret sur splits séparés par famille de partie/ouverture. Comparer à données et budget identiques : L0 erreur de valeur traditionnelle, L1 perte décisionnelle sur scores des enfants (perspective du trait corrigée), L2 combinaison valeur + décision avec λ choisi sur validation et non sur test. Évaluer regret, exactitude parmi Gε, stabilité multi-profondeur, puis force en parties appariées à temps et à nœuds fixes. Ne pas modifier les poids actuels ; entraîner des candidats distincts et ne lancer aucune génération volumineuse pendant le tournoi. Priorité scientifique : séparer les gains de vitesse à poids constants, les gains d'apprentissage à moteur constant, et leurs interactions.
