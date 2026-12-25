# MTDP — isolation causale du probe de vérification légale
25 décembre 2026. **Ne pas intégrer le probe**. Contrôle diagnostique (six racines déjà examinées, dont trois divergences du prototype précédent, pas un holdout de performance).

## Propriété et hypothèse
Pour le minimax exact à horizon fixe, permuter les coups ne change pas la valeur : max et min opèrent sur des ensembles de valeurs identiques. Une recherche alpha-bêta correcte qui conserve les mêmes transitions, la même terminalité, les mêmes évaluations et des bornes valides pour l'état complet (incluant l'historique et l'horizon) conserve donc la valeur. En revanche un moteur qui réutilise des bornes à partir d'une signature moins riche ou une profondeur différente n'offre pas automatiquement cette garantie. Ce test isole les changements de l'état de recherche, puis la réutilisation des valeurs de TT, sans conclure que chaque différence est un bug de résultat de jeu.
 
## Protocole
RC2 corrigé PR1098, CURRICULUM SHA256 319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1, AMD EPYC 7763, 1 thread cœur4, TT16 MiB, même historique complet reconstruit par replay légal depuis le pool RC2–Scan. Profondeur 8, limite 1,6M nodes ; référence prudente désactive NMP/RFP/razoring/ProbCut/multicut/singular/LMR/LMP/improving. Quiescence inchangée. Mode 0 sans probe, 1 prototype précédent partagé avec hint, 2 partagé sans hint, 3 isolé sans hint, 4 isolé avec hint uniquement pour tri (identité TT inchangée, pas de hint si capture pack ambigu), 5 gate profondeur>=6, calme et sans hit TT (première version). Isolés : TT privée froide 1 MiB par probe, Searcher séparé (copie de tables de tri, chemin, accumulateur courant, paramètres et budget) ; coût total du probe compté et aucun partage des aides d'ordre. Même ply fantôme que le prototype, chemin réel pré-push conservé. Le changement de TT froide et le coût de copie rendent les timings du bras isolé diagnostiques, pas un candidat optimisé.
 
| Mode | Scores identiques /6 | Coups identiques /6 | Nœuds totaux | Nœuds du probe | CPU ms |
|---|---:|---:|---:|---:|---:|
| 0 référence | 6 | 6 | 1840227 | 0 | 573.002 |
| 1 partagé + hint | 3 | 4 | 2373963 | 214959 | 734.117 |
| 2 partagé sans hint | 3 | 4 | 1958138 | 193068 | 597.465 |
| 3 isolé sans hint | 6 | 6 | 2271339 | 431112 | 2993.101 |
| 4 isolé + hint | 5 | 5 | 2427784 | 477235 | 3307.440 |
| 5 gate | 6 | 6 | 1840227 | 0 | 578.395 |

Toutes les recherches complètes à profondeur 8. Mode 3 exactement 1 840 227 nœuds de recherche principale après retrait des 431 112 nœuds de probe, et reproduction pour chacune des six racines. Mode 2 suffit pour reproduire des écarts sur les trois racines, donc modification de l'état partagé suffit (TT et historique pas encore séparés individuellement). Mode 4 conserve un écart de score sur id50 (−330 → −361, même coup), et un autre choix à score égal sur id164. Gate première version jamais déclenché. Aucun gain net.

## Contrôle de la réutilisation des valeurs de TT
Modes 6 et 7 identiques respectivement à 0 et 4 mais coupures TT désactivées dans negamax, TT toujours utilisée pour l'ordre et enregistrement des coups. Deux racines n'atteignent pas d8 dans tous les bras à 1,6M ; rejouées à 8M, toutes complètes. Résultat :
| id | Mode 6 score | Mode 7 score |
|---|---:|---:|
|164|-212|-212|
|50|-326|-326|
|89|-203|-203|
|17|-106|-106|
|176|-394|-394|
|91|5|5|

6/6 scores et 6/6 coups identiques (4 860 880→5 402 180 nœuds, temps CPU 1647.415→5789.201 ms). La suppression des coupures TT suffit à éliminer l'écart de score résiduel sur ce petit diagnostic. Ceci n'identifie pas quelle condition d'applicabilité d'une borne (horizon, chemin, horloge, autre) est responsable, ni si le résultat sans TT est théoriquement exact pour toutes les positions. Coûteux, **aucune recommandation de désactiver TT en production**. Ne pas répéter IID générique (run 0507 juin : 1.000 aux seuils 6 et 8). Suite ciblée : instrumenter les coupures TT sur le cas 50, comparer d stockée, d demandée et compatibilité historique afin de trouver un certificat de réemploi local, pas un garde global (audit précédent no-go). Aucun changement moteur ni poids.

## Reproductibilité
Code joint sous forme de diff final ; le premier jeu a été exécuté avant l'ajustement du gate « hit » vers « coup légal utilisable » et avant introduction de modes 6/7. Mode 0–4 inchangés. Pour la première version gate remplacer la condition none_of par !tt_hit. Pour modes 0–5, plafond 1,6M ; modes 6–7 premier passage 1,6M, relance des deux racines à 8M. Le fichier raw ci-dessous permet de vérifier tous les scores, coups, nœuds et coûts.

```diff
--- ../../../../mtdp_rc2_source/src/search.cpp	2026-12-24 23:02:16.791425604 +0100
+++ ../../../../mtdp_rc2_source/search_legal_isolation.cpp	2026-12-25 12:59:00.130525431 +0100
@@ -37,6 +37,10 @@
 #include <memory>
 #include <cassert>
 namespace jass {
+thread_local uint64_t mt_verify_hints=0;
+thread_local int mt_probe_mode=0;
+thread_local uint64_t mt_probe_nodes=0;
+
 #ifdef L_PROFILE
 thread_local uint64_t l_eligible=0,l_cmp_full=0,l_cmp_done=0,l_order_calls=0;
 #endif
@@ -942,7 +946,7 @@
     { BD_TIME(tt); tt_hit = tt->probe(hash, tt_entry); }
     if (tt_hit) ++tt_hits;
     if (depth_one_trace && tt_hit) ++depth_one_trace->tt_hits;
-    if (tt_hit && tt_entry.depth >= depth) {
+    if (mt_probe_mode<6 && tt_hit && tt_entry.depth >= depth) {
         const int s = score_from_tt(tt_entry.score, ply);
         if (tt_entry.bound() == Bound::Exact) {
             if (trace) { trace->tt_cutoff = true; trace->first_resolution_stage = "tt_exact"; }
@@ -1014,10 +1018,13 @@
     // the same board/side with a narrow raised-beta window at 40% depth and
     // a phantom ply+1. The probe is allowed only at non-PV eval nodes and
     // cannot recurse into another verification probe (`prune=false` in Scan).
+    Move verify_hint{};
+    bool verify_hint_valid=false;
     if (params.scan_verify_pruning
         && !suppress_scan_verify
         && (beta - alpha) == 1
         && depth >= 3
+        && (mt_probe_mode!=5 || (depth>=6 && !tactical && (!tt_hit || std::none_of(moves.begin(),moves.end(),[&](const Move&m){return same_packed_move(m,tt_entry.best_move);}))))
         // Scan 3.1 score::Eval_Inf is exactly 8000.
         && std::abs(beta) <= 8000) {
         const int margin = depth * 10;
@@ -1025,15 +1032,54 @@
         const int new_depth = depth * 40 / 100;
         if (new_depth > 0 && new_beta < INF_SCORE) {
             ++scan_verify_probes;
-            push_accumulator_null(ply);
-            suppress_scan_verify = true;
-            const int score = negamax(
-                pos, new_depth, ply + 1, new_beta - 1, new_beta);
-            suppress_scan_verify = false;
-            if (stopped) return 0;
-            if (score >= new_beta) {
-                ++scan_verify_cutoffs;
-                return score - margin;
+            int score;
+            TTEntry candidate;
+            bool found=false;
+            if(mt_probe_mode==1 || mt_probe_mode==2) {
+                auto before=nodes;
+                push_accumulator_null(ply);
+                suppress_scan_verify = true;
+                score = negamax(pos, new_depth, ply + 1, new_beta - 1, new_beta);
+                suppress_scan_verify = false;
+                mt_probe_nodes += nodes-before;
+                if(stopped) return 0;
+                found=tt->probe(hash,candidate);
+            } else {
+                // Diagnostic cold scratch table and fully independent mutable state.
+                // Keep the original probe's phantom ply for this causal comparison.
+                static thread_local TranspositionTable scratch;
+                static thread_local bool init=false;
+                if(!init){scratch.resize_mb(1);init=true;}
+                scratch.clear();
+                scratch.new_search();
+                static thread_local Searcher probe;
+                probe.tt=&scratch;
+                probe.params=params;
+                probe.root_depth_=root_depth_;
+                probe.killers=killers; probe.history=history; probe.countermove=countermove;
+                probe.cont_hist=cont_hist; probe.move_played=move_played;
+                probe.static_eval_stack=static_eval_stack; probe.hash_path=hash_path;
+                probe.nnue=nnue; probe.t3_f6_nnue=t3_f6_nnue; probe.mlpq_nnue=mlpq_nnue; probe.scan_nnue=scan_nnue;
+                if(mlpq_nnue)probe.accumulators[ply+1]=accumulators[ply];
+                if(scan_nnue)probe.scan_accs[ply+1]=scan_accs[ply];
+                probe.was_null=was_null; probe.suppress_scan_verify=true;
+                probe.nodes=0;probe.stopped=false;probe.stop_reason=SearchStopReason::None;
+                probe.max_nodes=max_nodes?max_nodes-nodes:0;
+                probe.node_limit_mode=node_limit_mode;probe.has_deadline=has_deadline;
+                probe.deadline=deadline;probe.stop_flag=stop_flag;
+                score=probe.negamax(pos,new_depth,ply+1,new_beta-1,new_beta);
+                nodes+=probe.nodes; mt_probe_nodes+=probe.nodes;
+                if(probe.stopped){stopped=true;stop_reason=probe.stop_reason;return 0;}
+                found=scratch.probe(hash,candidate);
+            }
+            if(score >= new_beta && found && (mt_probe_mode==1 || mt_probe_mode==4 || mt_probe_mode==5 || mt_probe_mode==7)){
+                // Reject ambiguous packed capture identities, retain genuine legal move.
+                int matches=0;
+                for(const auto&m:moves)if(same_packed_move(m,candidate.best_move)){
+                    if(mt_probe_mode==1){verify_hint=m;verify_hint_valid=true;++mt_verify_hints;break;}
+                    verify_hint=m;++matches;
+                }
+                if(matches==1){verify_hint_valid=true;++mt_verify_hints;}
             }
         }
     }
@@ -1195,13 +1241,15 @@
 #ifdef L_PROFILE
     ++l_order_calls;
 #endif
+    const Move ordering_hint=verify_hint_valid?verify_hint:tt_move;
+    const bool ordering_hint_valid=verify_hint_valid||tt_move_valid;
     if(lazy){
 #ifdef L_PROFILE
         ++l_eligible; l_cmp_full+=moves.size()*(moves.size()-1)/2;
 #endif
-        for(std::size_t i=0;i<moves.size();i++)lazy_scores[i]=order_score(*this,moves[i],ply,tt_move,tt_move_valid,prev_move);
+        for(std::size_t i=0;i<moves.size();i++)lazy_scores[i]=order_score(*this,moves[i],ply,ordering_hint,ordering_hint_valid,prev_move);
         lazy_step(0);
-    }else order_moves(moves,*this,ply,tt_move,tt_move_valid,prev_move);
+    }else order_moves(moves,*this,ply,ordering_hint,ordering_hint_valid,prev_move);
 
     // 4. Search.
     const int alpha_orig = alpha;
@@ -1682,6 +1730,7 @@
                     TranspositionTable& tt,
                     const std::vector<ZobristHash>& game_history) {
     SearchResult res;
+    mt_verify_hints=0; mt_probe_nodes=0;
     breakdown_reset();
     if (limits.search_decision_trace) {
         *limits.search_decision_trace = SearchDecisionTrace{};
@@ -2165,7 +2214,8 @@
         trace.pv_hash = search_decision_pv_hash_v1(res.pv);
         trace.pv_length = res.pv.size();
     }
+    std::cerr<<"MTDPHINT "<<mt_verify_hints<<" "<<res.scan_verify_probes<<" "<<res.nodes<<" "<<res.score<<" "<<res.completed_depth<<" "<<mt_probe_nodes<<"\n";
     return res;
 }
 
-}  // namespace jass
+} // namespace jass

```

```diff
--- ../../../../mtdp_rc2_source/driver_legal_hint.cpp	2026-12-25 10:58:19.561280320 +0100
+++ ../../../../mtdp_rc2_source/driver_legal_isolation.cpp	2026-12-25 12:59:40.618600111 +0100
@@ -8,6 +8,7 @@
 #include <algorithm>
 #include <cstdlib>
 using namespace jass;using namespace std;
+namespace jass { extern thread_local int mt_probe_mode; }
 void printmove(Move m){cout<<int(m.from)<<' '<<int(m.to)<<' '<<int(m.num_captures)<<' '<<m.promotes<<' '<<m.captured;}
 string terminal(const Engine&e, const MoveList& ml){
  const auto& p=e.position();
@@ -46,9 +47,9 @@
    MoveList ml;generate_legal_moves(e.position(),ml);cout<<"LEGAL";for(const auto&m:ml){cout<<" ; ";printmove(m);}cout<<endl;
   }else if(cmd=="HINT"){
    int depth,mode;cin>>depth>>mode;
-   SearchLimits v;v.max_depth=depth;v.max_nodes=1600000;v.node_limit_mode=NodeLimitMode::Exact;v.threads=1;v.tt_mb=16;v.nnue=net.get();
+   SearchLimits v;v.max_depth=depth;v.max_nodes=(mode>=6?8000000:1600000);v.node_limit_mode=NodeLimitMode::Exact;v.threads=1;v.tt_mb=16;v.nnue=net.get();
    v.params.nmp_min_depth=99;v.params.rfp_max_depth=0;v.params.razor_max_depth=0;v.params.probcut_min_depth=0;v.params.multicut_min_depth=0;v.params.singular_min_depth=99;v.params.lmr_min_depth=99;v.params.lmp_max_depth=0;v.params.use_improving=false;
-   v.params.scan_verify_pruning=(mode==1);
+   mt_probe_mode=mode; v.params.scan_verify_pruning=(mode!=0 && mode!=6);
    auto st=chrono::steady_clock::now();auto cl=clock();auto r=e.search(v);
    MoveList ml;generate_legal_moves(e.position(),ml);if(find(ml.begin(),ml.end(),r.best_move)==ml.end()){cout<<"FAIL HINT MOVE"<<endl;return 9;}
    auto wall=chrono::duration<double,milli>(chrono::steady_clock::now()-st).count();

```

### run.py
```text
import sys,json,time,random
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'legal_hint'))
import run as old
import importlib.util
spec=importlib.util.spec_from_file_location("ablation",P.parent.parent/"loss300"/"ablation"/"run.py")
ab=importlib.util.module_from_spec(spec);spec.loader.exec_module(ab);old.ab=ab
old.P=P.parent/'legal_hint'
cs,gs,oo=old.load()
# First reproduce the three divergences exactly, plus 3 matched controls.
ids={164,50,89}
cs=[r for r in cs if r['id'] in ids]+[r for r in cs if r['id'] not in ids and r['phase']==0][:3]
assert len(cs)==6
old.P=P
j=old.Driver(4,'driver_legal_isolation','all')
drivers={m:j for m in range(6)}
try:
  with (P/'diagnosis.jsonl').open('w',buffering=1) as out:
    for r in cs:
      rr={}
      for mode,j in drivers.items():
        old.prepare(j,r,gs[r['id'],r['white']],oo[r['id']])
        j.log.write('ROOT '+str(mode)+' '+json.dumps(r)+'\n');j.log.flush()
        v=j.send(f'HINT 8 {mode}').split()
        assert v[0]=='BEST'
        rr[mode]=v
      out.write(json.dumps(dict(r,arms=rr))+'\n')
      print(r['id'],[(m,v[6],v[7],v[8],v[10]) for m,v in rr.items()],flush=True)
finally:
  j.close()

```

### run_no_tt.py
```text
import sys,json,time,random
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'legal_hint'))
import run as old
import importlib.util
spec=importlib.util.spec_from_file_location("ablation",P.parent.parent/"loss300"/"ablation"/"run.py")
ab=importlib.util.module_from_spec(spec);spec.loader.exec_module(ab);old.ab=ab
old.P=P.parent/'legal_hint'
cs,gs,oo=old.load()
# First reproduce the three divergences exactly, plus 3 matched controls.
ids={164,50,89}
cs=[r for r in cs if r['id'] in ids]+[r for r in cs if r['id'] not in ids and r['phase']==0][:3]
assert len(cs)==6
old.P=P
j=old.Driver(4,'driver_legal_isolation','no_tt')
drivers={m:j for m in [6,7]}
try:
  with (P/'no_tt.jsonl').open('w',buffering=1) as out:
    for r in cs:
      rr={}
      for mode,j in drivers.items():
        old.prepare(j,r,gs[r['id'],r['white']],oo[r['id']])
        j.log.write('ROOT '+str(mode)+' '+json.dumps(r)+'\n');j.log.flush()
        v=j.send(f'HINT 8 {mode}').split()
        assert v[0]=='BEST'
        rr[mode]=v
      out.write(json.dumps(dict(r,arms=rr))+'\n')
      print(r['id'],[(m,v[6],v[7],v[8],v[10]) for m,v in rr.items()],flush=True)
finally:
  j.close()

```

### run_no_tt_retry.py
```text
import sys,json,time,random
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'legal_hint'))
import run as old
import importlib.util
spec=importlib.util.spec_from_file_location("ablation",P.parent.parent/"loss300"/"ablation"/"run.py")
ab=importlib.util.module_from_spec(spec);spec.loader.exec_module(ab);old.ab=ab
old.P=P.parent/'legal_hint'
cs,gs,oo=old.load()
# First reproduce the three divergences exactly, plus 3 matched controls.
ids={50,176}
cs=[r for r in cs if r['id'] in ids]
assert len(cs)==2
old.P=P
j=old.Driver(4,'driver_legal_isolation','no_tt_retry')
drivers={m:j for m in [6,7]}
try:
  with (P/'no_tt_retry.jsonl').open('w',buffering=1) as out:
    for r in cs:
      rr={}
      for mode,j in drivers.items():
        old.prepare(j,r,gs[r['id'],r['white']],oo[r['id']])
        j.log.write('ROOT '+str(mode)+' '+json.dumps(r)+'\n');j.log.flush()
        v=j.send(f'HINT 8 {mode}').split()
        assert v[0]=='BEST'
        rr[mode]=v
      out.write(json.dumps(dict(r,arms=rr))+'\n')
      print(r['id'],[(m,v[6],v[7],v[8],v[10]) for m,v in rr.items()],flush=True)
finally:
  j.close()

```

### diagnosis.jsonl
```text
{"id": 164, "white": true, "ply": 102, "fen": "W:W42,48,K7:B3,14,16,35,K28", "outcome": "losses", "phase": 0, "arms": {"0": ["BEST", "7", "45", "0", "0", "0", "331647", "8", "-209", "92.3057", "92.298", "0"], "1": ["BEST", "7", "18", "0", "0", "0", "422610", "8", "-208", "114.118", "114.119", "0"], "2": ["BEST", "7", "18", "0", "0", "0", "400209", "8", "-208", "106.903", "106.904", "0"], "3": ["BEST", "7", "45", "0", "0", "0", "440434", "8", "-209", "769.933", "769.914", "0"], "4": ["BEST", "7", "18", "0", "0", "0", "474739", "8", "-209", "827.357", "826.843", "0"], "5": ["BEST", "7", "45", "0", "0", "0", "331647", "8", "-209", "95.7561", "95.738", "0"]}}
{"id": 50, "white": false, "ply": 135, "fen": "B:W13,K4,K19,K22:B6,K29", "outcome": "losses", "phase": 0, "arms": {"0": ["BEST", "29", "12", "0", "0", "0", "644126", "8", "-330", "209.597", "209.598", "0"], "1": ["BEST", "29", "12", "0", "0", "0", "1066764", "8", "-361", "347.388", "347.39", "0"], "2": ["BEST", "29", "12", "0", "0", "0", "678779", "8", "-327", "224.565", "224.558", "0"], "3": ["BEST", "29", "12", "0", "0", "0", "779099", "8", "-330", "879.944", "879.468", "0"], "4": ["BEST", "29", "12", "0", "0", "0", "1090983", "8", "-361", "1236.86", "1236.82", "0"], "5": ["BEST", "29", "12", "0", "0", "0", "644126", "8", "-330", "215.029", "215.003", "0"]}}
{"id": 89, "white": false, "ply": 125, "fen": "B:W11,36,K2,K50:B8,13,30,K1", "outcome": "losses", "phase": 0, "arms": {"0": ["BEST", "1", "7", "0", "0", "0", "115182", "8", "-204", "36.1705", "36.172", "0"], "1": ["BEST", "30", "35", "0", "0", "0", "112540", "8", "-206", "33.642", "33.631", "0"], "2": ["BEST", "30", "35", "0", "0", "0", "116669", "8", "-206", "33.9925", "33.994", "0"], "3": ["BEST", "1", "7", "0", "0", "0", "151585", "8", "-204", "297.022", "296.524", "0"], "4": ["BEST", "1", "7", "0", "0", "0", "118473", "8", "-204", "260.574", "260.556", "0"], "5": ["BEST", "1", "7", "0", "0", "0", "115182", "8", "-204", "36.299", "36.3", "0"]}}
{"id": 17, "white": false, "ply": 105, "fen": "B:W19,25,48,K4:B12,17,K49", "outcome": "losses", "phase": 0, "arms": {"0": ["BEST", "49", "32", "0", "0", "0", "84227", "8", "-106", "23.5314", "23.514", "0"], "1": ["BEST", "49", "32", "0", "0", "0", "97062", "8", "-106", "25.7089", "25.701", "0"], "2": ["BEST", "49", "32", "0", "0", "0", "98557", "8", "-106", "25.0111", "25", "0"], "3": ["BEST", "49", "32", "0", "0", "0", "113788", "8", "-106", "267.944", "267.937", "0"], "4": ["BEST", "49", "32", "0", "0", "0", "116315", "8", "-106", "274.654", "274.657", "0"], "5": ["BEST", "49", "32", "0", "0", "0", "84227", "8", "-106", "22.2952", "22.284", "0"]}}
{"id": 176, "white": false, "ply": 119, "fen": "B:W26,48,K1,K2,K50:B15,25,K18", "outcome": "losses", "phase": 0, "arms": {"0": ["BEST", "18", "9", "0", "0", "0", "644673", "8", "-394", "206.45", "206.453", "0"], "1": ["BEST", "18", "9", "0", "0", "0", "644425", "8", "-394", "206.636", "206.621", "0"], "2": ["BEST", "18", "9", "0", "0", "0", "633362", "8", "-394", "200.18", "200.172", "0"], "3": ["BEST", "18", "9", "0", "0", "0", "750155", "8", "-394", "682.146", "681.685", "0"], "4": ["BEST", "18", "9", "0", "0", "0", "590999", "8", "-394", "612.444", "612.431", "0"], "5": ["BEST", "18", "9", "0", "0", "0", "644673", "8", "-394", "204.732", "204.734", "0"]}}
{"id": 91, "white": false, "ply": 167, "fen": "B:WK45:B35,K50", "outcome": "losses", "phase": 0, "arms": {"0": ["BEST", "50", "28", "0", "0", "0", "20372", "8", "7", "4.96717", "4.967", "0"], "1": ["BEST", "50", "28", "0", "0", "0", "30562", "8", "7", "6.65558", "6.655", "0"], "2": ["BEST", "50", "28", "0", "0", "0", "30562", "8", "7", "6.83731", "6.837", "0"], "3": ["BEST", "50", "28", "0", "0", "0", "36278", "8", "7", "97.5814", "97.573", "0"], "4": ["BEST", "50", "28", "0", "0", "0", "36275", "8", "7", "96.1383", "96.133", "0"], "5": ["BEST", "50", "28", "0", "0", "0", "20372", "8", "7", "4.33685", "4.336", "0"]}}

```

### no_tt.jsonl
```text
{"id": 164, "white": true, "ply": 102, "fen": "W:W42,48,K7:B3,14,16,35,K28", "outcome": "losses", "phase": 0, "arms": {"6": ["BEST", "7", "18", "0", "0", "0", "494695", "8", "-212", "146.458", "146.455", "0"], "7": ["BEST", "7", "18", "0", "0", "0", "611750", "8", "-212", "839.123", "839.101", "0"]}}
{"id": 50, "white": false, "ply": 135, "fen": "B:W13,K4,K19,K22:B6,K29", "outcome": "losses", "phase": 0, "arms": {"6": ["BEST", "29", "7", "0", "0", "0", "1600000", "7", "-296", "548.876", "548.871", "1"], "7": ["BEST", "29", "7", "0", "0", "0", "1600000", "7", "-296", "1407.7", "1403.69", "1"]}}
{"id": 89, "white": false, "ply": 125, "fen": "B:W11,36,K2,K50:B8,13,30,K1", "outcome": "losses", "phase": 0, "arms": {"6": ["BEST", "1", "7", "0", "0", "0", "222680", "8", "-203", "70.9147", "70.916", "0"], "7": ["BEST", "1", "7", "0", "0", "0", "292354", "8", "-203", "582.522", "582.504", "0"]}}
{"id": 17, "white": false, "ply": 105, "fen": "B:W19,25,48,K4:B12,17,K49", "outcome": "losses", "phase": 0, "arms": {"6": ["BEST", "49", "32", "0", "0", "0", "195428", "8", "-106", "56.9385", "56.939", "0"], "7": ["BEST", "49", "32", "0", "0", "0", "233255", "8", "-106", "476.529", "475.68", "0"]}}
{"id": 176, "white": false, "ply": 119, "fen": "B:W26,48,K1,K2,K50:B15,25,K18", "outcome": "losses", "phase": 0, "arms": {"6": ["BEST", "18", "4", "0", "0", "0", "1600000", "7", "-371", "545.563", "545.547", "1"], "7": ["BEST", "18", "9", "0", "0", "0", "1499878", "8", "-394", "1385.54", "1343.13", "0"]}}
{"id": 91, "white": false, "ply": 167, "fen": "B:WK45:B35,K50", "outcome": "losses", "phase": 0, "arms": {"6": ["BEST", "50", "28", "0", "0", "0", "80151", "8", "5", "20.471", "20.471", "0"], "7": ["BEST", "50", "28", "0", "0", "0", "118797", "8", "5", "238.937", "238.926", "0"]}}

```

### no_tt_retry.jsonl
```text
{"id": 176, "white": false, "ply": 119, "fen": "B:W26,48,K1,K2,K50:B15,25,K18", "outcome": "losses", "phase": 0, "arms": {"6": ["BEST", "18", "9", "0", "0", "0", "2214587", "8", "-394", "791.328", "791.293", "0"], "7": ["BEST", "18", "9", "0", "0", "0", "1499878", "8", "-394", "1309.85", "1309.08", "0"]}}
{"id": 50, "white": false, "ply": 135, "fen": "B:W13,K4,K19,K22:B6,K29", "outcome": "losses", "phase": 0, "arms": {"6": ["BEST", "29", "7", "0", "0", "0", "1653339", "8", "-326", "561.345", "561.341", "0"], "7": ["BEST", "29", "7", "0", "0", "0", "2646146", "8", "-326", "2344.81", "2343.91", "0"]}}

```

### driver_legal_isolation-4-all.stderr
```text
ROOT 0 {"id": 164, "white": true, "ply": 102, "fen": "W:W42,48,K7:B3,14,16,35,K28", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 331647 -209 8 0
ROOT 1 {"id": 164, "white": true, "ply": 102, "fen": "W:W42,48,K7:B3,14,16,35,K28", "outcome": "losses", "phase": 0}
MTDPHINT 2830 5055 422610 -208 8 61023
ROOT 2 {"id": 164, "white": true, "ply": 102, "fen": "W:W42,48,K7:B3,14,16,35,K28", "outcome": "losses", "phase": 0}
MTDPHINT 0 4856 400209 -208 8 59871
ROOT 3 {"id": 164, "white": true, "ply": 102, "fen": "W:W42,48,K7:B3,14,16,35,K28", "outcome": "losses", "phase": 0}
MTDPHINT 0 4807 440434 -209 8 108787
ROOT 4 {"id": 164, "white": true, "ply": 102, "fen": "W:W42,48,K7:B3,14,16,35,K28", "outcome": "losses", "phase": 0}
MTDPHINT 2976 5206 474739 -209 8 121587
ROOT 5 {"id": 164, "white": true, "ply": 102, "fen": "W:W42,48,K7:B3,14,16,35,K28", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 331647 -209 8 0
ROOT 0 {"id": 50, "white": false, "ply": 135, "fen": "B:W13,K4,K19,K22:B6,K29", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 644126 -330 8 0
ROOT 1 {"id": 50, "white": false, "ply": 135, "fen": "B:W13,K4,K19,K22:B6,K29", "outcome": "losses", "phase": 0}
MTDPHINT 3822 6874 1066764 -361 8 78737
ROOT 2 {"id": 50, "white": false, "ply": 135, "fen": "B:W13,K4,K19,K22:B6,K29", "outcome": "losses", "phase": 0}
MTDPHINT 0 4636 678779 -327 8 63427
ROOT 3 {"id": 50, "white": false, "ply": 135, "fen": "B:W13,K4,K19,K22:B6,K29", "outcome": "losses", "phase": 0}
MTDPHINT 0 4675 779099 -330 8 134973
ROOT 4 {"id": 50, "white": false, "ply": 135, "fen": "B:W13,K4,K19,K22:B6,K29", "outcome": "losses", "phase": 0}
MTDPHINT 3659 6661 1090983 -361 8 195841
ROOT 5 {"id": 50, "white": false, "ply": 135, "fen": "B:W13,K4,K19,K22:B6,K29", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 644126 -330 8 0
ROOT 0 {"id": 89, "white": false, "ply": 125, "fen": "B:W11,36,K2,K50:B8,13,30,K1", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 115182 -204 8 0
ROOT 1 {"id": 89, "white": false, "ply": 125, "fen": "B:W11,36,K2,K50:B8,13,30,K1", "outcome": "losses", "phase": 0}
MTDPHINT 1284 1763 112540 -206 8 12933
ROOT 2 {"id": 89, "white": false, "ply": 125, "fen": "B:W11,36,K2,K50:B8,13,30,K1", "outcome": "losses", "phase": 0}
MTDPHINT 0 1729 116669 -206 8 12926
ROOT 3 {"id": 89, "white": false, "ply": 125, "fen": "B:W11,36,K2,K50:B8,13,30,K1", "outcome": "losses", "phase": 0}
MTDPHINT 0 1868 151585 -204 8 36403
ROOT 4 {"id": 89, "white": false, "ply": 125, "fen": "B:W11,36,K2,K50:B8,13,30,K1", "outcome": "losses", "phase": 0}
MTDPHINT 1222 1674 118473 -204 8 29628
ROOT 5 {"id": 89, "white": false, "ply": 125, "fen": "B:W11,36,K2,K50:B8,13,30,K1", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 115182 -204 8 0
ROOT 0 {"id": 17, "white": false, "ply": 105, "fen": "B:W19,25,48,K4:B12,17,K49", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 84227 -106 8 0
ROOT 1 {"id": 17, "white": false, "ply": 105, "fen": "B:W19,25,48,K4:B12,17,K49", "outcome": "losses", "phase": 0}
MTDPHINT 1150 1808 97062 -106 8 15181
ROOT 2 {"id": 17, "white": false, "ply": 105, "fen": "B:W19,25,48,K4:B12,17,K49", "outcome": "losses", "phase": 0}
MTDPHINT 0 1821 98557 -106 8 15160
ROOT 3 {"id": 17, "white": false, "ply": 105, "fen": "B:W19,25,48,K4:B12,17,K49", "outcome": "losses", "phase": 0}
MTDPHINT 0 1836 113788 -106 8 29561
ROOT 4 {"id": 17, "white": false, "ply": 105, "fen": "B:W19,25,48,K4:B12,17,K49", "outcome": "losses", "phase": 0}
MTDPHINT 1197 1881 116315 -106 8 30637
ROOT 5 {"id": 17, "white": false, "ply": 105, "fen": "B:W19,25,48,K4:B12,17,K49", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 84227 -106 8 0
ROOT 0 {"id": 176, "white": false, "ply": 119, "fen": "B:W26,48,K1,K2,K50:B15,25,K18", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 644673 -394 8 0
ROOT 1 {"id": 176, "white": false, "ply": 119, "fen": "B:W26,48,K1,K2,K50:B15,25,K18", "outcome": "losses", "phase": 0}
MTDPHINT 1749 3192 644425 -394 8 36906
ROOT 2 {"id": 176, "white": false, "ply": 119, "fen": "B:W26,48,K1,K2,K50:B15,25,K18", "outcome": "losses", "phase": 0}
MTDPHINT 0 3219 633362 -394 8 31505
ROOT 3 {"id": 176, "white": false, "ply": 119, "fen": "B:W26,48,K1,K2,K50:B15,25,K18", "outcome": "losses", "phase": 0}
MTDPHINT 0 3380 750155 -394 8 105482
ROOT 4 {"id": 176, "white": false, "ply": 119, "fen": "B:W26,48,K1,K2,K50:B15,25,K18", "outcome": "losses", "phase": 0}
MTDPHINT 1767 3154 590999 -394 8 83636
ROOT 5 {"id": 176, "white": false, "ply": 119, "fen": "B:W26,48,K1,K2,K50:B15,25,K18", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 644673 -394 8 0
ROOT 0 {"id": 91, "white": false, "ply": 167, "fen": "B:WK45:B35,K50", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 20372 7 8 0
ROOT 1 {"id": 91, "white": false, "ply": 167, "fen": "B:WK45:B35,K50", "outcome": "losses", "phase": 0}
MTDPHINT 114 675 30562 7 8 10179
ROOT 2 {"id": 91, "white": false, "ply": 167, "fen": "B:WK45:B35,K50", "outcome": "losses", "phase": 0}
MTDPHINT 0 675 30562 7 8 10179
ROOT 3 {"id": 91, "white": false, "ply": 167, "fen": "B:WK45:B35,K50", "outcome": "losses", "phase": 0}
MTDPHINT 0 675 36278 7 8 15906
ROOT 4 {"id": 91, "white": false, "ply": 167, "fen": "B:WK45:B35,K50", "outcome": "losses", "phase": 0}
MTDPHINT 116 675 36275 7 8 15906
ROOT 5 {"id": 91, "white": false, "ply": 167, "fen": "B:WK45:B35,K50", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 20372 7 8 0

```

### driver_legal_isolation-4-no_tt.stderr
```text
ROOT 6 {"id": 164, "white": true, "ply": 102, "fen": "W:W42,48,K7:B3,14,16,35,K28", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 494695 -212 8 0
ROOT 7 {"id": 164, "white": true, "ply": 102, "fen": "W:W42,48,K7:B3,14,16,35,K28", "outcome": "losses", "phase": 0}
MTDPHINT 3199 4779 611750 -212 8 88867
ROOT 6 {"id": 50, "white": false, "ply": 135, "fen": "B:W13,K4,K19,K22:B6,K29", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 1600000 -296 7 0
ROOT 7 {"id": 50, "white": false, "ply": 135, "fen": "B:W13,K4,K19,K22:B6,K29", "outcome": "losses", "phase": 0}
MTDPHINT 3235 5869 1600000 -296 7 184459
ROOT 6 {"id": 89, "white": false, "ply": 125, "fen": "B:W11,36,K2,K50:B8,13,30,K1", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 222680 -203 8 0
ROOT 7 {"id": 89, "white": false, "ply": 125, "fen": "B:W11,36,K2,K50:B8,13,30,K1", "outcome": "losses", "phase": 0}
MTDPHINT 2791 3519 292354 -203 8 58970
ROOT 6 {"id": 17, "white": false, "ply": 105, "fen": "B:W19,25,48,K4:B12,17,K49", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 195428 -106 8 0
ROOT 7 {"id": 17, "white": false, "ply": 105, "fen": "B:W19,25,48,K4:B12,17,K49", "outcome": "losses", "phase": 0}
MTDPHINT 2066 2962 233255 -106 8 43719
ROOT 6 {"id": 176, "white": false, "ply": 119, "fen": "B:W26,48,K1,K2,K50:B15,25,K18", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 1600000 -371 7 0
ROOT 7 {"id": 176, "white": false, "ply": 119, "fen": "B:W26,48,K1,K2,K50:B15,25,K18", "outcome": "losses", "phase": 0}
MTDPHINT 3346 5734 1499878 -394 8 127322
ROOT 6 {"id": 91, "white": false, "ply": 167, "fen": "B:WK45:B35,K50", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 80151 5 8 0
ROOT 7 {"id": 91, "white": false, "ply": 167, "fen": "B:WK45:B35,K50", "outcome": "losses", "phase": 0}
MTDPHINT 245 1535 118797 5 8 38646

```

### driver_legal_isolation-4-no_tt_retry.stderr
```text
ROOT 6 {"id": 176, "white": false, "ply": 119, "fen": "B:W26,48,K1,K2,K50:B15,25,K18", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 2214587 -394 8 0
ROOT 7 {"id": 176, "white": false, "ply": 119, "fen": "B:W26,48,K1,K2,K50:B15,25,K18", "outcome": "losses", "phase": 0}
MTDPHINT 3346 5734 1499878 -394 8 127322
ROOT 6 {"id": 50, "white": false, "ply": 135, "fen": "B:W13,K4,K19,K22:B6,K29", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 1653339 -326 8 0
ROOT 7 {"id": 50, "white": false, "ply": 135, "fen": "B:W13,K4,K19,K22:B6,K29", "outcome": "losses", "phase": 0}
MTDPHINT 5276 9970 2646146 -326 8 326785

```
