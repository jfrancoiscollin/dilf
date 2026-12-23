# Journal expérimental MTDP — 23–24 décembre 2026

Compilation des notes scientifiques de la session ; résultats historiques, non déployés et à interpréter sous les hypothèses indiquées. Les résultats isolés ou négatifs sont conservés. Les références aux opérations de connexion et aux chemins de stockage privé sont omises.

# 23 décembre 2026, 22h04 — Réduction bitboard du test de capture dans Jass

**Résultat moteur isolé :** Jass possède déjà le prédicat booléen has_any_capture, donc le nouveau test n'est pas une nouvelle fonction de recherche. En revanche son chemin dames parcourt les cases de chaque rayon une par une. Remplacer ce parcours par une intersection de bitboard suivie d'un bit-scan conserve exactement le booléen, sur tous les matériels, et le test inverse à cible unique est encore plus rapide. Aucun désaccord sur 128 000 positions testées (jouées aléatoirement ou synthétiques, non nécessairement toutes uniques). Sur deux nouvelles cohortes de positions issues de parties légales, le ratio CPU médian du prédicat générique est 0,632 et 0,716, soit 28–37 % plus rapide. Le gain total de recherche n'a pas été mesuré.

## Audit de Jass

Source locale dérivée du commit 03c0c0b1532d08d2a262aeb240332c11f6e053d6 : src/movegen.cpp, fonction has_any_capture. Les captures des pions utilisent déjà les quatre translations bitboard. Pour les dames, la boucle explore chaque dame, chacun de ses quatre rayons pré-calculés, puis les cases successives jusqu'au premier occupant, afin de vérifier qu'il est adverse et que la première case suivante est vide. search.cpp utilise ce prédicat dans les menaces, les sacrifices et l'ordre des coups ; la quiescence et negamax génèrent néanmoins les coups complets à d'autres points. probe_endgame peut résoudre les petits matériels grâce aux tables (bases embarquées dames seules et base externe optionnelle) ; un raccourci terminal doit préserver les bandes de score, la détection de nulle et la sémantique du budget (ne pas intégrer directement la preuve h2 synthétique).

## Généralisation exacte du lemme aux bitboards

Soit R(s,d) le masque de toutes les cases du rayon issu de s, dans une direction donnée. Si B=R(s,d)∩O est non vide, son premier occupant q est le bit de numéro maximum pour une direction montant vers la rangée 0, et minimum pour une direction descendant vers la rangée 9. En effet, sur un rayon diagonal, la rangée est strictement monotone, et la numérotation FMJD est rangée-major. Donc ces deux bit-scans déterminent exactement la même case que le balayage séquentiel. Une dame en s a une capture dans cette direction ssi q est adverse et le masque de sa case voisine dans la même direction intersecte les cases vides. En combinant ces quatre tests pour chaque dame et en conservant inchangées les quatre translations de pions, on obtient exactement le prédicat d'existence de capture, indépendamment de la majorité (toute capture initiale s'étend à une rafle et au moins une rafle maximale existe). Il ne s'agit pas de générer les coups ni de supposer qu'une capture particulière est majoritaire.

Pour une cible unique, inverser le rayon : premier occupant ami depuis la cible, qui doit être dame ou adjacent, et case de réception immédiatement opposée vide. Les autres pièces amies bloquent correctement, et la cible unique assure que la capture est terminale. Si plusieurs adversaires, le candidat adaptatif reprend le test générique. Cette spécialisation ajoute une condition : elle peut être moins rentable au milieu de jeu ; garder les deux variantes distinctes. Les tables de 200 rayons et voisins ont été comparées à la table existante de Jass avant toutes les mesures.

## Microbenchmark

C++20 −O3 −march=native, quatre lots indépendants avec seeds 92143, 35879 (CPU 4 / temps mural), 74983, 17659 (CPU 5 / temps CPU). Pour chaque seed, quatre ensembles de 8 000 positions :

- type 0 : cible adverse unique, 1..8 pièces attaquantes, mélange pions/dames ;

- type 1 : densité élevée, 6..17 pièces de chaque côté, surtout des pions (promotion imposée sur rangées terminales) ;

- type 2 : finales mixtes de 1..6 pièces de chaque côté ;

- type 3 : trajectoires de parties de dames légales produites par coups aléatoires, extraction toutes les six demi-coups après le dixième, jusqu'à 8 000 états. Pas de recherche moteur.
Chaque position : comparaison au has_any_capture originel et au générateur légal complet. Chronométrage séparé : douze répétitions, 20 balayages de 8 000 positions par mesure, ordre des trois variantes cyclique, vérification du nombre de résultats vrais à chaque mesure. Aucun code de production modifié.

Les temps muraux étaient très bruités ; le contrôle CPU donne un signal plus exploitable. Ratios médians appariés par seed (plus petit = meilleur) :

- Cible unique : générique 0,297 / 0,289 ; inverse adaptatif 0,124 / 0,132 (environ 7,6–8,1× plus rapide que le prédicat originel dans cette distribution).

- Matériel dense : générique 0,805 / 0,784 ; adaptatif 1,120 / 0,808. Le gain n'est pas uniforme.

- Finales mixtes : générique 0,424 / 0,394 ; adaptatif 0,406 / 0,371.

- Positions jouées légalement : générique 0,632 / 0,716 ; adaptatif 0,791 / 0,719. Le candidat générique, sans branche spécifique, est le plus simple à examiner d'abord ; conserver adaptatif pour les finales. Les appels au prédicat ne sont qu'une fraction du coût de recherche, et la forte variabilité à budget court impose de mesurer sur recherche réelle avant tout gain global annoncé.

**Décision :** ajouter le prédicat générique (C) au portefeuille d'optimisations exactes A/B, candidat expérimental ; la version inverse (D) reste optionnelle suivant distribution. Une comparaison Jass complète nécessiterait un budget de test explicitement validé si lourd ; ne rien modifier en production. Priorité scientifique parallèle : mesurer le taux d'appels avec dames et cible unique et voir si une autre opération utilisant les mêmes rayons bénéficie de cette représentation.

## Résumé brut, temps muraux puis CPU

```text
CHECK 92143 0 8000 2794 7204 8000
CHECK 92143 1 8000 7850 7349 0
CHECK 92143 2 8000 4698 6925 1315
CHECK 92143 3 8000 2292 502 103
CHECK 35879 0 8000 2719 7211 8000
CHECK 35879 1 8000 7826 7331 0
CHECK 35879 2 8000 4655 6950 1385
CHECK 35879 3 8000 2254 514 99
('92143', '0') medians [65.68411900000001, 20.4135085, 10.407397] median ratios [0.33603258413496484, 0.16444792829692007] total ratios [0.37332619863689853, 0.12932446300641237] wins [11, 12]
('92143', '1') medians [5.0803975, 4.893865, 5.5019195] median ratios [0.9640167421732764, 1.244186641469354] total ratios [1.6164697641412282, 0.9290444531850788] wins [6, 5]
('92143', '2') medians [34.81349, 20.985788, 15.886453] median ratios [0.6999843730158146, 0.4478990329252997] total ratios [0.877648807659908, 0.3962812230265164] wins [9, 11]
('92143', '3') medians [4.2682415, 2.5466515, 3.87441] median ratios [0.5866663197991393, 0.7892716191544737] total ratios [0.2525885085174312, 0.39451958805572235] wins [9, 8]
('35879', '0') medians [46.604867999999996, 14.2084415, 5.506259999999999] median ratios [0.27318720417367737, 0.12307589884388193] total ratios [0.22015649141289595, 0.10196419083523933] wins [12, 12]
('35879', '1') medians [4.19125, 3.3504275000000003, 3.5060659999999997] median ratios [0.8451984786080489, 0.9690800555586273] total ratios [0.7161922024717708, 0.8342058924390924] wins [8, 7]
('35879', '2') medians [28.5341655, 11.3612295, 11.006127] median ratios [0.4347298686066244, 0.3791139656727418] total ratios [0.5046057322525866, 0.38362329968665443] wins [11, 12]
('35879', '3') medians [4.4090555, 2.9931834999999998, 1.9793605] median ratios [0.8408341030425477, 0.789664421931894] total ratios [1.5410068292065324, 0.5034331937572163] wins [7, 7]
3ef9c8c3b1cad0080ef779c8d599803908ed89eb95a9a4c53d6b59d08c351b37  rays.cpp
5ddebcd1fc7e8259d40dda3ea992becb6a506ace1a0a31997d502460ab42c9fc  rays
104 rays.log
CHECK 74983 0 8000 2726 7212 8000
CHECK 74983 1 8000 7848 7354 0
CHECK 74983 2 8000 4780 6897 1368
CHECK 74983 3 8000 2229 521 89
CHECK 17659 0 8000 2754 7137 8000
CHECK 17659 1 8000 7836 7289 0
CHECK 17659 2 8000 4700 6907 1289
CHECK 17659 3 8000 2225 519 117
('74983', '0') medians [53.0315, 19.029, 7.6455] median ratios [0.29692284458394025, 0.12406888966727439] total ratios [0.2782330118969042, 0.11586085244665022] wins [12, 12]
('74983', '1') medians [5.048, 3.6654999999999998, 4.4115] median ratios [0.8049772142095484, 1.1202228699010832] total ratios [0.76963967454475, 0.8970941495544362] wins [8, 5]
('74983', '2') medians [26.8405, 13.807, 12.06] median ratios [0.424295980607826, 0.4056815502779966] total ratios [0.647872752489598, 0.5757974835380405] wins [10, 11]
('74983', '3') medians [5.1315, 3.971, 4.1225] median ratios [0.6317145687580292, 0.7905945657811329] total ratios [0.5154461840904304, 0.6132135083900864] wins [7, 8]
('17659', '0') medians [45.9675, 13.651, 6.4335] median ratios [0.28923717071464383, 0.1318709543862974] total ratios [0.33193269921495044, 0.11034119825917324] wins [11, 12]
('17659', '1') medians [4.122, 3.2424999999999997, 3.9800000000000004] median ratios [0.7836717116982628, 0.8075417204641793] total ratios [0.8131494321244679, 0.9175418703645186] wins [8, 7]
('17659', '2') medians [30.0095, 11.776, 10.807500000000001] median ratios [0.39449218127562535, 0.3713513033224174] total ratios [0.37389571313095177, 0.23594908341025725] wins [12, 12]
('17659', '3') medians [4.1415, 2.683, 2.2755] median ratios [0.7155033347425703, 0.7187755704315567] total ratios [0.8163517861562577, 0.7638602425542446] wins [9, 10]
ae2bb9c845ec3cb6936b414d549060e19a99e67d4ba9936b050bad93feffb907  rays_cpu.cpp
9dd7eb0a1a823c02a23b9e2b381f62069cc2ad4c490bcc1ef3730a915d6ef1ac  rays_cpu
```

## Reproduction du microbenchmark C++

Compiler le programme suivant avec les objets de Jass sans main/probe, sans modifier la source de référence. Pour la seconde passe, ajouter ctime, remplacer les deux horloges steady_clock par std::clock() et la durée par 1000.0*(t1−t0)/CLOCKS_PER_SEC, graines 74983 et 17659. Exécuter respectivement sur CPU4 et CPU5. Ce n'est pas un test de recherche.

```cpp
#include "../geometry_factorial/plain/src/movegen.hpp"
#include "../geometry_factorial/plain/src/board.hpp"
#include <array>
#include <bit>
#include <chrono>
#include <iomanip>
#include <iostream>
#include <random>
#include <vector>
#include <algorithm>
using namespace jass;using namespace std;
struct RayMask {Bitboard all,step;};
constexpr int square(int r,int c){return r>=0&&r<10&&c>=0&&c<10&&(r+c)%2?1+r*5+c/2:0;}
constexpr auto table=[](){array<array<RayMask,4>,51>a{};int dr[]={-1,-1,1,1},dc[]={-1,1,-1,1};for(int s=1;s<=50;s++){int r=(s-1)/5,c=((s-1)%5)*2+(r%2==0);for(int d=0;d<4;d++)for(int i=1;i<=9;i++){int q=square(r+i*dr[d],c+i*dc[d]);if(!q)break;Bitboard b=1ULL<<(q-1);a[s][d].all|=b;if(i==1)a[s][d].step=b;}}return a;}();
inline int first(Bitboard b,int d){return d<2?64-std::countl_zero(b):1+std::countr_zero(b);}
// same man shifts as original; new king ray inner loop using first occupied bit
__attribute__((noinline)) bool byKing(const Position&p,Color us){auto F=p.pieces_of(us),E=p.pieces_of(opposite(us)),O=F|E,empty=~O&PLAYABLE_BB,men=p.men_of(us);if(((shift_nw(shift_nw(men)&E)&empty)|(shift_ne(shift_ne(men)&E)&empty)|(shift_sw(shift_sw(men)&E)&empty)|(shift_se(shift_se(men)&E)&empty)))return true;
 auto kings=p.kings_of(us);while(kings){int s=pop_lsb(kings);for(int d=0;d<4;d++){auto hits=table[s][d].all&O;if(!hits)continue;int q=first(hits,d);if(((1ULL<<(q-1))&E)&&(table[q][d].step&empty))return true;}}return false;}
__attribute__((noinline)) bool inverse(const Position&p,Color us){auto F=p.pieces_of(us),E=p.pieces_of(opposite(us)),O=F|E,empty=~O&PLAYABLE_BB; if(!E)return false; if((E&(E-1))!=0)return byKing(p,us);int s=lsb(E);auto kings=p.kings_of(us);for(int d=0;d<4;d++){if(!(table[s][d^3].step&empty))continue;auto hits=table[s][d].all&F;if(!hits)continue;int q=first(hits,d);auto b=1ULL<<(q-1);if((b&kings)||(b&table[s][d].step))return true;}return false;}
using Sample=pair<Position,Color>;using Fn=bool(*)(const Position&,Color) noexcept;using F2=bool(*)(const Position&,Color);
__attribute__((noinline)) bool base(const Position&p,Color us){return has_any_capture(p,us);}
vector<Sample> sample(unsigned seed,int kind,int n){mt19937 rng(seed);vector<Sample> r;for(int i=0;i<n;i++){Position p;auto us=(rng()%2)?Color::White:Color::Black;int w=1+rng()%8,b=1+rng()%8;if(kind==0){if(us==Color::White)b=1;else w=1;}if(kind==1){w=6+rng()%12;b=6+rng()%12;}if(kind==2){w=1+rng()%6;b=1+rng()%6;}uint64_t used=0;for(int c=0;c<2;c++)for(int j=0;j<(c?b:w);){int s=1+rng()%50;if(used&(1ULL<<(s-1)))continue;used|=1ULL<<(s-1);bool king=kind==1?rng()%8==0:rng()%2==0;if((c==0&&s<=5)||(c==1&&s>=46))king=true;p.add_piece(s,c?(king?Piece::BlackKing:Piece::BlackMan):(king?Piece::WhiteKing:Piece::WhiteMan));j++;}p.set_side_to_move(us);r.emplace_back(p,us);}return r;}
vector<Sample> walk(unsigned seed,int n){mt19937 rng(seed);vector<Sample> r;while((int)r.size()<n){Position p=Position::start_position();int len=15+rng()%105;for(int j=0;j<len&&(int)r.size()<n;j++){MoveList ml;generate_legal_moves(p,ml);if(ml.empty())break;if(j>=10&&j%6==0)r.emplace_back(p,p.side_to_move());p=p.after(ml[rng()%ml.size()]);}}return r;}
int main(){for(int s=1;s<=50;s++)for(int d=0;d<4;d++){auto& ray=king_ray(s,static_cast<Dir>(d));Bitboard mask=0;for(int i=0;i<ray.length;i++)mask|=square_bb(ray.squares[i]);if(mask!=table[s][d].all||(ray.length?square_bb(ray.squares[0]):0)!=table[s][d].step)return 2;}
 F2 fs[]={base,byKing,inverse};for(unsigned seed:{92143u,35879u})for(int kind=0;kind<4;kind++){auto A=kind<3?sample(seed,kind,8000):walk(seed,8000);int np=0,nk=0,ones=0;for(auto& [p,us]:A){np+=base(p,us);nk+=p.kings_of(us)!=0;ones+=popcount(p.pieces_of(opposite(us)))==1;MoveList ml;generate_legal_moves(p,ml);bool truth=!ml.empty()&&ml[0].is_capture();if(truth!=base(p,us)||truth!=byKing(p,us)||truth!=inverse(p,us)){cerr<<p.to_fen()<<endl;return 3;}}cout<<"CHECK "<<seed<<' '<<kind<<' '<<A.size()<<' '<<np<<' '<<nk<<' '<<ones<<endl;
  vector<array<double,3>> times;for(int rep=0;rep<12;rep++){array<double,3> t{};for(int order=0;order<3;order++){int k=(rep+order)%3;auto t0=chrono::steady_clock::now();uint64_t count=0;for(int r=0;r<20;r++)for(auto& [p,us]:A)count+=fs[k](p,us);auto t1=chrono::steady_clock::now();if(count!=uint64_t(np)*20)return 4;t[k]=chrono::duration<double,milli>(t1-t0).count();}times.push_back(t);cout<<"T "<<seed<<' '<<kind<<' '<<rep<<' '<<setprecision(9)<<t[0]<<' '<<t[1]<<' '<<t[2]<<endl;}}
}
```

# 23 décembre 2026, 22h07 — Premier contrôle A+B+C et segments de rayon

**Jass : exactitude confirmée, cumul de C non encore établi.** 16 nouvelles positions équilibrées pions seuls / dames, quatre binaires : témoin, A+B (projection géométrique et int16), C (prédicat de capture accéléré) et A+B+C. Les mêmes scores, coups et variantes, avec exactement 94 319 nœuds par bras. C seule réduit le CPU cumulé de 3,08 %, mais A+B+C ne dépasse pas A+B en temps CPU total sur ce petit lot : +4,13 % relatif à A+B. La médiane appariée A+B+C/A+B est pourtant 0,95025 et 17/32 comparaisons favorables. Conserver C et le candidat combiné, sans prétendre que le cumul est déjà bénéfique.

Protocole borné : 16 racines issues de coups légaux aléatoires (seeds 18163,27947,45631,63907, quatre par seed dont deux avec dames), aucune racine commune avec les trois factoriels précédents ni contrôle A/B indépendant. Poids CURRICULUM authentifiés inchangés, profondeur maximale 8, limite exacte 8 000 nœuds par recherche, TT neuve 4 MiB, un thread et plan Williams. Quatre répétitions par cohorte sur chacun des deux cœurs. Nouveaux binaires avec C modifiant uniquement le chemin des dames de has_any_capture, aucun changement de production. 5 263 visites statiques, empreinte 13869676583787655841 ; reçus : 94 319 nœuds et 44 722 évaluations, SHA-256 commun a62846eb9994d5e03ae056db961312e9d3a3a2763142220c89998504f4754afd. Chaque répétition timing vérifie ses reçus.

- A+B : CPU médian 0,92264, total 0,91146, 22/32 favorables.

- C : CPU médian 0,97962, total 0,96917, 17/32 favorables.

- A+B+C : CPU médian 0,94766, total 0,94914, wall total 0,96552, 24/32 favorables.

- A+B+C/A+B : médiane 0,95025, total 1,04135 ; 17/32 favorables. Interaction médiane 1,11246 ; grand contraste entre CPU4 et CPU5. C seule CPU cumulé 0,94034 et 0,99612 ; A+B+C 1,05490 et 0,85031. Pas d'addition des pourcentages, ni de conclusion d'échec définitif. Un lot plus long et des cohortes inédites seraient nécessaires pour mesurer la contribution marginale C à A+B.

SHA-256 : base 0c8a311c872f4791fe62af55530617bddd3ee5ec334af1bd2e8fef83421de252 ; A+B 37ce3148c114ed6ebd0b6c329cf9f6be11cdb48f208b34d6741769a82e250875 ; C 509a28ad505533a84aa650c7b1aac4057785678e43a45174bed4a6f0b8de18d3 ; A+B+C 2e5de6e858435576b07f0ac7a2bf8537466ebe12742907060374cb15acc09e0b.

## Théorème : segment ouvert de rayon, pour coups calmes et atterrissages de dame

Pour un rayon de cases distinctes R(s,d) et une occupation O, soit b le premier occupant s'il existe. Alors l'ensemble des cases de R(s,d) atteignables par une glissade calme est exactement

Q(s,d,O) = R(s,d) si R(s,d)∩O=∅, sinon R(s,d)∖({b}∪R(b,d)).

Preuve : sur un rayon ordonné, la première case occupée bloque toutes les cases suivantes ; R(b,d) est exactement le suffixe strictement postérieur à b. Sur la partie antérieure, aucune case n'est occupée. Pour une prise de dame sur le premier ennemi b, les cases d'atterrissage après sauter b sont de même Q(b,d,O), en gardant b et les pièces déjà capturées comme obstacles pour la suite de la rafle. Ce résultat porte sur un pas de capture ; il faut toujours générer récursivement les rafles complètes en respectant les pièces déjà sautées et la majorité. Le parcours des bits du masque doit respecter l'ordre séquentiel (MSB en montant, LSB en descendant) si l'on souhaite préserver le comportement déterministe du moteur.

Contrôle exhaustif de toutes les occupations des cases de chacun des 50×4 rayons (2^longueur configurations par rayon) : 6 098 segments calmes et 5 898 segments d'atterrissage non vides en premier obstacle contrôlés, zéro différence des séries de cases dans l'ordre. Attention : les 5 898 cas de prise sont des segments derrière un obstacle, qui ne sont légaux que si celui-ci est une pièce adverse non déjà capturée ; cette décision reste dans le générateur. Le test segment ne simule pas la partie entière.

**Implication Jass :** le même masque pré-calculé de C permet potentiellement une génération plus rapide des glissades de dame (et segments de rafle), sans changer l'ordre des coups ; ce nouveau candidat E est distinct du prédicat C et reste à tester isolément. L'assertion de parité du générateur complet doit inclure toutes les trajectoires et sets de pièces capturées, pas seulement la destination. Ne pas supprimer le contrôle de majorité ni de blocage. Prochaine étape : test isolé de génération calme, puis rafles si le coût net est favorable.

Reproduction du contrôle combinatoire : pour chaque s et direction d construire la liste ordonnée v de cases ; pour chaque masque de longueur |v|, former O, déterminer b par premier occupant, comparer les cases choisies avec la boucle originale. Si b existe, effectuer la même comparaison sur le suffixe depuis b. Ce protocole est exhaustif sur la variable d'occupation de chaque rayon ; les autres cases du damier n'influencent pas ce résultat local.

## Mesures brutes du premier factoriel A+B/C (ms)

```csv
core,g,rep,order,cpu_base,wall_base,cpu_ab,wall_ab,cpu_c,wall_c,cpu_abc,wall_abc
4,0,0,0132,39.472,39.48113,39.408,39.413232,42.311,42.410656,41.558,41.563862
4,1,0,1203,36.539,36.540408,27.786,27.789485,39.25,39.25379,56.753,56.755605
4,2,0,2310,56.758,56.760813,49.693,49.693537,38.828,38.829755,54.875,54.877859
4,3,0,3021,63.946,64.01382,49.067,49.070207,64.281,65.743799,160.745,184.849217
4,0,1,1203,64.498,67.989612,63.609,63.6511,69.476,69.480322,38.677,38.703331
4,1,1,2310,45.614,45.616448,34.588,34.591621,40.46,40.464202,53.073,53.074647
4,2,1,3021,36.929,36.931536,35.343,35.34648,36.047,36.049481,37.647,37.649381
4,3,1,0132,47.2,47.20148,32.843,32.846202,31.631,31.653737,36.584,36.58634
4,0,2,2310,39.532,39.534612,37.034,37.035453,32.821,32.823621,39.413,39.43558
4,1,2,3021,41.574,41.575969,36.572,36.573666,34.376,34.378342,34.282,34.29974
4,2,2,0132,38.096,38.097608,34.638,34.640885,34.984,34.987961,36.317,36.31886
4,3,2,1203,36.552,36.554305,33.421,33.426597,33.221,33.243844,35.869,35.871895
4,0,3,3021,57.415,57.417343,33.885,33.887331,40.421,40.422615,31.456,31.565118
4,1,3,0132,45.948,45.949662,39.384,39.422387,40.724,40.726764,40.27,40.271833
4,2,3,1203,47.891,47.893483,35.8,35.803297,80.037,95.904397,45.245,45.25703
4,3,3,2310,37.652,37.652844,38.981,38.982481,32.859,32.860933,33.238,33.241584
5,0,0,1203,52.901,52.906187,44.463,44.472797,43.785,43.793373,50.286,50.310912
5,1,0,2310,48.741,48.744221,41.178,41.180248,47.918,47.919728,39.659,39.661444
5,2,0,3021,37.257,37.258918,38.394,38.397008,43.699,43.701129,35.575,35.577011
5,3,0,0132,35.526,35.527935,36.249,36.250576,36.331,36.351862,33.804,33.807232
5,0,1,2310,52.8,52.801043,45.854,45.856434,39.079,39.099724,42.728,46.515823
5,1,1,3021,52.349,52.350535,56.13,56.130546,106.505,109.79658,51.463,51.466003
5,2,1,0132,84.414,84.434436,49.776,49.781093,48.907,48.908231,38.581,38.583003
5,3,1,1203,37.442,37.446317,35.37,35.372189,42.815,42.81777,31.928,31.931908
5,0,2,3021,34.46,34.46268,97.477,105.647001,39.575,39.598523,42.402,42.401871
5,1,2,0132,39.737,39.738906,36.993,36.993927,34.989,34.993632,44.595,44.597312
5,2,2,1203,102.882,102.882416,36.378,36.379421,42.233,42.234105,70.483,70.787979
5,3,2,2310,41.934,41.937702,60.456,60.457957,77.714,77.715514,35.709,35.713241
5,0,3,0132,45.818,45.821984,55.804,55.805304,51.197,51.199738,51.952,51.952897
5,1,3,1203,44.834,44.837793,48.149,48.17513,49.818,49.83525,37.398,37.400926
5,2,3,2310,40.07,40.072318,43.167,43.168848,43.448,43.451053,34.485,34.488193
5,3,3,3021,36.003,36.007464,40.061,40.064304,36.1,36.101528,28.287,28.289294
```

# 23 décembre 2026, 22h11 — Génération des rafles par segments de bitboard

**Résultat :** la généralisation des segments de rayon au DFS des rafles de dames réduit d'environ moitié le temps CPU de génération de coups dans deux cohortes de positions issues de parties légales, sélectionnées pour présence d'une dame et capture obligatoire (−49,95 % et −45,22 % médiane). Les 33 600 positions des contrôles, 217 984 mouvements en sortie, concordent ordre et représentation complète Jass. Le changement des glissades calmes seul n'est pas rentable ; conserver uniquement E_capture pour le prochain essai moteur. Ce résultat porte sur la génération, non sur la recherche totale.

## Implémentation exacte

Variante E_quiet : remplacer le rayon des déplacements calmes de dame par le masque de segment prouvé précédemment, et émettre dans l'ordre MSB si rangée décroissante (directions 0/1) ou LSB si croissante (2/3). Les pions et l'ordre extérieur des dames/directions inchangés.

E_capture : dans extend_king_captures, construire O=ctx.occ∖{origine}, en excluant l'origine vacante du mobile mais sans retirer les pièces déjà sautées. Ceux-ci restent obstacles ; on interdit une nouvelle capture de tout bit de ctx.captured_bb. Dans chaque direction prendre le premier bit occupé de R∩O, vérifier qu'il est adverse non sauté, calculer le segment vide au-delà de cet obstacle. Revenir aux appels récursifs dans l'ordre original, enregistrer/annuler exactement le même bit capturé et même cur_sq. Si aucun atterrissage libre, sauter directement ce cas (les mises à jour temporaires suivies d'annulation n'ont pas d'effet sur la sortie). E_both combine ces deux changements. Aucun changement de generate_captures pour les pions ni de emit_chain (filtre majorité et dédoublonnage).

Preuve par induction sur le nombre de prises restantes : même premier obstacle par monotonie de la numérotation sur chaque rayon, même ensemble d'arrivées et même ordre grâce aux bit-scans ; mêmes ctx.children, donc mêmes suites de rafles complètes et même émission des feuilles. Les effets de l'algorithme de majorité (maximum courant non décroissant et suppression des plus courtes) sont identiques, car les feuilles sont visitées dans le même ordre. Le test instrumenté compare tous les champs de Move réellement stockés par Jass (origine, arrivée, nombre, promotion et captured bitboard), dans l'ordre, et pas les chemins complets que cette représentation de Jass ne stocke plus. L'équivalence du parcours récursif complète le contrôle des champs.

## Test du vrai générateur, non une recherche

Les trois variantes ont été recompilées sous des symboles séparés, même configuration de compilation que le moteur témoin (C++20 −O3 −march=native, macros JASS_ENDGAME_FEATURES, JASS_KING_MOBILITY, JASS_SCAN_PARITY, JASS_TEMPO_STAGE, JASS_DRAWISH_SCALING et JASS_SCAN_EXACT_EVAL toutes =1). Chaque paire (taille et égalité ordonnée de chaque Move) a été vérifiée avant tout timing. Deux seeds 84737 et 27973 × quatre catégories de 4 000 positions (32 000 positions) : 0 = finales dames, 1 = matériel dense, 2 = mixte fortement enrichi en dames, 3 = coups légaux aléatoires (fenêtre 15–119 demi-coups, un état tous les six). Douze répétitions, six balayages par répétition, plan de Williams à quatre bras et horloge CPU, cœur 4. 215 357 coups de référence exactement reproduits par chaque variante.

Ratios CPU médians E_quiet/E_capture/E_both par catégorie (deux graines) :

- finales dames : 1,032/0,474/0,493 et 1,040/0,489/0,567 ;

- dense : 1,048/0,800/0,772 et 1,008/0,728/0,710 ;

- mixte dame : 1,107/0,618/0,575 et 1,047/0,579/0,581 ;

- parties légales non filtrées : 0,965/0,738/0,645 et 1,106/1,282/1,292. Faible taux de dames dans les trajectoires ordinaires, forte variabilité sur les tests courts.

Contrôle ciblé indépendant sur cœur 5 : seeds 69247 et 57413, 800 positions chacune rencontrées dans les parties générées par coups aléatoires avec dame au trait et capture obligatoire. Sélection définie par la condition, non les performances. 2 627 coups, zéro divergence par variante. Douze répétitions, trente balayages par mesure, plan identique. E_capture ratio médian 0,50052 / 0,54778 et cumulé 0,47619 / 0,53492 ; 12/12 mesures favorables par seed. E_both médiane 0,49648 / 0,66309 et cumulé 0,53344 / 0,64917, plus variable. E_quiet ne délivre pas d'avantage robuste. Il faut mesurer le taux de nœuds de recherche concernés ; aucun gain global présumé. E_capture seul est le candidat E à conserver ; E_quiet garde un intérêt mathématique, mais n'est pas retenu pour les performances à ce stade.

## Nouveau quotient de transpositions internes aux rafles

Pour un mouvement qui a commencé en s₀ et une pièce dont le type reste constant pendant la chaîne selon FMJD, une étape de rafle est décrite par (case courante s, ensemble C des pièces adverses capturées). Fixer le trait, la pièce d'origine et l'occupation initiale. Deux préfixes distincts aboutissant au même couple (s,C) ont exactement les mêmes continuations légales : la pièce active est en s, l'origine s₀ est vacante, les autres pièces initiales demeurent obstacles et les pièces de C demeurent obstacles non recapturables. La longueur déjà parcourue est |C| et l'ordre des prises passées ne peut influer sur les prises futures. La classe est une équivalence exacte pour les continuations de rafle et les mouvements finaux compressés (origine, arrivée, ensemble capturé, promotion), pas pour la liste de chemins de capture distincts à afficher.

Conséquence : mémoriser le couple dans un ensemble par origine et ne pas revisiter une étape déjà entièrement explorée. Comme C croît strictement à chaque pas, il ne peut y avoir de cycle dans la récursion ; une seconde visite survient après l'achèvement de la première. Les feuilles reproduites seraient des doublons ou déjà éliminées par une majorité supérieure ; celle-ci ne décroît jamais. Le premier ordre d'apparition des mouvements finaux reste inchangé. Le couple peut s'encoder injectivement (C<<6)|s, sur 56 bits. Cette idée pourrait supprimer des sous-arbres et non seulement accélérer les rayons.

Contrôle logiciel JavaScript sur 10 000 racines (seeds 34537/81263, 2 000 positions de parties légales par seed ; 2 000 positions synthétiques mixtes par seed ; 1 000 denses par seed). Même générateur de 21h, avec jeu réel complet ; ajouter seen par pièce d'origine, clé case courante et ensemble capturé trié, juste après avoir compté l'entrée récursive ; à chaque état répété, incrémenter compteur puis sortir seulement dans variante memo. Comparer les mouvements canoniques (origine, arrivée, ensemble capturé) dans leur premier ordre et majorité. Zéro différence :

- Parties légales 1 : 25 445 entrées → 25 441, trois racines sur 2 000 avec doublons ; parties légales 2 : 25 610 → 25 610, aucune.

- Mixte 1 : 26 436→26 344, 203 racines avec doublons ; mixte 2 : 26 174→26 062, 165.

- Dense 1 : 22 126→21 974, 134 racines ; dense 2 : 22 394→22 246, 160.

Sur les parties légales, quatre entrées économisées sur 51 055, environ 0,008 %. Le coût de table de hachage coûterait vraisemblablement plus cher ; ne pas retenir comme optimisation générale, réserver aux positions de rafles complexes avec preuve nouvelle de fréquence. C'est néanmoins un quotient exact de décision dans MTDP et un nouvel exemple où la dynamique se réduit à la géométrie et au set capturé.

## Résumés bruts

```text
CHECK 84737 0 4000 40048 2556 4000
CHECK 84737 1 4000 11149 3913 3682
CHECK 84737 2 4000 23845 3455 3962
CHECK 84737 3 4000 33921 1112 219
CHECK 27973 0 4000 39556 2587 4000
CHECK 27973 1 4000 11014 3925 3673
CHECK 27973 2 4000 22264 3545 3975
CHECK 27973 3 4000 33560 1110 247
('84737', '0') medians [29.9, 29.73, 14.514, 15.7035] median ratios [1.0324749245804565, 0.4742689428079644, 0.4925750837600186] total ratios [1.0475044594642144, 0.46992331616315547, 0.5121522091603756] wins [5, 12, 12]
('84737', '1') medians [47.3915, 51.593, 37.9845, 37.6875] median ratios [1.0480393050927255, 0.8003441681454491, 0.7715897671826242] total ratios [1.071843754074623, 0.8011137874951104, 0.8045141676788888] wins [4, 11, 12]
('84737', '2') medians [52.176, 56.674, 31.8625, 30.1415] median ratios [1.1071086435196764, 0.6184498477682832, 0.5747378376058905] total ratios [1.097213822723648, 0.6041496593268646, 0.5848035306842674] wins [2, 12, 12]
('84737', '3') medians [4.6385000000000005, 4.5075, 3.6275, 3.3869999999999996] median ratios [0.9648678417342201, 0.7375424438475608, 0.6449404443015821] total ratios [0.9633364849248869, 0.8184333088209546, 0.7088104492768849] wins [7, 8, 11]
('27973', '0') medians [29.598, 31.273000000000003, 13.537500000000001, 15.347999999999999] median ratios [1.0401005264366536, 0.4893810783826077, 0.5665992776443303] total ratios [1.025028795146193, 0.45925959973394914, 0.5195888107199057] wins [5, 12, 12]
('27973', '1') medians [52.193, 51.1665, 40.071, 36.9065] median ratios [1.0082674335668589, 0.7276271879750129, 0.7103065317240695] total ratios [1.0089145287818089, 0.7764166564209996, 0.7265205235349628] wins [5, 11, 12]
('27973', '2') medians [55.7315, 58.106, 31.8455, 31.8945] median ratios [1.0472009674885527, 0.5793744459156289, 0.5808569681053366] total ratios [1.0674747211901408, 0.5903021629110071, 0.5639078179127296] wins [3, 12, 12]
('27973', '3') medians [3.1425, 3.4355, 3.9245, 4.395] median ratios [1.1055811105650986, 1.2822969987247024, 1.2923769705167654] total ratios [1.354613955408753, 1.2713408340214696, 1.3120097027250206] wins [6, 4, 5]
7947175975eae60dfd87a7aaaf4c30c6ddf9e8f570a71db3dacda487dff2c81f  bench.cpp
a3e272838450ab4e697b6a894b8a98c1eed0f7202765c75f0054676da3b3d22e  e_quiet.cpp
5ea17dfa8b3762ad865a95fc5aaa7ff2cd2daf47d82d8ebf43f628d6cc267c2f  e_capture.cpp
3c4403a2c7ddba430921f0d2f01dace12bafc7e3e0ed079c81b97618eee99161  e_both.cpp
9387374bcec3d39dbe7d8e77f4fd6aec7a7467205e6195b68371210341440cd3  bench
104 bench.log
CHECK 69247 3 800 1325 800 800
CHECK 57413 3 800 1302 800 800
('69247', '3') medians [16.810499999999998, 15.943000000000001, 9.086500000000001, 8.9055] median ratios [0.9813756063756064, 0.5005219730005444, 0.49648346049631076] total ratios [0.9200724560657596, 0.47618604733560094, 0.5334422831632654] wins [6, 12, 11]
('57413', '3') medians [27.4785, 27.7245, 14.352, 15.7975] median ratios [1.1447564557479835, 0.5477783553427651, 0.6630941277854576] total ratios [1.059291704844029, 0.5349247041320943, 0.6491694627926355] wins [5, 12, 11]
0a19976dfcd97934a12ce45ff4bbae74be4d040cc56f0c1eefc9ed23c8d1aaa0  bench_real_capture.cpp
dde9e17afd4bf493bf9f7252fa0c507197e5e94d4d20007b6dc6f22da644e9f6  bench_real_capture
```

## Patch et protocole C++

Diff du candidat E_both (pour E_quiet garder seulement le helper et le changement de generate_quiet_moves ; pour E_capture garder seulement le helper et le changement de extend_king_captures). Compiler chaque variante avec -Dgenerate_legal_moves=generate_legal_moves_e_quiet/e_capture/e_both et -Dhas_any_capture=has_any_capture_e_quiet/e_capture/e_both, mêmes macros de modèle que les objets du témoin. Lier le banc d'essai avec ces trois objets séparés et les objets non-main du témoin. Pour le contrôle ciblé, limiter kind à 3, graines et tailles ci-dessus ; dans walk conserver j≥10 et présence de dame adverse au trait et ml[0].is_capture() ; trente balayages au lieu de six. Aucun dépôt modifié.

```text
--- ../geometry_factorial/plain/src/movegen.cpp	2026-12-23 18:40:31.916746287 +0100
+++ e_both.cpp	2026-12-23 22:09:20.684767984 +0100
@@ -38,6 +38,12 @@
 
 namespace {
 
+constexpr int mtdp_sq(int r,int c){return r>=0&&r<10&&c>=0&&c<10&&(r+c)%2?1+r*5+c/2:0;}
+constexpr auto mtdp_rays=[](){std::array<std::array<Bitboard,4>,51>a{};int dr[]={-1,-1,1,1},dc[]={-1,1,-1,1};for(int s=1;s<=50;s++){int r=(s-1)/5,c=((s-1)%5)*2+(r%2==0);for(int d=0;d<4;d++)for(int i=1;i<=9;i++){int q=mtdp_sq(r+i*dr[d],c+i*dc[d]);if(!q)break;a[s][d]|=1ULL<<(q-1);}}return a;}();
+inline Square mtdp_first(Bitboard b,int d){return static_cast<Square>(d<2?64-std::countl_zero(b):1+std::countr_zero(b));}
+inline Bitboard mtdp_prefix(int s,int d,Bitboard occ){Bitboard ray=mtdp_rays[s][d];auto hits=ray&occ;if(hits){auto q=mtdp_first(hits,d);ray&=~(square_bb(q)|mtdp_rays[q][d]);}return ray;}
+inline Square mtdp_pop(Bitboard& b,int d){auto q=mtdp_first(b,d);b&=~square_bb(q);return q;}
+
 // Per-chain DFS state. `friend_bb`/`enemy_bb` are immutable for a single
 // piece's exploration; `captured_bb`/`captured_list` track the running chain.
 struct CaptureCtx {
@@ -120,47 +126,18 @@
 }
 
 void extend_king_captures(CaptureCtx& ctx) {
-    bool extended = false;
-
-    for (Dir d : ALL_DIRS) {
-        // Slide from cur_sq through empty squares until we hit a piece,
-        // using the pre-computed king ray table.
-        const KingRay& scan_ray = king_ray(ctx.cur_sq, d);
-        for (std::uint8_t si = 0; si < scan_ray.length; ++si) {
-            const Square scan = scan_ray.squares[si];
-            // Friend (other than the piece's vacated origin) blocks this ray.
-            if (test(ctx.friend_bb, scan) && scan != ctx.from_sq) break;
-            // An enemy: capturable iff not already in the chain.
-            if (test(ctx.enemy_bb, scan)) {
-                if (test(ctx.captured_bb, scan)) break;  // blocked, not re-capture
-
-                const Square over = scan;
-                set(ctx.captured_bb, over);
-                ++ctx.captured_count;
-
-                // For each empty landing square strictly past `over`, recurse.
-                const KingRay& land_ray = king_ray(over, d);
-                for (std::uint8_t li = 0; li < land_ray.length; ++li) {
-                    const Square land = land_ray.squares[li];
-                    if (landing_blocked(ctx, land)) break;
-                    const Square saved = ctx.cur_sq;
-                    ctx.cur_sq         = land;
-                    extended           = true;
-
-                    extend_king_captures(ctx);
-
-                    ctx.cur_sq = saved;
-                }
-
-                --ctx.captured_count;
-                clear(ctx.captured_bb, over);
-                break;  // No more captures possible past `over` in this dir.
-            }
-            // Empty square (or our own vacated origin): keep sliding.
-        }
+    bool extended=false;
+    const Bitboard occ=ctx.occ&~square_bb(ctx.from_sq);
+    for(int d=0;d<4;d++){
+        Bitboard hits=mtdp_rays[ctx.cur_sq][d]&occ;if(!hits)continue;
+        const Square over=mtdp_first(hits,d);
+        if(!test(ctx.enemy_bb,over)||test(ctx.captured_bb,over))continue;
+        Bitboard lands=mtdp_prefix(over,d,occ);if(!lands)continue;
+        set(ctx.captured_bb,over);++ctx.captured_count;
+        while(lands){const Square land=mtdp_pop(lands,d);const Square saved=ctx.cur_sq;ctx.cur_sq=land;extended=true;extend_king_captures(ctx);ctx.cur_sq=saved;}
+        --ctx.captured_count;clear(ctx.captured_bb,over);
     }
-
-    if (!extended && ctx.captured_count > 0) emit_chain(ctx);
+    if(!extended&&ctx.captured_count>0)emit_chain(ctx);
 }
 
 void generate_captures(const Position& pos, MoveList& out) {
@@ -255,15 +232,9 @@
     while (kings) {
         const Square from = pop_lsb(kings);
         for (Dir d : ALL_DIRS) {
-            const KingRay& ray = king_ray(from, d);
-            for (std::uint8_t i = 0; i < ray.length; ++i) {
-                const Square to = ray.squares[i];
-                if (test(occ, to)) break;
-                Move m;
-                m.from = from;
-                m.to   = to;
-                out.push(m);
-            }
+            const int di=static_cast<int>(d);
+            Bitboard dest=mtdp_prefix(from,di,occ);
+            while(dest){const Square to=mtdp_pop(dest,di);Move m;m.from=from;m.to=to;out.push(m);}
         }
     }
 }
BENCH
#include "../geometry_factorial/plain/src/movegen.hpp"
#include <array>
#include <ctime>
#include <iostream>
#include <random>
#include <vector>
using namespace jass;using namespace std;
namespace jass {void generate_legal_moves_e_quiet(const Position&,MoveList&);void generate_legal_moves_e_capture(const Position&,MoveList&);void generate_legal_moves_e_both(const Position&,MoveList&);}
using Fn=void(*)(const Position&,MoveList&);
vector<Position> sample(unsigned seed,int kind,int n){mt19937 rng(seed);vector<Position> r;for(int i=0;i<n;i++){Position p;auto us=(rng()%2)?Color::White:Color::Black;int w=1+rng()%8,b=1+rng()%8;if(kind==0){w=1+rng()%5;b=1+rng()%5;}if(kind==1){w=6+rng()%12;b=6+rng()%12;}if(kind==2){w=2+rng()%8;b=2+rng()%8;}uint64_t used=0;for(int c=0;c<2;c++)for(int j=0;j<(c?b:w);){int s=1+rng()%50;if(used&(1ULL<<(s-1)))continue;used|=1ULL<<(s-1);bool king=kind==1?rng()%8==0:kind==2?rng()%4!=0:true;if((c==0&&s<=5)||(c==1&&s>=46))king=true;p.add_piece(s,c?(king?Piece::BlackKing:Piece::BlackMan):(king?Piece::WhiteKing:Piece::WhiteMan));j++;}p.set_side_to_move(us);r.push_back(p);}return r;}
vector<Position> walk(unsigned seed,int n){mt19937 rng(seed);vector<Position> r;while((int)r.size()<n){Position p=Position::start_position();int len=15+rng()%105;for(int j=0;j<len&&(int)r.size()<n;j++){MoveList ml;generate_legal_moves(p,ml);if(ml.empty())break;if(j>=10&&j%6==0)r.push_back(p);p=p.after(ml[rng()%ml.size()]);}}return r;}
int main(){Fn fs[]={generate_legal_moves,generate_legal_moves_e_quiet,generate_legal_moves_e_capture,generate_legal_moves_e_both};for(unsigned seed:{84737u,27973u})for(int kind=0;kind<4;kind++){auto A=kind<3?sample(seed,kind,4000):walk(seed,4000);uint64_t nmove=0,cap=0,nking=0;MoveList ref,variant;for(auto&p:A){fs[0](p,ref);nmove+=ref.size();cap+=!ref.empty()&&ref[0].is_capture();nking+=p.kings_of(p.side_to_move())!=0;for(int i=1;i<4;i++){fs[i](p,variant);if(ref.size()!=variant.size()){cerr<<"size "<<i<<' '<<p.to_fen()<<endl;return 3;}for(size_t j=0;j<ref.size();j++)if(!(ref[j]==variant[j])){cerr<<"move "<<i<<' '<<p.to_fen()<<endl;return 4;}}}cout<<"CHECK "<<seed<<' '<<kind<<' '<<A.size()<<' '<<nmove<<' '<<cap<<' '<<nking<<endl;
 const int order[4][4]={{0,1,3,2},{1,2,0,3},{2,3,1,0},{3,0,2,1}};for(int rep=0;rep<12;rep++){array<double,4> times{};for(int o=0;o<4;o++){int k=order[rep%4][o];auto t=clock();uint64_t sum=0;MoveList moves;for(int r=0;r<6;r++)for(auto&p:A){fs[k](p,moves);sum+=moves.size();}times[k]=1000.0*(clock()-t)/CLOCKS_PER_SEC;if(sum!=nmove*6)return 5;}cout<<"T "<<seed<<' '<<kind<<' '<<rep<<' '<<times[0]<<' '<<times[1]<<' '<<times[2]<<' '<<times[3]<<endl;}}
}
```
