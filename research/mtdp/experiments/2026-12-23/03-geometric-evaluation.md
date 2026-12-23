# Journal expérimental MTDP — 23–24 décembre 2026

Compilation des notes scientifiques de la session ; résultats historiques, non déployés et à interpréter sous les hypothèses indiquées. Les résultats isolés ou négatifs sont conservés. Les références aux opérations de connexion et aux chemins de stockage privé sont omises.

## 23 décembre, 13h13 — A/B sur le vrai moteur Jass : parité complète, vitesse non répliquée

**Verdict : la représentation int16 est exacte et économise 50 % de mémoire de la table, mais son accélération de calcul isolée ne se transpose pas de manière robuste au moteur.** Copie isolée en lecture seule du dépôt au commit 03c0c0b1532d08d2a262aeb240332c11f6e053d6, 73 fichiers récupérés, build de test local réussi (aucun commit, aucune modification R2, aucun entraînement). Le source original scan_eval.cpp a un hash Git 4eff3f17715b5fcfd1b321088b1dae3eaffd3729, identique au blob distant. Les seules variantes sont dans une copie locale : champ int16, garde de plage exhaustive, libération du tableau int32, chemin gather PF4 et compte des paramètres. Les deux réseaux sont chargés dans le même exécutable avec ou sans MTDP_PACK16 ; le test vérifie explicitement que le chemin int16 est réellement actif. Format sur disque inchangé. Le code de recherche, les captures majoritaires, le trait, la TT, l'historique et la quiescence sont les vrais du moteur. Config de test : JASS_ENDGAME_FEATURES, JASS_KING_MOBILITY, JASS_SCAN_PARITY, JASS_TEMPO_STAGE, JASS_DRAWISH_SCALING et JASS_SCAN_EXACT_EVAL activés, KING_PATTERNS et EGDB externes désactivés ; c'est un build diagnostic exact 120 extras, pas une réplique attestée du binaire de promotion d'août. Compilation C++20 −O3 −march=native, pas de LTO, un seul fil de recherche.

Quatre seeds 41809, 54167, 22813, 75937, 16 racines distinctes chacune, générées en 15–124 demi-coups aléatoires depuis la position initiale par le générateur réel. Toutes avec historique des prédécesseurs, au moins deux coups légaux, 9 racines avec dames. 8 210 visites d'évaluation statique directe identiques. Recherche réelle iterative deepening h≤8, plafond exact 16 000 nœuds/racine, TT fraîche 4 Mio, sans ouverture imposée. Sur 64 racines : meilleur coup (identité Move, y compris ensemble des prises/promotion), score, PV, profondeurs achevée/effective, arrêt, compteur nœuds et appels d'évaluation strictement identiques. Total par bras : **551 449 nœuds et 246 834 appels d'évaluation**, avec ou sans accumulateur. Comparaisons répétées, ordre alterné AB/BA par cohorte. Temps total inclut TT, génération, calcul des indices, extras, recherches ; préparation et chargement des poids exclus (le test n'est pas un benchmark de démarrage).

| Seed | 1re série (5 paires) | Réplication (12 paires) | Réplication CPU | Sans accumulateur (12 paires), CPU |
| --- | ---: | ---: | ---: | ---: |
| 41809 | 0,865 | 1,027 | 1,027 | 1,011 |
| 54167 | 0,891 | 1,042 | 1,041 | 1,002 |
| 22813 | 0,967 | 1,008 | 1,008 | 1,032 |
| 75937 | 1,064 | 1,019 | 1,018 | 1,050 |

Ratios int16/int32 ; <1 est meilleur. Le premier essai semblait positif pour trois seeds, mais la répétition (même suite, 48 appariements) a des médianes de temps CPU et murales légèrement supérieures à 1 partout ; sans accumulateur, même constat. Les variations de durée individuelles sont fortes. **No-go d'intégration pour la vitesse** ; conserver uniquement la preuve de réduction de mémoire sans perte comme option technique (pas de changement du produit). La parité du score et des décisions est confirmée sur le moteur compilé, non une nouvelle preuve de force Elo et non un gain de nœuds.

### Suite mathématique maintenant testable avec le moteur

La preuve de sonde alpha-bêta du 23 décembre 09h est différente : une sonde au seuil n'a besoin que de savoir si le score final atteint le seuil. Pour PJTW v0x203, les extras et le tempo sont constants à état fixé, puis les coefficients de phase sont non négatifs. Pour des intervalles de sommes mg/eg [Lmg,Umg]×[Leg,Ueg], l'interpolation linéaire est monotone dans les deux sommes ; division par scale positif, conversion et saturation restent monotones. L'arrondi floor(x+0,5), la réduction drawish par un facteur positif dépendant du signe et de la position (se raccordant à zéro), et le retournement du POV sont monotones ou antitones connus. Enfin la coupe à ±20000 préserve cet ordre. Il suffit donc d'évaluer les deux coins ordonnés de la boîte avec les mêmes opérations/arrondis du moteur, sans réassocier les flottants (ou avec intervalles arrondis vers l'extérieur si opérations différentes). Cela certifie un prédicat strictement équivalent à évaluation complète ≥ seuil lorsqu'ils donnent la même réponse. Si plusieurs motifs sont omis, utiliser les vrais poids et des bornes conditionnelles indépendantes de la recherche (par exemple min/max par bande et par six trits ; partition figée avant comparaison). Le contraire ne démontre pas une erreur.

Prochaine expérience : instrumentation passive et bornée du Multi-Cut rdepth=1, compter sa fréquence parmi les appels d'évaluation réels sur deux cohortes disjointes ; noter les fenêtres et scores effectifs, respecter les gardes de quiescence/historique/TT/repetition et le fait que le retour fail-soft n'est en général pas substituable. Si l'éligibilité est trop rare au regard du coût, abandonner avant implémentation. Sinon calculer un certificat précis pour les vrais poids, mesurer temps total et décision. Les axes géométriques de MTDP restent ouverts ; ce test ne force aucune campagne Q3.

### Modifications de la copie de test et harness reproductible

```diff
--- scan_eval.hpp.original	2026-12-23 13:08:20.986610979 +0100
+++ src/scan_eval.hpp	2026-12-23 13:08:21.135063696 +0100
@@ -248,7 +248,10 @@
 // format is unchanged (still [pat_mg | pat_eg] blocks) — the loader interleaves.
 struct PatPair { std::int32_t mg = 0, eg = 0; };
 
+struct PatPair16 { std::int16_t mg = 0, eg = 0; };
+
 struct ScanWeights {
+    std::vector<PatPair16> mtdp_pat16;
     std::uint32_t scale = 1000;
     std::vector<PatPair> pat;           // size n_pat, pat[i] = {mg_i, eg_i}
     // B2 V1 — optional in-memory dense compaction (env JASS_DENSE_REMAP=1).
@@ -299,7 +302,7 @@
 
     std::uint32_t scale() const noexcept { return w_.scale; }
     std::size_t   count() const noexcept {
-        return 2 * (w_.pat.size() + NUM_EXTRAS);
+        return 2 * ((w_.mtdp_pat16.empty()?w_.pat.size():w_.mtdp_pat16.size()) + NUM_EXTRAS);
     }
 
 private:
--- scan_eval.cpp.original	2026-12-23 13:08:20.990305092 +0100
+++ src/scan_eval.cpp	2026-12-23 13:08:21.139296321 +0100
@@ -564,6 +564,17 @@
     if (const char* e = std::getenv("JASS_DENSE_REMAP"); e && e[0] == '1') {
         compact_scan_weights(w);
     }
+    if (std::getenv("MTDP_PACK16") != nullptr && w.remap.empty() &&
+            w.remap8.empty() && w.fm_rank == 0) {
+        bool fit = true;
+        for (auto v : w.pat)
+            if(v.mg < -32768 || v.mg > 32767 || v.eg < -32768 || v.eg > 32767) {fit=false;break;}
+        if(fit) {
+            w.mtdp_pat16.reserve(w.pat.size());
+            for(auto v : w.pat) w.mtdp_pat16.push_back({static_cast<std::int16_t>(v.mg), static_cast<std::int16_t>(v.eg)});
+            std::vector<PatPair>().swap(w.pat);
+        }
+    }
     return w;
 }
 
@@ -636,6 +647,16 @@
             smg += pw.mg;
             seg += pw.eg;
         }
+    } else if (!w_.mtdp_pat16.empty()) {
+        for (std::size_t i = 0; i < PF && i < pattern_jass::NUM_PATTERNS; ++i)
+            __builtin_prefetch(&w_.mtdp_pat16[cols[i]]);
+        for (std::size_t i = 0; i < pattern_jass::NUM_PATTERNS; ++i) {
+            if (i + PF < pattern_jass::NUM_PATTERNS)
+                __builtin_prefetch(&w_.mtdp_pat16[cols[i + PF]]);
+            const PatPair16& pw = w_.mtdp_pat16[cols[i]];
+            smg += pw.mg;
+            seg += pw.eg;
+        }
     } else {
         for (std::size_t i = 0; i < PF && i < pattern_jass::NUM_PATTERNS; ++i)
             __builtin_prefetch(&w_.pat[cols[i]]);
```

```cpp
#include "src/scan_eval.hpp"
#include "src/search.hpp"
#include "src/movegen.hpp"
#include "src/tt.hpp"
#include <iostream>
#include <chrono>
#include <random>
#include <vector>
#include <unordered_set>
#include <algorithm>
#include <cstdlib>
using namespace jass;
using namespace std;
struct Sample {Position p;vector<ZobristHash> hist;};
bool same(const SearchResult&a,const SearchResult&b){return a.score==b.score&&a.best_move==b.best_move&&a.pv==b.pv&&a.nodes==b.nodes&&a.eval_calls==b.eval_calls&&a.depth==b.depth&&a.completed_depth==b.completed_depth&&a.effective_depth==b.effective_depth&&a.stop_reason==b.stop_reason&&a.aborted_iteration==b.aborted_iteration;}
int main(int argc,char**argv){
 unsetenv("JASS_DENSE_REMAP");unsetenv("MTDP_PACK16");string err;
 auto rw=scan_eval::load_scan_weights(argv[1],&err);if(!rw||rw->pat.size()!=4251528||!rw->mtdp_pat16.empty()){cerr<<"ref "<<err;return 2;}
 auto ref=make_unique<scan_eval::ScanEvalNetwork>(move(*rw));
 setenv("MTDP_PACK16","1",1);auto pw=scan_eval::load_scan_weights(argv[1],&err);if(!pw||!pw->pat.empty()||pw->mtdp_pat16.size()!=4251528){cerr<<"pack "<<err;return 3;}
 auto packed=make_unique<scan_eval::ScanEvalNetwork>(move(*pw));
 vector<Sample> samples;unordered_set<ZobristHash> seen;int tested=0,kings=0;
 for(unsigned seed:{41809u,54167u,22813u,75937u}){
  mt19937 rng(seed);int n=0;
  while(n<16){Position p=Position::start_position();vector<ZobristHash> hist;int len=15+int(rng()%110);bool fail=false;
   for(int j=0;j<len;j++){if(ref->evaluate(p)!=packed->evaluate(p)){cerr<<"eval differs "<<p.to_fen();return 4;}tested++;MoveList ml;generate_legal_moves(p,ml);if(ml.empty()){fail=true;break;}hist.push_back(p.hash());p=p.after(ml[rng()%ml.size()]);}
   if(fail||!p.whites()||!p.blacks()||seen.contains(p.hash()))continue;MoveList ml;generate_legal_moves(p,ml);if(ml.size()<2)continue;seen.insert(p.hash());samples.push_back({p,hist});n++;if(p.white_kings()||p.black_kings())kings++;}
 }
 cout<<"static_position_visits="<<tested<<" root_count="<<samples.size()<<" roots_with_kings="<<kings<<"\n";
 SearchLimits lim;lim.tt_mb=4;lim.threads=1;lim.max_depth=8;lim.node_limit_mode=NodeLimitMode::Exact;lim.max_nodes=16000;
 vector<SearchResult> baseline;uint64_t nodes=0,evals=0;
 auto one=[&](Sample const&s,scan_eval::ScanEvalNetwork*net){lim.nnue=net;TranspositionTable tt;tt.resize_mb(lim.tt_mb);return search(s.p,lim,tt,s.hist);};
 for(auto&s:samples){auto a=one(s,ref.get()),b=one(s,packed.get());if(!same(a,b)){cerr<<"root differs "<<s.p.to_fen();return 5;}baseline.push_back(a);nodes+=a.nodes;evals+=a.eval_calls;}
 cout<<"unique_search_checks="<<samples.size()<<" nodes_per_arm="<<nodes<<" eval_calls_per_arm="<<evals<<endl;
 for(int g=0;g<4;g++){vector<double> ratios,cpurat;for(int rep=0;rep<12;rep++){double ms[2],cp[2];for(int j=0;j<2;j++){int arm=(j+rep+g)%2;auto st=chrono::steady_clock::now();auto cst=clock();for(int idx=g*16;idx<(g+1)*16;idx++){auto r=one(samples[idx],arm?packed.get():ref.get());if(!same(r,baseline[idx])){cerr<<"timing differs";return 6;}}ms[arm]=chrono::duration<double,milli>(chrono::steady_clock::now()-st).count();cp[arm]=1000.0*(clock()-cst)/CLOCKS_PER_SEC;}double ratio=ms[1]/ms[0];ratios.push_back(ratio);cpurat.push_back(cp[1]/cp[0]);cout<<"cohort="<<g<<" rep="<<rep<<" ref_ms="<<ms[0]<<" packed_ms="<<ms[1]<<" ratio="<<ratio<<" ref_cpu="<<cp[0]<<" packed_cpu="<<cp[1]<<" cpu_ratio="<<cpurat.back()<<endl;}sort(ratios.begin(),ratios.end());sort(cpurat.begin(),cpurat.end());cout<<"cohort="<<g<<" median_ratio="<<ratios[6]<<" median_cpu_ratio="<<cpurat[6]<<endl;}
}

```

## 23 décembre, 17 h — Projection géométrique exacte et premier gain répliqué sur le vrai moteur

Deux expériences indépendantes, sur le moteur compilé à partir du commit Jass 03c0c0b1532d08d2a262aeb240332c11f6e053d6 et les poids CURRICULUM (PJTW brut SHA-256 319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1). Aucun dépôt, poids, paramètre de production ni Q3 modifié.

### 1 — La sonde au seuil Multi-Cut est trop rare

Instrumentation passive de l'appel -negamax(next,rdepth-1,ply+1,-beta,-beta+1) uniquement quand rdepth=1. Dans la quiescence, compter les évaluations calmes et celles où la fenêtre est unitaire, forcing/promotion sont épuisés et sacs_on est faux, après les gardes de menace. La variante plus stricte exige en plus threat_left=sac_left=0. Pas de modification des scores, des retours, du nombre de nœuds, de l'ordre légal, de la TT ni de l'historique.

| Seed (16 racines) | Nœuds | Évaluations | Sondes rdepth=1 | Évals de sonde | Évals pures |
|---|---:|---:|---:|---:|---:|
| 63047 | 227347 | 107005 | 1375 | 788 | 254 |
| 91129 | 258539 | 119425 | 1670 | 994 | 403 |
| Total | 485886 | 226430 | 3045 | 1782 | 657 |

Une sonde interrompue ; 3044 terminées, 580 fail-high. 405 évaluations répondent au garde strict. Toutes les décisions, scores, PV, profondeurs, nœuds et évaluations concordent avec instrumentation désactivée. Paramètres par défaut (qs_sacs et qs_threat_ext actifs, scan_threat_reentry faux), un thread, TT fraîche 4 Mio, profondeur 9, limite stricte 20 000 nœuds/racine, tirage de 15 à 124 demi-coups légaux avec historique.

Même une suppression intégrale des calculs de score dans les 657 feuilles pures n'économiserait que 0,29 % des appels à l'évaluateur sur ces cohortes (0,79 % en comptant toutes les évaluations des sondes). Ce sont des bornes d'opportunité en nombre d'appels, pas des bornes temporelles ni des garanties universelles. **No-go d'implémentation de ce certificat sur cette porte étroite.** La preuve booléenne reste valide dans sa portée ; sa rareté est ici l'obstacle pratique.

### 2 — Théorème de projection géométrique par plans binaires

Pour une coordonnée entière c(q) dans {0,…,9} d'une case jouable q, définir quatre masques M_k = {q : le bit k de c(q) vaut 1}. Pour tout bitboard B, par décomposition binaire et échange de deux sommes finies :

```math
\sum_{q\in B} c(q)=\sum_{k=0}^{3}2^k\,\operatorname{popcount}(B\cap M_k).
```

La preuve est indépendante de tout poids, valeur de recherche, trait ou historique. Elle vaut pour les rangées et colonnes FMJD, et pour n'importe quel sous-ensemble des 50 cases. Le tempo exact est 9|Noirs pions| + somme des rangées blanches − somme des rangées noires. L'asymétrie d'aile exacte est |2 × somme des colonnes − 9|B||. L'ancienne énumération des 9 rangées non nulles des deux couleurs et des 10 colonnes des deux couleurs utilise 38 popcounts (hors comptages matériels) ; les quatre masques de chaque coordonnée ramènent ces sommes à 16, plus les 2 effectifs de pions si non déjà disponibles.

**Deuxième réduction exacte par support géométrique.** Sur un état sans dame, les 100 traits PST de dames, les 8 valeurs de centralité/proximité/mobilité de dames et les 4 traits de présence/surplus de dame sont identiquement nuls. Les 8 autres contributions (effectif, mobilité de pions, équilibre, asymétrie d'aile par camp) suffisent exactement. L'équilibre gauche-droite vaut 2×|B∩gauche|−|B| ; le calcul de mobilité conserve les mêmes décalages et intersections avec les cases vides. En sommant ces huit termes dans l'ordre d'indice originel, on supprime uniquement des ajouts de zéro, sans réassocier les produits ; les entiers géométriques petits sont représentés exactement. La phase, les motifs, l'arrondi, les gardes de nulles et la règle des prises majoritaires ne changent pas. Les positions avec dames prennent le chemin complet. Il ne s'agit pas d'une équivalence minimax entre états distincts ; c'est une factorisation exacte de l'évaluation de coupure, donc de toutes les décisions du moteur déterministe à budget de nœuds fixe si aucun autre effet de bord n'est introduit.

**Test A : plans binaires seuls.** 7 388 visites d'évaluation statique, 64 racines (12 avec dames), 589 597 nœuds/bras, 264 599 appels d'évaluation/bras ; toutes les caractéristiques, valeurs, coups, PV, profondeurs et nœuds concordent. 48 paires de chronométrage : médiane CPU 0,9584, 26/48 plus rapides. Médianes supérieures par cohorte (ratios candidat/témoin) 0,9514 / 1,0228 / 1,0018 / 0,9597. Non robuste seul.

**Test B : plans binaires + support clairsemé sans dame.** Quatre nouvelles seeds 37799,59833,84809,12889 (16 racines chacune), 8 434 visites statiques, 64 racines (18 avec dames), 551 059 nœuds et 251 251 évaluations par bras. Aucun écart. Première mesure libre : médiane CPU 0,9732, 30/48 paires plus rapides ; une cohorte >1. Sur CPU logique 4 fixé par taskset, refaire 48 paires ; puis geler la méthode et la tester sur quatre seeds disjointes 18149,71293,28109,89209 : 6 850 visites statiques, 64 racines (12 avec dames), 671 857 nœuds et 307 061 évaluations par bras.

| Essai | Ratios CPU des 4 cohortes (médiane supérieure) | Médiane des 48 ratios CPU | Paires <1 |
|---|---|---:|---:|
| Plans seuls, libre | 0,951 / 1,023 / 1,002 / 0,960 | 0,958 | 26 |
| Plans + support, libre | 1,005 / 0,968 / 0,994 / 0,972 | 0,973 | 30 |
| Plans + support, CPU 4 | 0,975 / 0,919 / 0,971 / 0,928 | 0,949 | 32 |
| Contrôle disjoint, CPU 4 | 0,924 / 0,977 / 0,977 / 0,932 | 0,931 | 36 |

**Gain observé sur le moteur, à qualité décisionnelle strictement équivalente dans ce contrôle :** les 8 cohortes épinglées donnent toutes une médiane <1. Les 96 paires combinées donnent une médiane CPU 0,934825 (−6,52 %) et murale 0,934775 ; 68/96 plus rapides. Dans les deux ordres A/B séparés, médianes CPU 0,9243 (36/48) et 0,9641 (32/48). Deux suites de racines disjointes, 128 racines, 1 222 916 nœuds/bras, 558 312 évaluations/bras, 15 284 visites statiques : zéro différence de valeurs et coups, PV, profondeur, limite et nombre de nœuds. Ce n'est pas une affirmation de +Elo ; le temps varie, et le témoin utilise la même compilation diagnostique avec une branche de sélection. Le gain est reproduit localement ; **candidat à confirmer en deux binaires distincts sans branche diagnostique**, puis sur autre environnement si possible. Pas de changement en production.

**Reproduction.** Réutiliser la compilation et les poids authentifiés de la section 13 h, sans activer MTDP_PACK16 ; rétablir search.cpp original avant B. Pour A, ne pas appliquer la partie « Dense extras » du diff B, utiliser seeds 15083,76843,40493,27179. Pour la première série B, remplacer les seeds du harness B par 37799,59833,84809,12889. Chaque bras a TT fraîche 4 Mio, un thread, profondeur 8 et limite exacte 16 000 nœuds. Douze répétitions appariées par cohorte, ordre alterné (j+rep+g)%2. Les données de temps sont mesurées en millisecondes avec steady_clock et clock. Commandes : make -j2 ; ./probe poids.raw ; taskset -c 4 ./probe poids.raw. Comparaison numérique avant chronométrage et à chaque répétition.

Diff A1, instrumentation de la fréquence (sur search.cpp original) :

```diff
--- search.cpp.before_multicut	2026-12-23 17:04:44.290672064 +0100
+++ search.cpp.multicut_observe	2026-12-23 17:05:57.732747817 +0100
@@ -34,6 +34,18 @@
 #include <vector>
 
 namespace jass {
+namespace mtdp_observe {
+struct Counts { unsigned long long probes=0,completed=0,scout_evals=0,quiet=0,pure=0,zero_budgets=0,cut=0,stopped_probes=0; };
+thread_local Counts counts;
+thread_local bool enabled=false, active=false;
+void start(bool on) { counts={}; enabled=on; active=false; }
+void report() {
+    const auto &c=counts;
+    std::cout << " probes="<<c.probes<<" completed="<<c.completed<<" scout_evals="<<c.scout_evals
+        <<" quiet="<<c.quiet<<" pure="<<c.pure<<" zero_budgets="<<c.zero_budgets
+        <<" cut="<<c.cut<<" stopped="<<c.stopped_probes;
+}
+}
 
 namespace {
 
@@ -378,6 +390,7 @@
     int eval_leaf(const Position& pos, int ply) const noexcept {
         BD_TIME(eval);
         ++eval_calls;
+        if (mtdp_observe::active) ++mtdp_observe::counts.scout_evals;
         int s;
         if (mlpq_nnue) {
             const auto& acc = (pos.side_to_move() == Color::White)
@@ -714,6 +727,14 @@
         // SACRIFICE (forced reply) or a near PROMOTION. Stand-pat-search those
         // (bounded by forcing_left / promo_left / sac_left). All budgets 0 → return
         // the static eval exactly as before (byte-identical when all qs_* are off).
+        if (mtdp_observe::active) {
+            ++mtdp_observe::counts.quiet;
+            if (beta-alpha==1 && forcing_left<=0 && promo_left<=0 && !sacs_on) {
+                ++mtdp_observe::counts.pure;
+                if (threat_left<=0 && sac_left<=0)
+                    ++mtdp_observe::counts.zero_budgets;
+            }
+        }
         if ((forcing_left <= 0 && promo_left <= 0 && !sacs_on) || stand >= beta)
             return finish(stand, stand >= beta
                 ? "qsearch_stand_pat_beta_cutoff" : "qsearch_stand_pat");
@@ -1219,8 +1240,16 @@
                 if (ply + 1 < static_cast<int>(move_played.size())) {
                     move_played[static_cast<std::size_t>(ply + 1)] = m;
                 }
+                const bool observe=mtdp_observe::enabled && rdepth==1;
+                const bool previous=mtdp_observe::active;
+                if(observe){++mtdp_observe::counts.probes;mtdp_observe::active=true;}
                 const int sc = -negamax(next, rdepth - 1, ply + 1,
                                         -beta, -beta + 1);
+                mtdp_observe::active=previous;
+                if(observe){
+                    if(stopped) ++mtdp_observe::counts.stopped_probes;
+                    else {++mtdp_observe::counts.completed; if(sc>=beta) ++mtdp_observe::counts.cut;}
+                }
                 if (stopped) break;
                 if (sc >= beta && ++cuts >= params.multicut_cuts) {
                     { BD_TIME(path_check); hash_path.pop_back(); }
```

Harness A1 (probe.cpp) :

```cpp
#include "src/scan_eval.hpp"
#include "src/search.hpp"
#include "src/movegen.hpp"
#include "src/tt.hpp"
#include <iostream>
#include <random>
#include <unordered_set>
#include <vector>
#include <cstdlib>
using namespace jass;
using namespace std;
namespace jass::mtdp_observe {void start(bool);void report();}
bool same(const SearchResult&a,const SearchResult&b){return a.score==b.score&&a.best_move==b.best_move&&a.pv==b.pv&&a.nodes==b.nodes&&a.eval_calls==b.eval_calls&&a.depth==b.depth&&a.completed_depth==b.completed_depth&&a.effective_depth==b.effective_depth&&a.stop_reason==b.stop_reason&&a.aborted_iteration==b.aborted_iteration;}
int main(int argc,char**argv){
 unsetenv("MTDP_PACK16");unsetenv("JASS_DENSE_REMAP");
 string err;auto w=scan_eval::load_scan_weights(argv[1],&err);
 if(!w||w->pat.size()!=4251528){cerr<<err;return 2;}
 auto net=make_unique<scan_eval::ScanEvalNetwork>(move(*w));
 SearchLimits lim; lim.nnue=net.get();lim.tt_mb=4;lim.threads=1;lim.max_depth=9;lim.node_limit_mode=NodeLimitMode::Exact;lim.max_nodes=20000;
 auto run=[&](Position const&p, vector<ZobristHash> const&hist,bool on){mtdp_observe::start(on);TranspositionTable tt;tt.resize_mb(lim.tt_mb);return search(p,lim,tt,hist);};
 unordered_set<ZobristHash> seen;
 for(unsigned seed:{63047u,91129u}){
  mt19937 rng(seed);int count=0;
  while(count<16){
    auto p=Position::start_position(); vector<ZobristHash> hist;int len=15+rng()%110;bool fail=false;
    for(int j=0;j<len;j++){MoveList ml;generate_legal_moves(p,ml);if(ml.empty()){fail=true;break;}hist.push_back(p.hash());p=p.after(ml[rng()%ml.size()]);}
    if(fail||!p.whites()||!p.blacks()||seen.contains(p.hash()))continue;
    MoveList ml; generate_legal_moves(p,ml); if(ml.size()<2)continue;
    seen.insert(p.hash());
    auto a=run(p,hist,false),b=run(p,hist,true);if(!same(a,b)){cerr<<"difference "<<p.to_fen();return 3;}
    cout<<"seed="<<seed<<" root="<<count<<" nodes="<<b.nodes<<" evals="<<b.eval_calls<<" depth="<<b.completed_depth; mtdp_observe::report(); cout<<endl; count++;
  }
 }
}
```

Diff B (sur scan_eval.cpp local de 13 h, conserve la branche int16 mais désactivée au runtime) :

```diff
--- scan_eval.cpp.before_bitplanes	2026-12-23 17:05:57.739566963 +0100
+++ src/scan_eval.cpp	2026-12-23 17:06:35.615217418 +0100
@@ -133,15 +133,21 @@
 // (tempo advancement, left/right balance, men skew) become a handful of masked
 // POPCOUNTS instead of a pop_lsb loop over every man each node. Integer sums →
 // BYTE-IDENTICAL to the per-man loops, just far fewer ops in the midgame.
+bool mtdp_bitplanes = false;  // diagnostic single-thread toggle
 struct EvalMasks {
     std::array<Bitboard, 10> row{};
     std::array<Bitboard, 10> col{};
+    std::array<Bitboard, 4> rbits{}, cbits{};
     Bitboard left{0};
     Bitboard right{0};
     EvalMasks() noexcept {
         for (int s = 1; s <= 50; ++s) {
             const Square sq = static_cast<Square>(s);
             const Bitboard bit = Bitboard{1} << square_to_bit(sq);
+            for(int k=0;k<4;++k) {
+                if(row_of(sq)&(1<<k)) rbits[k]|=bit;
+                if(col_of(sq)&(1<<k)) cbits[k]|=bit;
+            }
             row[static_cast<std::size_t>(row_of(sq))] |= bit;
             col[static_cast<std::size_t>(col_of(sq))] |= bit;
             (col_of(sq) < 5 ? left : right) |= bit;
@@ -149,6 +155,10 @@
     }
 };
 const EvalMasks g_emasks;
+int sum_coords(Bitboard b,const std::array<Bitboard,4>& masks) noexcept {
+    return popcount(b&masks[0])+2*popcount(b&masks[1])+
+           4*popcount(b&masks[2])+8*popcount(b&masks[3]);
+}
 
 // Scan's tempo-based game stage : wmg = tempo / 300, tempo = total MEN advancement
 // (Σ white-men row + Σ black-men (9−row)). Both fully-developed sides at the FMJD
@@ -158,7 +168,8 @@
     const Bitboard wm = pos.white_men(), bm = pos.black_men();
     // Σ_white row + Σ_black (9−row) = Σ_r r·(pc(wm&row_r) − pc(bm&row_r)) + 9·pc(bm).
     long tempo = 9L * popcount(bm);
-    for (int r = 1; r < 10; ++r) {
+    if(mtdp_bitplanes) tempo += sum_coords(wm,g_emasks.rbits)-sum_coords(bm,g_emasks.rbits);
+    else     for (int r = 1; r < 10; ++r) {
         tempo += static_cast<long>(r)
                * (popcount(wm & g_emasks.row[static_cast<std::size_t>(r)])
                   - popcount(bm & g_emasks.row[static_cast<std::size_t>(r)]));
@@ -172,7 +183,9 @@
                               - popcount(men & g_emasks.right));
 }
 
-}  // namespace
+ }  // namespace
+
+void mtdp_set_bitplanes(bool on) { mtdp_bitplanes=on; }
 
 int mobility(const Position& pos, Color c) noexcept {
     const Bitboard empty = pos.empties();
@@ -420,6 +433,8 @@
 #ifdef JASS_SCAN_PARITY
     // Scan parity : absolute men-skew (lopsided wings) + king material split.
     auto skew_abs = [](Bitboard men) -> float {
+        if(mtdp_bitplanes)
+            return static_cast<float>(std::abs(2*sum_coords(men,g_emasks.cbits)-9*popcount(men)));
         // Σ(2·col − 9) = Σ_c (2c−9)·popcount(men & col_c). Same integer sum.
         long s = 0;
         for (int c = 0; c < 10; ++c)
@@ -670,6 +685,29 @@
     }
     double pat_mg = static_cast<double>(smg), pat_eg = static_cast<double>(seg);
 
+    double ext_mg=0.0,ext_eg=0.0;
+#if defined(JASS_SCAN_PARITY)
+    if(mtdp_bitplanes && !(pos.black_kings()|pos.white_kings())) {
+        const auto bm=pos.black_men(), wm=pos.white_men();
+        const int nb=popcount(bm),nw=popcount(wm);
+        const auto empty=pos.empties();
+        const int mb=popcount(shift_sw(bm)&empty)+popcount(shift_se(bm)&empty);
+        const int mw=popcount(shift_nw(wm)&empty)+popcount(shift_ne(wm)&empty);
+        const int balb=2*popcount(bm&g_emasks.left)-nb;
+        const int balw=2*popcount(wm&g_emasks.left)-nw;
+        const int skb=std::abs(2*sum_coords(bm,g_emasks.cbits)-9*nb);
+        const int skw=std::abs(2*sum_coords(wm,g_emasks.cbits)-9*nw);
+        const auto add=[&](int i,int x){
+            ext_mg+=static_cast<double>(w_.ext_mg[i])*static_cast<double>(x);
+            ext_eg+=static_cast<double>(w_.ext_eg[i])*static_cast<double>(x);
+        };
+        add(EXTRA_BLACK_MEN,nb); add(EXTRA_WHITE_MEN,nw);
+        add(EXTRA_BLACK_MOB,mb); add(EXTRA_WHITE_MOB,mw);
+        add(EXTRA_BLACK_BAL,balb); add(EXTRA_WHITE_BAL,balw);
+        add(EXTRA_BK_SKEWABS,skb); add(EXTRA_WK_SKEWABS,skw);
+    } else
+#endif
+    {
     // Dense extras (king PST, material, mobility, balance).
     std::array<float, NUM_EXTRAS> extras{};
     compute_extras(pos, extras);
@@ -679,7 +717,6 @@
     // byte-identical (x+0.0 == x) : iterate the king squares (ascending bit →
     // ascending index, black [0..49] then white [50..99]) for the PST one-hots,
     // then the dense tail [100..NUM_EXTRAS). Skips the ~96 zero FMAs per node.
-    double ext_mg = 0.0, ext_eg = 0.0;
     for (Bitboard b = pos.black_kings(); b; ) {
         const std::size_t e =
             static_cast<std::size_t>(EXTRA_BK_PST_BASE + square_to_bit(pop_lsb(b)));
@@ -699,6 +736,7 @@
         ext_eg += static_cast<double>(w_.ext_eg[e]) * x;
     }
 
+    }
     // Phase interpolation : sharpenable ramp (default = legacy stage/40).
 #ifdef JASS_TEMPO_STAGE
     const double wmg = tempo_wmg(pos);            // Scan's man-advancement phase
```

Harness B (seeds de contrôle disjoint) :

```cpp
#include "src/scan_eval.hpp"
#include "src/search.hpp"
#include "src/movegen.hpp"
#include "src/tt.hpp"
#include <iostream>
#include <chrono>
#include <random>
#include <vector>
#include <unordered_set>
#include <algorithm>
#include <cstdlib>
using namespace jass;
using namespace std;
namespace jass::scan_eval {void mtdp_set_bitplanes(bool);}
struct Sample {Position p;vector<ZobristHash> hist;};
bool same(const SearchResult&a,const SearchResult&b){return a.score==b.score&&a.best_move==b.best_move&&a.pv==b.pv&&a.nodes==b.nodes&&a.eval_calls==b.eval_calls&&a.depth==b.depth&&a.completed_depth==b.completed_depth&&a.effective_depth==b.effective_depth&&a.stop_reason==b.stop_reason&&a.aborted_iteration==b.aborted_iteration;}
int main(int argc,char**argv){
 unsetenv("MTDP_PACK16");unsetenv("JASS_DENSE_REMAP");string err;
 auto rw=scan_eval::load_scan_weights(argv[1],&err);if(!rw||rw->pat.size()!=4251528){cerr<<err;return 2;}
 auto ref=make_unique<scan_eval::ScanEvalNetwork>(move(*rw));
 vector<Sample> samples;unordered_set<ZobristHash> seen;int tested=0,kings=0;
 for(unsigned seed:{18149u,71293u,28109u,89209u}){
  mt19937 rng(seed);int n=0;
  while(n<16){Position p=Position::start_position();vector<ZobristHash> hist;int len=15+int(rng()%110);bool fail=false;
   for(int j=0;j<len;j++){
    array<float,scan_eval::NUM_EXTRAS> x,y;
    scan_eval::mtdp_set_bitplanes(false);scan_eval::compute_extras(p,x);auto a=ref->evaluate(p);
    scan_eval::mtdp_set_bitplanes(true);scan_eval::compute_extras(p,y);auto b=ref->evaluate(p);
    if(a!=b||x!=y){cerr<<"eval differs "<<p.to_fen();return 4;}
    tested++;MoveList ml;generate_legal_moves(p,ml);if(ml.empty()){fail=true;break;}hist.push_back(p.hash());p=p.after(ml[rng()%ml.size()]);}
   if(fail||!p.whites()||!p.blacks()||seen.contains(p.hash()))continue;MoveList ml;generate_legal_moves(p,ml);if(ml.size()<2)continue;seen.insert(p.hash());samples.push_back({p,hist});n++;if(p.white_kings()||p.black_kings())kings++;}
 }
 cout<<"static_position_visits="<<tested<<" root_count="<<samples.size()<<" roots_with_kings="<<kings<<"\n";
 SearchLimits lim;lim.tt_mb=4;lim.threads=1;lim.max_depth=8;lim.node_limit_mode=NodeLimitMode::Exact;lim.max_nodes=16000;
 vector<SearchResult> baseline;uint64_t nodes=0,evals=0;
 auto one=[&](Sample const&s,bool mode){scan_eval::mtdp_set_bitplanes(mode);lim.nnue=ref.get();TranspositionTable tt;tt.resize_mb(lim.tt_mb);return search(s.p,lim,tt,s.hist);};
 for(auto&s:samples){auto a=one(s,false),b=one(s,true);if(!same(a,b)){cerr<<"root differs "<<s.p.to_fen();return 5;}baseline.push_back(a);nodes+=a.nodes;evals+=a.eval_calls;}
 cout<<"unique_search_checks="<<samples.size()<<" nodes_per_arm="<<nodes<<" eval_calls_per_arm="<<evals<<endl;
 for(int g=0;g<4;g++){vector<double> ratios,cpurat;for(int rep=0;rep<12;rep++){double ms[2],cp[2];for(int j=0;j<2;j++){int arm=(j+rep+g)%2;auto st=chrono::steady_clock::now();auto cst=clock();for(int idx=g*16;idx<(g+1)*16;idx++){auto r=one(samples[idx],arm);if(!same(r,baseline[idx])){cerr<<"timing differs";return 6;}}ms[arm]=chrono::duration<double,milli>(chrono::steady_clock::now()-st).count();cp[arm]=1000.0*(clock()-cst)/CLOCKS_PER_SEC;}double ratio=ms[1]/ms[0];ratios.push_back(ratio);cpurat.push_back(cp[1]/cp[0]);cout<<"cohort="<<g<<" rep="<<rep<<" ref_ms="<<ms[0]<<" bitplane_ms="<<ms[1]<<" ratio="<<ratio<<" ref_cpu="<<cp[0]<<" bitplane_cpu="<<cp[1]<<" cpu_ratio="<<cpurat.back()<<endl;}sort(ratios.begin(),ratios.end());sort(cpurat.begin(),cpurat.end());cout<<"cohort="<<g<<" median_ratio="<<ratios[6]<<" median_cpu_ratio="<<cpurat[6]<<endl;}
}

```

**Suite.** Vérifier les deux binaires sans branche ni instrumentation à partir du commit épinglé, puis comparer sur des seeds disjointes, coût CPU total, nœuds et sortie complète. Si confirmé, préparer un patch isolé et avant toute intégration au moteur. Continuer en parallèle les théorèmes de quotient décisionnel pour les positions à trois pièces et les relations de réponse forcée ; ne pas confondre conservation exacte de l'évaluation et quotient des décisions.

# 23 décembre 2026 — validation indépendante de la projection géométrique

**Décisions préservées, gain de temps non robuste.** Deux binaires autonomes, issus des mêmes sources, ont été compilés sans branche diagnostique ni expérimentation int16. Sur un contrôle inédit, on ne reproduit pas le gain médian de 6,5 % du précédent test. Le résultat mathématique reste valide ; ne pas intégrer la modification au moteur sur la seule foi de ce gain.

Les quatre seeds (47681, 58627, 74389, 23719) produisent 16 positions chacune, 64 racines distinctes dont 14 avec dame. Des jeux légaux de 15 à 124 demi-coups, historique antérieur conservé. Recherche réelle sous poids CURRICULUM authentiques (SHA-256 raw 319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1), même configuration : depth 8, limite exacte 16 000 nœuds, table de transposition 4 Mio neuve par recherche, un seul thread. Les deux binaires sont des bancs compilés de Jass au commit 03c0c0b1532d08d2a262aeb240332c11f6e053d6 ; baseline utilise scan_eval.cpp et scan_eval.hpp originaux (objets Git 4eff3f17715b5fcfd1b321088b1dae3eaffd3729 et 6876d318466dbffa6a58c209a452e850f7d51c70), candidat modifie uniquement ce premier fichier. Tous autres objets sont partagés entre les deux liens. Aucun code de production modifié.

Les reçus complets de recherche sont textuellement identiques (meilleur coup, captures en ensemble, promotion, variante principale, score, profondeur effective/terminée, motif d'arrêt, nœuds et appels d'évaluation) sur chaque racine et lors de chaque répétition. 637 128 nœuds et 287 211 appels d'évaluation par bras. Le hash de contrôle sur 6 046 visites statiques des vecteurs de caractéristiques et scores est identique (16992708549528599591) ; il s'agit d'une empreinte, distincte de la comparaison exhaustive directe précédente.

| CPU épinglé | Paires | Ratio CPU médian | Ratio temps réel médian | Ratio CPU total | Paires favorables |
|---|---:|---:|---:|---:|---:|
| 4 | 48 | 1,0012 | 0,9817 | 0,9850 | 24 |
| 5 | 48 | 0,9779 | 0,9803 | 0,9477 | 28 |
| Ensemble | 96 | 0,9858 | 0,9803 | 0,9679 | 52 |

Ratios candidat/témoin, inférieur à un favorable. Intel Xeon Platinum 8573C, deux processus persistants initialisés et échauffés avant mesures, ordre A/B alterné par cohorte et répétition. Les médianes CPU des quatre cohortes sur CPU4 sont 1,0949 ; 1,0151 ; 0,9296 ; 0,9198 ; sur CPU5, 1,0187 ; 0,9316 ; 0,9265 ; 1,0072. Ainsi 52/96 paires favorables, médiane globale −1,42 %, somme pondérée des temps −3,21 % ; un sous-groupe ralentit. Ne pas interpréter la somme comme une accélération garantie ni la répétition des mêmes 64 racines comme 128 nouvelles positions.

**Conclusion.** Le test confirme l'exactitude de la factorisation mais pas un gain robuste à la recherche complète. Le précédent −6,5 % était un résultat du même binaire avec bascule diagnostique ; la validation indépendante plus stricte est le critère pertinent avant intégration. Le patch isolé est conservé comme candidat. Prochaine direction théorique : signature score-blind raffinée à trois pièces et critères de réponse forcée, en favorisant des preuves qui réduisent le nombre de recherches plutôt que seulement les opérations d'évaluation.

## Reproduction — modification isolée

Compiler avec g++ -std=c++20 -O3 -march=native -pthread, les macros JASS_ENDGAME_FEATURES=1, JASS_KING_MOBILITY=1, JASS_SCAN_PARITY=1, JASS_TEMPO_STAGE=1, JASS_DRAWISH_SCALING=1, JASS_SCAN_EXACT_EVAL=1 ; inclure src, renommer load_eval_network en load_eval_network_base dans l'unité scan_eval.cpp. Même Makefile qu'au test précédent. Compiler toutes les unités avec les en-têtes originaux, lier probe_base ; appliquer le diff, recompiler seulement scan_eval.cpp, relier probe_candidate. Reproduire en présence du fichier CURRICULUM raw (authentifier son SHA-256). Les empreintes des binaires dans cet environnement sont afa4f30ceb21ad6dc710f46eb9af80d7ff7cd1d58657eb569032b153a28364e6 et 7f6da4d83b475e272b4fc82f2b65635e32ac0b0c37a401a61ed65c9b5d9595ca.

```diff
--- scan_eval.cpp.baseline	2026-12-23 18:41:24.841220213 +0100
+++ scan_eval.cpp.candidate	2026-12-23 18:40:32.123218357 +0100
@@ -136,12 +136,17 @@
 struct EvalMasks {
     std::array<Bitboard, 10> row{};
     std::array<Bitboard, 10> col{};
+    std::array<Bitboard, 4> rbits{}, cbits{};
     Bitboard left{0};
     Bitboard right{0};
     EvalMasks() noexcept {
         for (int s = 1; s <= 50; ++s) {
             const Square sq = static_cast<Square>(s);
             const Bitboard bit = Bitboard{1} << square_to_bit(sq);
+            for(int k=0;k<4;++k) {
+                if(row_of(sq)&(1<<k)) rbits[k]|=bit;
+                if(col_of(sq)&(1<<k)) cbits[k]|=bit;
+            }
             row[static_cast<std::size_t>(row_of(sq))] |= bit;
             col[static_cast<std::size_t>(col_of(sq))] |= bit;
             (col_of(sq) < 5 ? left : right) |= bit;
@@ -149,6 +154,11 @@
     }
 };
 const EvalMasks g_emasks;
+int sum_coords(Bitboard b,const std::array<Bitboard,4>& masks) noexcept {
+    return popcount(b&masks[0])+2*popcount(b&masks[1])+
+           4*popcount(b&masks[2])+8*popcount(b&masks[3]);
+}
+
 
 // Scan's tempo-based game stage : wmg = tempo / 300, tempo = total MEN advancement
 // (Σ white-men row + Σ black-men (9−row)). Both fully-developed sides at the FMJD
@@ -158,11 +168,7 @@
     const Bitboard wm = pos.white_men(), bm = pos.black_men();
     // Σ_white row + Σ_black (9−row) = Σ_r r·(pc(wm&row_r) − pc(bm&row_r)) + 9·pc(bm).
     long tempo = 9L * popcount(bm);
-    for (int r = 1; r < 10; ++r) {
-        tempo += static_cast<long>(r)
-               * (popcount(wm & g_emasks.row[static_cast<std::size_t>(r)])
-                  - popcount(bm & g_emasks.row[static_cast<std::size_t>(r)]));
-    }
+    tempo += sum_coords(wm,g_emasks.rbits)-sum_coords(bm,g_emasks.rbits);
     const double w = static_cast<double>(tempo) / 300.0;
     return w < 0.0 ? 0.0 : (w > 1.0 ? 1.0 : w);
 }
@@ -420,12 +426,7 @@
 #ifdef JASS_SCAN_PARITY
     // Scan parity : absolute men-skew (lopsided wings) + king material split.
     auto skew_abs = [](Bitboard men) -> float {
-        // Σ(2·col − 9) = Σ_c (2c−9)·popcount(men & col_c). Same integer sum.
-        long s = 0;
-        for (int c = 0; c < 10; ++c)
-            s += static_cast<long>(2 * c - 9)
-               * popcount(men & g_emasks.col[static_cast<std::size_t>(c)]);
-        return static_cast<float>(s < 0 ? -s : s);
+        return static_cast<float>(std::abs(2*sum_coords(men,g_emasks.cbits)-9*popcount(men)));
     };
     out[EXTRA_BK_SKEWABS] = skew_abs(pos.black_men());
     out[EXTRA_WK_SKEWABS] = skew_abs(pos.white_men());
@@ -649,6 +650,29 @@
     }
     double pat_mg = static_cast<double>(smg), pat_eg = static_cast<double>(seg);
 
+    double ext_mg=0.0,ext_eg=0.0;
+#if defined(JASS_SCAN_PARITY)
+    if(!(pos.black_kings()|pos.white_kings())) {
+        const auto bm=pos.black_men(), wm=pos.white_men();
+        const int nb=popcount(bm),nw=popcount(wm);
+        const auto empty=pos.empties();
+        const int mb=popcount(shift_sw(bm)&empty)+popcount(shift_se(bm)&empty);
+        const int mw=popcount(shift_nw(wm)&empty)+popcount(shift_ne(wm)&empty);
+        const int balb=2*popcount(bm&g_emasks.left)-nb;
+        const int balw=2*popcount(wm&g_emasks.left)-nw;
+        const int skb=std::abs(2*sum_coords(bm,g_emasks.cbits)-9*nb);
+        const int skw=std::abs(2*sum_coords(wm,g_emasks.cbits)-9*nw);
+        const auto add=[&](int i,int x){
+            ext_mg+=static_cast<double>(w_.ext_mg[i])*static_cast<double>(x);
+            ext_eg+=static_cast<double>(w_.ext_eg[i])*static_cast<double>(x);
+        };
+        add(EXTRA_BLACK_MEN,nb); add(EXTRA_WHITE_MEN,nw);
+        add(EXTRA_BLACK_MOB,mb); add(EXTRA_WHITE_MOB,mw);
+        add(EXTRA_BLACK_BAL,balb); add(EXTRA_WHITE_BAL,balw);
+        add(EXTRA_BK_SKEWABS,skb); add(EXTRA_WK_SKEWABS,skw);
+    } else
+#endif
+    {
     // Dense extras (king PST, material, mobility, balance).
     std::array<float, NUM_EXTRAS> extras{};
     compute_extras(pos, extras);
@@ -658,7 +682,6 @@
     // byte-identical (x+0.0 == x) : iterate the king squares (ascending bit →
     // ascending index, black [0..49] then white [50..99]) for the PST one-hots,
     // then the dense tail [100..NUM_EXTRAS). Skips the ~96 zero FMAs per node.
-    double ext_mg = 0.0, ext_eg = 0.0;
     for (Bitboard b = pos.black_kings(); b; ) {
         const std::size_t e =
             static_cast<std::size_t>(EXTRA_BK_PST_BASE + square_to_bit(pop_lsb(b)));
@@ -678,6 +701,7 @@
         ext_eg += static_cast<double>(w_.ext_eg[e]) * x;
     }
 
+    }
     // Phase interpolation : sharpenable ramp (default = legacy stage/40).
 #ifdef JASS_TEMPO_STAGE
     const double wmg = tempo_wmg(pos);            // Scan's man-advancement phase
```

## Banc de contrôle (probe.cpp)

```cpp
#include "src/scan_eval.hpp"
#include "src/search.hpp"
#include "src/movegen.hpp"
#include "src/tt.hpp"
#include <iostream>
#include <chrono>
#include <random>
#include <vector>
#include <unordered_set>
#include <algorithm>
#include <cstdlib>
#include <cstring>
#include <iomanip>
#include <sstream>
using namespace jass;using namespace std;
struct Sample {Position p;vector<ZobristHash> hist;};
uint64_t digest=14695981039346656037ULL;
void mix(uint64_t x){digest^=x;digest*=1099511628211ULL;}
void moveout(ostream& os,Move m){os<<int(m.from)<<','<<int(m.to)<<','<<int(m.num_captures)<<','<<m.promotes<<','<<m.captured;}
string receipt(SearchResult const&r){ostringstream o;o<<r.score<<' '<<r.depth<<' '<<r.completed_depth<<' '<<r.effective_depth<<' '<<int(r.stop_reason)<<' '<<r.aborted_iteration<<' '<<r.nodes<<' '<<r.eval_calls<<' ';moveout(o,r.best_move);for(auto m:r.pv){o<<' ';moveout(o,m);}return o.str();}
int main(int argc,char**argv){
 unsetenv("MTDP_PACK16");unsetenv("JASS_DENSE_REMAP");string err;
 auto rw=scan_eval::load_scan_weights(argv[1],&err);if(!rw||rw->pat.size()!=4251528){cerr<<err;return 2;}
 auto ref=make_unique<scan_eval::ScanEvalNetwork>(move(*rw));
 vector<Sample> samples;unordered_set<ZobristHash> seen;int tested=0,kings=0;
 for(unsigned seed:{47681u,58627u,74389u,23719u}){
  mt19937 rng(seed);int n=0;
  while(n<16){Position p=Position::start_position();vector<ZobristHash> hist;int len=15+int(rng()%110);bool fail=false;
   for(int j=0;j<len;j++){
    array<float,scan_eval::NUM_EXTRAS> x;scan_eval::compute_extras(p,x);
    mix(p.hash());mix(static_cast<uint64_t>(ref->evaluate(p)));
    for(float a:x){uint32_t u;memcpy(&u,&a,4);mix(u);}
    tested++;MoveList ml;generate_legal_moves(p,ml);if(ml.empty()){fail=true;break;}hist.push_back(p.hash());p=p.after(ml[rng()%ml.size()]);}
   if(fail||!p.whites()||!p.blacks()||seen.contains(p.hash()))continue;MoveList ml;generate_legal_moves(p,ml);if(ml.size()<2)continue;seen.insert(p.hash());samples.push_back({p,hist});n++;if(p.white_kings()||p.black_kings())kings++;}
 }
 cout<<"STATIC "<<tested<<" "<<samples.size()<<" "<<kings<<" "<<digest<<endl;
 SearchLimits lim;lim.tt_mb=4;lim.threads=1;lim.max_depth=8;lim.node_limit_mode=NodeLimitMode::Exact;lim.max_nodes=16000;lim.nnue=ref.get();
 auto one=[&](Sample const&s){TranspositionTable tt;tt.resize_mb(lim.tt_mb);return search(s.p,lim,tt,s.hist);};
 vector<string> expected;
 uint64_t nodes=0,evals=0;
 for(auto&s:samples){auto r=one(s);auto z=receipt(r);expected.push_back(z);cout<<"ROOT "<<s.p.hash()<<" "<<z<<'\n';nodes+=r.nodes;evals+=r.eval_calls;}
 cout<<"READY "<<nodes<<" "<<evals<<endl;
 for(int g;cin>>g;){if(g<0||g>=4)return 0;auto st=chrono::steady_clock::now();auto cst=clock();vector<SearchResult> results;results.reserve(16);for(int idx=g*16;idx<(g+1)*16;idx++)results.push_back(one(samples[idx]));
 double cp=1000.0*(clock()-cst)/CLOCKS_PER_SEC;
 double wall=chrono::duration<double,milli>(chrono::steady_clock::now()-st).count();
 for(int j=0;j<16;j++)if(receipt(results[j])!=expected[g*16+j]){cerr<<"timing differs";return 6;}
 cout<<"TIME "<<g<<" "<<setprecision(10)<<cp<<" "<<wall<<endl;
 }
}
```

## Alternance A/B (run_ab.py)

```python
import subprocess,sys,statistics,json
from pathlib import Path
cores=[4,5]
for core in cores:
    procs=[subprocess.Popen(['taskset','-c',str(core),'./probe_'+arm,'../curriculum.pjtw.raw'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1) for arm in ['base','candidate']]
    def preamble(p):
        res=[]
        while True:
            l=p.stdout.readline()
            if not l: raise RuntimeError(f'exit {p.poll()}')
            res.append(l)
            if l.startswith('READY '): return res
    try:
        a,b=[preamble(p) for p in procs]
        Path(f'receipts_base_{core}.txt').write_text(''.join(a));Path(f'receipts_candidate_{core}.txt').write_text(''.join(b))
        assert a==b, 'Mismatch in feature/evaluation digest or root decision receipt'
        print('PARITY',core,a[0].strip(),a[-1].strip(),flush=True)
        rs=[]
        for rep in range(12):
            for g in range(4):
                t=[None,None]
                order=(rep+g+core)%2
                for arm in [order,1-order]:
                    p=procs[arm];p.stdin.write(f'{g}\n');p.stdin.flush()
                    l=p.stdout.readline().split()
                    assert l[:2]==['TIME',str(g)],l
                    t[arm]=list(map(float,l[2:]))
                row={'core':core,'g':g,'rep':rep,'first':order,'base_cpu':t[0][0],'cand_cpu':t[1][0],'base_wall':t[0][1],'cand_wall':t[1][1],'cpu_ratio':t[1][0]/t[0][0],'wall_ratio':t[1][1]/t[0][1]}
                rs.append(row);print(json.dumps(row),flush=True)
        def report(rows):
            return {'n':len(rows),'cpu_median':statistics.median(r['cpu_ratio'] for r in rows),'wall_median':statistics.median(r['wall_ratio'] for r in rows),'wins':sum(r['cpu_ratio']<1 for r in rows),'total_cpu_ratio':sum(r['cand_cpu'] for r in rows)/sum(r['base_cpu'] for r in rows)}
        print('SUMMARY',core,report(rs),'groups',[report([r for r in rs if r['g']==g]) for g in range(4)],'orders',[report([r for r in rs if r['first']==order]) for order in range(2)],flush=True)
        Path(f'times_{core}.json').write_text(json.dumps(rs,indent=2))
    finally:
        for p in procs:
            try: p.stdin.write('-1\n');p.stdin.flush();p.wait(timeout=5)
            except Exception: p.kill()
```

## Données de mesure (ms)

```csv
core,cohorte,repetition,premier_bras_0_base_1_candidat,base_cpu,candidat_cpu,base_wall,candidat_wall
4,0,0,0,249,298.727,249.057914,298.72465
4,1,0,1,461.487,330.433,477.704392,330.43969
4,2,0,0,517.246,341.787,517.369177,341.796183
4,3,0,1,255.366,253.039,255.465846,253.075866
4,0,1,1,452.039,454.825,467.547306,454.832942
4,1,1,0,326.071,263.737,326.095004,263.74796
4,2,1,1,328.289,241.063,328.357567,241.077803
4,3,1,0,265.836,397.84,265.84357,418.780502
4,0,2,0,268.449,250.3,268.512224,250.292969
4,1,2,1,279.132,264.911,279.77204,264.949912
4,2,2,0,317.604,278.115,317.720042,278.125047
4,3,2,1,278.691,213.209,299.848173,213.225345
4,0,3,1,306.66,378.531,306.689849,378.64894
4,1,3,0,415.708,252.569,415.813379,252.639538
4,2,3,1,240.163,239.239,240.17642,239.2562
4,3,3,0,321.66,226.803,350.012354,226.795998
4,0,4,0,273.794,299.495,274.730589,303.681806
4,1,4,1,278.116,296.471,278.129337,296.461533
4,2,4,0,310.811,364.611,310.82437,402.92821
4,3,4,1,245.62,235.876,245.663606,235.868448
4,0,5,1,329.957,514.083,330.006873,514.195318
4,1,5,0,275.069,374.573,275.07959,396.324145
4,2,5,1,383.562,340.785,383.623469,340.814769
4,3,5,0,248.823,207.806,248.853154,207.817216
4,0,6,0,228.692,262.918,228.704111,263.848956
4,1,6,1,351.898,255.424,361.341326,255.438635
4,2,6,0,274.346,235.897,274.380785,235.967735
4,3,6,1,214.002,188.945,213.996957,188.940639
4,0,7,1,202.33,220.254,202.385498,220.270069
4,1,7,0,243.361,264.689,243.386098,275.185476
4,2,7,1,281.867,335.46,281.901468,344.858115
4,3,7,0,253.521,196.617,253.513014,196.613347
4,0,8,0,222.576,213.066,222.589495,213.079118
4,1,8,1,244.439,247.618,255.659321,247.609366
4,2,8,0,640.981,287.543,657.656081,287.564894
4,3,8,1,230.301,220.323,230.343539,220.316142
4,0,9,1,242.333,250.504,242.326486,250.516597
4,1,9,0,291.886,296.917,291.87777,302.642432
4,2,9,1,281.643,326.314,281.635944,326.304351
4,3,9,0,260.45,384.093,260.458337,384.095467
4,0,10,0,277.387,304.022,277.381094,315.938239
4,1,10,1,235.513,268.693,235.544799,268.728281
4,2,10,0,254.985,271.227,254.97805,271.237888
4,3,10,1,199.362,215.031,199.356349,215.041278
4,0,11,1,325.054,594.454,325.079642,623.159206
4,1,11,0,249.031,303.032,249.024994,303.074407
4,2,11,1,281.969,273.733,281.96126,273.760506
4,3,11,0,239.305,208.542,239.297827,208.537705
5,0,0,1,213.978,217.489,213.977796,217.50275
5,1,0,0,229.924,227.384,229.933536,227.429763
5,2,0,1,309.393,239.174,309.43326,240.907865
5,3,0,0,390.268,208.404,390.318463,208.420261
5,0,1,0,238.089,230.494,238.095568,230.487666
5,1,1,1,308.531,243.152,318.768837,243.178404
5,2,1,0,265.239,312.827,265.244265,312.816759
5,3,1,1,204.244,205.634,204.255694,205.646843
5,0,2,1,221.345,226.065,221.340008,226.07027
5,1,2,0,229.889,222.288,229.996651,222.785666
5,2,2,1,239.957,244.558,239.952888,250.485665
5,3,2,0,191.563,192.035,191.68325,192.041717
5,0,3,0,199.793,195.049,199.857183,195.10368
5,1,3,1,245.746,210.599,245.949104,210.638203
5,2,3,0,231.563,240.22,231.586918,242.137916
5,3,3,1,219.864,182.764,219.881508,182.771087
5,0,4,1,205.294,214.705,205.374934,217.240437
5,1,4,0,222.814,217.84,222.826488,217.868802
5,2,4,1,243.322,221.244,257.844908,221.960432
5,3,4,0,190.972,202.505,191.458018,209.417676
5,0,5,0,211.83,250.873,211.889309,251.193056
5,1,5,1,272.8,238.078,272.826832,238.090621
5,2,5,0,392.808,358.633,392.901897,358.683014
5,3,5,1,211.499,249.705,211.519289,256.757981
5,0,6,1,237.69,213.922,237.738893,214.040045
5,1,6,0,271.069,242.939,271.140499,242.978162
5,2,6,1,259.386,243.837,259.414834,243.891419
5,3,6,0,201.713,203.231,201.727404,206.438082
5,0,7,0,196.028,200.529,196.044902,200.609092
5,1,7,1,273.535,235.402,273.590973,235.40518
5,2,7,0,480.733,283.906,480.844617,283.929986
5,3,7,1,195.857,232.98,195.914848,240.020384
5,0,8,1,220.654,196.581,220.686528,196.696826
5,1,8,0,226.925,222.984,226.941722,223.036272
5,2,8,1,257.732,259.531,257.837855,259.658344
5,3,8,0,205.372,200.864,205.379035,204.185981
5,0,9,0,223.254,320.9,223.319878,320.97657
5,1,9,1,255.143,373.758,255.165928,373.782567
5,2,9,0,271.209,245.783,271.277449,245.80401
5,3,9,1,209.715,217.231,215.863415,217.244911
5,0,10,1,207.91,212.264,208.115251,212.298163
5,1,10,0,282.577,280.966,282.581242,281.022749
5,2,10,1,307.883,231.761,307.873341,231.764559
5,3,10,0,225.21,233.553,225.256694,246.354851
5,0,11,0,234.315,212.86,234.38693,212.879926
5,1,11,1,281.433,229.258,281.518043,229.266096
5,2,11,0,321.577,304.788,321.636301,304.799299
5,3,11,1,268.588,226.528,270.677125,226.532152
```

# 23 décembre 2026, 20h57 — cumul des optimisations exactes (premier factoriel 2×2)

Sur quatre exécutables indépendants, combinaison géométrie + stockage int16 : **−4,25 % de temps CPU en médiane**, −4,69 % de temps écoulé en médiane, 46/64 blocs de mesures favorables. En revanche, la somme des temps CPU baisse de seulement 1,50 % (temps écoulé cumulé −2,00 %) ; le témoin géométrie seule réduit la somme CPU de 2,88 %. Il n'est donc pas encore démontré que la combinaison est préférable en temps total. Effet mesuré, pas addition de pourcentages.

Protocole : même commit 03c0c0b1532d08d2a262aeb240332c11f6e053d6, poids CURRICULUM authentifiés, −O3 −march=native, macros du test indépendant précédent. 64 positions inédites (4 seeds 35617, 81671, 93463, 17839, 16 racines/seed, historique préservé, 15 avec dames), profondeur 8, limite exacte 16 000 nœuds, TT 4 Mio neuve par recherche, un thread. Chaque bras est compilé séparément, sans interrupteur expérimental à l'exécution ; le bras int16 et le combiné n'activent la compression que si toutes les valeurs tiennent et qu'il n'y a pas de remappage ou FM. Le harnais exige une table int16 de 4 251 528 paires et une table int32 vide dans les bras comprimés. Géométrie seule = patch de la validation indépendante ; combinaison = fusion sans conflit des deux patches. Ordres Williams équilibrés 0132/1203/2310/3021, 8 répétitions × 4 cohortes sur CPU 4 puis CPU 5, quatre processus persistants et un seul bras chronométré à la fois.

Parité stricte : 6 745 visites statiques, empreinte FNV des caractéristiques et évaluations 15450013268660076000 ; 568 023 nœuds et 257 864 évaluations par bras. Les 8 fichiers de reçus (4 bras × 2 CPU) sont byte-identiques, SHA-256 e69878619d4360c6b0cd20c88156475fcf2454b2764832cddce46a3a77f33b4e. Scores, coups complets, variation principale, profondeur, motifs d'arrêt et nombres de nœuds/évaluations identiques ; le harnais vérifie aussi chaque répétition.

Mesures CPU, médiane des ratios candidat/témoin, ratio des sommes et nombre de blocs favorables :

- A géométrie : 0,98720 ; 0,97117 ; 35/64.

- B int16 : 0,99520 ; 0,99689 ; 35/64.

- A+B : 0,95752 ; 0,98496 ; 46/64.

- A+B par cœur : médiane 0,96944 (CPU 4), 0,93632 (CPU 5). Par cohorte : 0,96154 / 0,92097 / 0,90692 / 0,97390. Médiane du ratio d'interaction (T_AB×T_0)/(T_A×T_B) = 0,95358 : signal d'interaction favorable mais pas encore une estimation robuste. La somme CPU combinée est défavorable dans les cohortes 0 et 3. 

Décision : conserver A, B et A+B dans le portefeuille. Le test soutient l'hypothèse de cumul, sans prouver une accélération générale ni une amélioration de force à budget temps fixe. Répliquer sur seeds disjointes et, idéalement, autre machine ; continuer les réductions du nombre de nœuds via équivalences décisionnelles. Aucun changement dans le dépôt de production.

## Données de mesure (ms, ordre 0=témoin, 1=A, 2=B, 3=A+B)

```csv
core,g,rep,order,cpu_base,wall_base,cpu_geo,wall_geo,cpu_int16,wall_int16,cpu_combined,wall_combined
4,0,0,0132,182.968,182.99941,203.705,203.713644,182.08,182.07808,177.904,177.93687
4,1,0,1203,261.499,261.540687,202.168,202.197449,215.623,215.629259,301.021,307.644064
4,2,0,2310,295.525,295.633665,196.493,196.486726,206.151,206.154423,197.164,197.199944
4,3,0,3021,260.038,260.037204,259.746,260.905993,263.231,263.269587,196.717,196.710702
4,0,1,1203,243.752,263.439633,297.174,313.591571,209.657,209.650944,233.396,233.413708
4,1,1,2310,219.994,220.115424,233.43,233.439675,246.506,246.497715,239.899,239.922786
4,2,1,3021,344.157,357.860636,213.234,213.284873,223.322,223.480122,221.065,221.076574
4,3,1,0132,214.006,214.043901,302.848,302.890178,231.307,231.33202,286.585,286.731357
4,0,2,2310,195.501,195.511382,256.045,256.12381,229.983,229.992147,363.414,377.506297
4,1,2,3021,228.732,228.725716,209.495,209.489539,264.83,265.758124,204.47,204.464429
4,2,2,0132,214.865,214.874344,235.469,245.095013,227.526,227.594675,217.311,217.322618
4,3,2,1203,207.359,207.352274,183.414,183.408376,212.419,212.423272,191.467,191.478342
4,0,3,3021,190.275,190.268592,187.257,187.405563,182.66,182.79242,170.606,170.662072
4,1,3,0132,293.828,308.208114,200.922,200.993896,207.898,207.942504,215.035,215.047357
4,2,3,1203,196.433,196.453296,218.178,218.191941,199.838,199.921,217.36,217.39078
4,3,3,2310,200.173,200.191869,207.701,207.797164,242.141,242.185343,266.027,282.772733
4,0,4,0132,183.821,183.832328,175.3,175.295904,179.842,179.887759,176.861,176.856122
4,1,4,1203,208.331,208.324628,191.794,191.788983,204.41,204.419809,244.076,253.651287
4,2,4,2310,212.354,212.347668,198.518,198.527686,305.645,305.666168,192.992,192.986429
4,3,4,3021,183.049,183.071408,181.101,181.113111,178.992,178.98572,174.379,174.405802
4,0,5,1203,197.728,197.764785,181.188,181.184195,218.786,224.315416,196.705,196.726595
4,1,5,2310,199.415,199.43708,209.088,209.080746,197.231,197.263015,194.006,194.021198
4,2,5,3021,205.894,205.903381,241.652,257.568807,219.969,219.962642,198.805,198.800558
4,3,5,0132,202.127,202.186251,193.382,193.376244,256.611,256.601629,216.754,216.764056
4,0,6,2310,204.562,204.555396,191.263,191.271025,305.732,332.013881,200.187,200.182896
4,1,6,3021,230.679,355.056425,198.051,198.046261,228.928,228.934103,211.398,241.175229
4,2,6,0132,197.631,197.635962,202.468,202.478678,211.872,211.880531,191.021,191.015238
4,3,6,1203,206.807,206.826928,200.182,200.178015,194.733,194.789298,247.391,272.751696
4,0,7,3021,224.428,224.442664,221.072,221.090666,230.147,230.164596,239.232,239.23933
4,1,7,0132,231.759,231.768987,213.388,213.382793,213.999,214.041464,193.891,193.88512
4,2,7,1203,237.991,237.983729,295.982,306.934292,219.768,219.804328,203.77,203.764497
4,3,7,2310,234.654,234.646431,217.393,217.385798,233.605,233.613389,263.78,263.78864
5,0,0,1203,174.594,174.624928,238.111,244.010984,175.208,175.208222,312.184,312.205294
5,1,0,2310,206.835,206.828459,236.351,236.343935,199.859,199.852549,190.275,190.531049
5,2,0,3021,237.145,243.387542,206.743,206.737206,200.933,200.928024,195.937,195.94485
5,3,0,0132,183.337,183.332035,185.188,185.197678,172.892,173.128566,175.55,175.54422
5,0,1,2310,181.095,181.105654,187.736,187.730462,171.668,171.663231,169.076,169.072662
5,1,1,3021,195.993,195.986591,201.144,201.137432,209.803,209.796255,224.543,230.79734
5,2,1,0132,217.101,217.108776,216.485,216.60979,199.635,199.628252,187.581,187.575874
5,3,1,1203,201.647,207.977859,177.525,177.568522,184.158,184.192499,195.52,195.553736
5,0,2,3021,197.294,198.94914,169.971,170.133289,191.337,191.427679,175.037,175.030894
5,1,2,0132,248.494,248.843372,203.975,203.994292,227.918,228.007096,229.112,229.13019
5,2,2,1203,218.839,218.89429,252.455,257.406273,220.014,220.032822,206.626,206.683538
5,3,2,2310,190.353,190.403833,178.476,178.470107,196.142,196.212166,178.744,178.754308
5,0,3,0132,174.718,174.710998,182.221,182.232619,204.595,206.877305,166.383,166.57929
5,1,3,1203,202.06,202.274623,203.373,203.416341,195.199,195.215454,195.812,195.920445
5,2,3,2310,199.566,199.707229,200.679,200.694908,196.799,196.828618,180.127,180.146917
5,3,3,3021,240.765,240.82044,175.347,175.37352,185.029,185.048745,323.643,331.292227
5,0,4,1203,202.733,202.809119,190.875,190.929671,185.216,185.287247,292.486,292.498702
5,1,4,2310,219.999,219.993627,238.047,243.429108,207.829,207.948659,189.268,189.319733
5,2,4,3021,209.334,209.37934,206.077,206.100486,289.348,289.407865,275.311,275.303624
5,3,4,0132,215.143,215.172287,180.169,181.199485,246.683,256.061948,175.232,175.533435
5,0,5,2310,238.146,238.287555,167.568,167.635054,187.462,187.456774,176.233,176.253942
5,1,5,3021,292.277,292.329983,228.614,228.762838,276.782,276.862141,232.868,232.95037
5,2,5,0132,218.363,226.753124,208.777,208.808459,205.989,206.03224,178.974,178.991311
5,3,5,1203,178.737,178.762208,178.935,179.017813,186.12,186.187544,174.837,174.832306
5,0,6,3021,193.75,193.800313,199.815,210.092697,175.924,175.944288,167.275,167.316229
5,1,6,0132,207.656,207.69932,195.052,195.068849,206.765,206.784485,183.537,183.607019
5,2,6,1203,202.486,202.502586,206.838,206.900275,201.524,201.540145,183.254,183.323647
5,3,6,2310,173.943,173.994845,189.474,189.680351,192.762,192.792771,173.863,181.593418
5,0,7,0132,171.772,171.767355,180.473,180.515452,181.586,181.598838,165.064,165.085765
5,1,7,1203,198.255,198.359464,204.029,204.077933,204.926,204.944235,199.645,199.702257
5,2,7,2310,194.554,194.54839,188.061,188.076642,203.873,208.283068,188.616,188.660033
5,3,7,3021,189.506,189.557195,194.5,194.520458,214.887,214.91731,173.666,173.677653
```

## Script de comparaison et patch int16

```text
import subprocess, statistics as st, json
from pathlib import Path
arms=['base','geo','int16','combined']
# balanced Williams order for each of the four cohorts
orders=[[0,1,3,2],[1,2,0,3],[2,3,1,0],[3,0,2,1]]
allrows=[]
for core in [4,5]:
    ps=[subprocess.Popen(['taskset','-c',str(core),'./probe_'+arm,'../curriculum.pjtw.raw'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1) for arm in arms]
    def preamble(p):
        r=[]
        while True:
            l=p.stdout.readline()
            if not l: raise RuntimeError(f'exit {p.poll()}')
            r.append(l)
            if l.startswith('READY '): return r
    try:
        receipts=[preamble(p) for p in ps]
        for arm,r in zip(arms,receipts):
            Path(f'receipts_{arm}_{core}.txt').write_text(''.join(r))
        assert all(r==receipts[0] for r in receipts)
        print('PARITY',core,receipts[0][0].strip(),receipts[0][-1].strip(),flush=True)
        for rep in range(8):
            for g in range(4):
                t=[None]*4
                order=orders[(rep+g+core)%4]
                for a in order:
                    p=ps[a];p.stdin.write(f'{g}\n');p.stdin.flush()
                    l=p.stdout.readline().split();assert l[:2]==['TIME',str(g)],l
                    t[a]=list(map(float,l[2:]))
                row={'core':core,'g':g,'rep':rep,'order':order,'times':t}
                allrows.append(row);print(json.dumps(row),flush=True)
        Path('times.json').write_text(json.dumps(allrows,indent=2))
    finally:
        for p in ps:
            try: p.stdin.write('-1\n');p.stdin.flush();p.wait(timeout=5)
            except Exception:p.kill()
def report(rows):
    for a in [1,2,3]:
        rr=[r['times'][a][0]/r['times'][0][0] for r in rows]
        wall=[r['times'][a][1]/r['times'][0][1] for r in rows]
        print(arms[a],len(rr),'cpu med',st.median(rr),'wall med',st.median(wall),'wins',sum(x<1 for x in rr),'total cpu',sum(r['times'][a][0] for r in rows)/sum(r['times'][0][0] for r in rows),flush=True)
    print('interaction',st.median(r['times'][3][0]*r['times'][0][0]/(r['times'][1][0]*r['times'][2][0]) for r in rows))
report(allrows)
for core in [4,5]:
    print('CORE',core);report([r for r in allrows if r['core']==core])
for g in range(4):
    print('GROUP',g);report([r for r in allrows if r['g']==g])
--- ../geometry_ab/scan_eval.cpp.original	2026-12-23 18:40:31.974671955 +0100
+++ packed/scan_eval.int16.cpp	2026-12-23 20:53:26.166576291 +0100
@@ -564,6 +564,17 @@
     if (const char* e = std::getenv("JASS_DENSE_REMAP"); e && e[0] == '1') {
         compact_scan_weights(w);
     }
+    if (w.remap.empty() &&
+            w.remap8.empty() && w.fm_rank == 0) {
+        bool fit = true;
+        for (auto v : w.pat)
+            if(v.mg < -32768 || v.mg > 32767 || v.eg < -32768 || v.eg > 32767) {fit=false;break;}
+        if(fit) {
+            w.mtdp_pat16.reserve(w.pat.size());
+            for(auto v : w.pat) w.mtdp_pat16.push_back({static_cast<std::int16_t>(v.mg), static_cast<std::int16_t>(v.eg)});
+            std::vector<PatPair>().swap(w.pat);
+        }
+    }
     return w;
 }
 
@@ -636,6 +647,16 @@
             smg += pw.mg;
             seg += pw.eg;
         }
+    } else if (!w_.mtdp_pat16.empty()) {
+        for (std::size_t i = 0; i < PF && i < pattern_jass::NUM_PATTERNS; ++i)
+            __builtin_prefetch(&w_.mtdp_pat16[cols[i]]);
+        for (std::size_t i = 0; i < pattern_jass::NUM_PATTERNS; ++i) {
+            if (i + PF < pattern_jass::NUM_PATTERNS)
+                __builtin_prefetch(&w_.mtdp_pat16[cols[i + PF]]);
+            const PatPair16& pw = w_.mtdp_pat16[cols[i]];
+            smg += pw.mg;
+            seg += pw.eg;
+        }
     } else {
         for (std::size_t i = 0; i < PF && i < pattern_jass::NUM_PATTERNS; ++i)
             __builtin_prefetch(&w_.pat[cols[i]]);
181e732e49e5a54e29dee662216e134a97ae31f28d9c72858725eec0b3a242a0  probe_base
8b2dc9347f5571f9393bc7daff677d0f52464f11cab5193224ec8e89b5a43dec  probe_combined
fc83121761d68911c67c655c9b578daf84fd2254442c862bd3fce51079596169  probe_geo
818613d4f89a822a2ce89c9b2b146a14d2182a0bfaf06ee885ba5177de794c23  probe_int16
```
