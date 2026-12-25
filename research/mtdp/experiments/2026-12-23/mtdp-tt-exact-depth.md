# MTDP — équivalence de profondeur et certificat historique local pour le cache TT
25 décembre 2026. **Résultat principal : les six cas diagnostiques et les douze cas de confirmation présentent les mêmes scores et coups que la référence sans coupures TT lorsque la réutilisation exige une profondeur égale**. Ce n'est pas une promotion ni un gain Elo ; c'est un candidat pour la génération de labels à horizon contrôlé.

## Propriété mathématique
Pour un arbre minimax à horizon d avec fonction de coupure fixe E, V_0(s)=E(s), V_d(s)=max_a −V_(d−1)(T(s,a)) (hors états terminaux). Même état complet et même horizon, même valeur. Une borne inférieure/ supérieure valide pour V_d est réutilisable pour une autre visite équivalente, indépendamment de l'ordre. Mais V_(d+k)(s) n'est généralement ni une borne haute ni une borne basse de V_d(s). Contre-exemple à une chaîne forcée : un évaluateur arbitraire attribue +1 côté joueur initial à la position après un coup, puis −1 après deux coups. V_1=+1, V_2=−1 ; inverser les évaluations inverse l'inégalité. Le test standard profondeur stockée >= demandée est une heuristique de force en recherche itérative, pas une égalité mathématique à horizon fixe.

Certificat de contexte historique local : suppose que la position, le trait, la règle de répétition et la règle de nulle sont identiques, que les deux visites ont passé les tests terminaux, que d>0, que l'évaluation sans historique et les traitements de terminalité sont identiques, que les scores relatifs au ply sont normalisés (ou ply identique), et que toutes les transitions légales effacent irréversiblement le suffixe historique (capture ou déplacement d'un pion). Après n'importe quel coup, les deux instances possèdent le même état et le même suffixe vide/horloge initialisée ; induction sur l'horizon donne la même valeur. Le préfixe avant ce coup peut être oublié, même si les deux horloges diffèrent. Si au moins un coup réversible existe, ce certificat ne s'applique pas en général. Dans Jass, position.cpp réinitialise halfmove_clock après capture ou déplacement d'un pion ; l'absence de dame du trait ou l'existence d'une prise obligatoire sont deux gardes simples et suffisants. Les positions déjà terminales (y compris répétition/horloge) sont traitées avant le cache. Attention : une clé Zobrist seule ne constitue pas une preuve d'identité ; la profondeur, les extensions et les scores TB relatifs au ply demandent des garanties distinctes. Les résultats ci-dessous sont une ablation empirique de RC2, pas un certificat universel pour son implémentation complète.

## Protocole diagnostique
Même six racines du contrôle d'isolation, 3 divergentes + 3 témoins, historique natif complet, d=8, cap 8M, un thread et TT16MiB, poids CURRICULUM inchangés SHA256 319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1. RC2 corrigé PR1098, référence prudente comme précédemment : NMP/RFP/razoring/ProbCut/multicut/singular/LMR/LMP/improving désactivés, quiescence originale. Mode pair sans hint ; impair avec probe isolé proposant uniquement tri légal. Pour les gardes avec contexte, métadonnées séparées du TT : profondeur, score enregistré, bound, move pack, horloge, suffixe ordonné des hashes. Après store vérifier que le slot effectif correspond ; store à la racine invalide métadonnée. Probe isolé n'utilise pas ces métadonnées. CPU inclut instrumentation et copie du probe ; ne pas l'interpréter comme mesure du coût du garde seul. Mode 6 = référence sans coupure TT, du précédent rapport (relance des deux cas à 8M). Tous les résultats complets.

| Garde | Mode | Scores identiques /6 | Coups identiques /6 | Nœuds |
|---|---:|---:|---:|---:|
| référence sans cutoff TT | 6 | 6 | 6 | 4860880 |
| profondeur égale | 10 | 6 | 6 | 1949779 |
| + hint | 11 | 6 | 6 | 2154522 |
| historique égal, profondeur >= | 12 | 3 | 5 | 3534101 |
| + hint | 13 | 4 | 6 | 4084690 |
| profondeur et historique égaux | 14 | 6 | 6 | 3689269 |
| + hint | 15 | 6 | 6 | 3522364 |
| profondeur égale et (historique égal ou reset garanti) | 16 | 6 | 6 | 3595272 |
| + hint | 17 | 6 | 6 | 3433954 |
| profondeur et horloge égales | 18 | 6 | 6 | 2061130 |
| + hint | 19 | 6 | 6 | 2230811 |

L'égalité de profondeur seule suffit à reproduire la référence sur ce diagnostic, même avec le hint. L'historique seul ne suffit pas. Le certificat local de reset permet 2,55 % de nœuds en moins que le garde profondeur + historique (2,51 % avec hint), sans prétendre au gain CPU. L'égalité de profondeur n'est pas à elle seule une preuve d'équivalence de l'historique ; elle est ici un contrôle empirique.

## Confirmation indépendante préfixée
12 ouvertures inédites, 4 par phase, seed 20270106, excluant 120 + 36 ouvertures déjà utilisées pour le diagnostic des probes ; sélection identique aux bras. Replay historique exact. Profondeur 8 complète dans les trois bras : 0 = recherche prudente actuelle avec réemploi >=, 6 = sans coupure TT (encore alpha-bêta, pas d'énumération exhaustive ; TT de tri conservée), 20 = profondeur égale sans instrumentation de contexte ni hint. CPU un passage alterné sur cœur 4, à titre indicatif.

| Variante | Scores concordants /12 | Coups concordants /12 | Nœuds | CPU ms |
|---|---:|---:|---:|---:|
| Référence prudente actuelle | 11 | 11 | 1747242 | 365.614 |
| Sans coupures TT | 12 | 12 | 3202278 | 704.236 |
| Profondeur égale | 12 | 12 | 1808624 | 396.150 |

Profondeur égale : −43,52 % de nœuds par rapport à la référence sans coupures TT, +3,51 % vs recherche prudente actuelle ; CPU −43,75 % vs sans TT, +8,35 % vs actuelle, un passage seulement. Id10 : profondeur>= donne −350 et profondeur égale/sans TT donnent −349 et le même coup. Il manque la validation à plus grande échelle, plus grande profondeur et avec gestion complète des historiques/TB. Aucun changement de production. Application intéressante : labels de distinction entre coups à horizon commun, validation séparée sur corpus plus large sans prétendre que le moteur devient plus fort. Suite : tester à plusieurs horizons sur ouvertures disjointes et historisées ; évaluer stabilité des contrastes sous les deux règles TT plutôt que relancer un tournoi.
 
## Code et résultats bruts

```diff
--- ../../../../mtdp_rc2_source/search_legal_isolation.cpp	2026-12-25 12:59:00.130525431 +0100
+++ ../../../../mtdp_rc2_source/search_tt_cert.cpp	2026-12-25 13:41:30.412802208 +0100
@@ -35,11 +35,17 @@
 
 #include <optional>
 #include <memory>
+#include <unordered_map>
 #include <cassert>
 namespace jass {
 thread_local uint64_t mt_verify_hints=0;
 thread_local int mt_probe_mode=0;
 thread_local uint64_t mt_probe_nodes=0;
+struct CertEntry { int depth,score,clock; Bound bound; PackedMove move; std::vector<ZobristHash> suffix; };
+thread_local std::unordered_map<ZobristHash,CertEntry> cert_meta;
+thread_local uint64_t eligible[8]{},accepted[8]{};
+thread_local bool scratch_active=false;
+
 
 #ifdef L_PROFILE
 thread_local uint64_t l_eligible=0,l_cmp_full=0,l_cmp_done=0,l_order_calls=0;
@@ -946,7 +952,38 @@
     { BD_TIME(tt); tt_hit = tt->probe(hash, tt_entry); }
     if (tt_hit) ++tt_hits;
     if (depth_one_trace && tt_hit) ++depth_one_trace->tt_hits;
-    if (mt_probe_mode<6 && tt_hit && tt_entry.depth >= depth) {
+    bool use_tt=mt_probe_mode!=6 && mt_probe_mode!=7;
+    if(mt_probe_mode==20 && !scratch_active)use_tt=tt_entry.depth==depth;
+    if(mt_probe_mode>=10 && mt_probe_mode<20 && !scratch_active && tt_hit && tt_entry.depth >= depth){
+        const int v=score_from_tt(tt_entry.score,ply);
+        bool potential=tt_entry.bound()==Bound::Exact || (tt_entry.bound()==Bound::Lower && v>=beta) || (tt_entry.bound()==Bound::Upper && v<=alpha);
+        if(potential){
+            auto it=cert_meta.find(hash);
+            bool known=false,clock_ok=false,hist_ok=false;
+            bool d_ok=tt_entry.depth==depth;
+            if(it!=cert_meta.end()){
+                const auto& c=it->second;
+                known=c.depth==tt_entry.depth && c.score==tt_entry.score && c.bound==tt_entry.bound() && c.move.from==tt_entry.best_move.from && c.move.to==tt_entry.best_move.to && c.move.num_captures==tt_entry.best_move.num_captures && c.move.promotes==tt_entry.best_move.promotes;
+                clock_ok=known && c.clock==pos.halfmove_clock();
+                size_t n=std::min(hash_path.size(),size_t(pos.halfmove_clock()));
+                hist_ok=clock_ok && n==c.suffix.size() && std::equal(hash_path.end()-n,hash_path.end(),c.suffix.begin());
+            }
+            // After current repetition/clock checks, a positive-depth node with
+            // only irreversible successors forgets the previous history.
+            bool reset=depth>0 && (!pos.kings_of(pos.side_to_move()) || has_any_capture(pos,pos.side_to_move()));
+            bool cond[8]={true,d_ok,clock_ok,hist_ok,d_ok&&hist_ok,d_ok&&(hist_ok||reset),d_ok&&clock_ok,d_ok&&reset};
+            for(int i=0;i<8;i++){++eligible[i];accepted[i]+=cond[i];}
+            switch(mt_probe_mode/2){
+                case 5: use_tt=d_ok; break; //10/11
+                case 6: use_tt=hist_ok; break; //12/13
+                case 7: use_tt=d_ok&&hist_ok; break; //14/15
+                case 8: use_tt=d_ok&&(hist_ok||reset); break; //16/17
+                case 9: use_tt=d_ok&&clock_ok; break; //18/19
+                default:break;
+            }
+        }
+    }
+    if (use_tt && tt_hit && tt_entry.depth >= depth) {
         const int s = score_from_tt(tt_entry.score, ply);
         if (tt_entry.bound() == Bound::Exact) {
             if (trace) { trace->tt_cutoff = true; trace->first_resolution_stage = "tt_exact"; }
@@ -1067,12 +1104,12 @@
                 probe.max_nodes=max_nodes?max_nodes-nodes:0;
                 probe.node_limit_mode=node_limit_mode;probe.has_deadline=has_deadline;
                 probe.deadline=deadline;probe.stop_flag=stop_flag;
-                score=probe.negamax(pos,new_depth,ply+1,new_beta-1,new_beta);
+                scratch_active=true; score=probe.negamax(pos,new_depth,ply+1,new_beta-1,new_beta); scratch_active=false;
                 nodes+=probe.nodes; mt_probe_nodes+=probe.nodes;
                 if(probe.stopped){stopped=true;stop_reason=probe.stop_reason;return 0;}
                 found=scratch.probe(hash,candidate);
             }
-            if(score >= new_beta && found && (mt_probe_mode==1 || mt_probe_mode==4 || mt_probe_mode==5 || mt_probe_mode==7)){
+            if(score >= new_beta && found && (mt_probe_mode==1 || mt_probe_mode==4 || mt_probe_mode==5 || mt_probe_mode==7 || (mt_probe_mode>=10 && mt_probe_mode%2))){
                 // Reject ambiguous packed capture identities, retain genuine legal move.
                 int matches=0;
                 for(const auto&m:moves)if(same_packed_move(m,candidate.best_move)){
@@ -1662,6 +1699,13 @@
 
         { BD_TIME(tt); tt->store(hash, pack_move(best_move),
                                  score_to_tt(best, ply), depth, bound); }
+        if(mt_probe_mode>=10 && mt_probe_mode<20 && !scratch_active){
+            TTEntry stored;
+            if(tt->probe(hash,stored) && stored.depth==depth && stored.score==score_to_tt(best,ply) && stored.bound()==bound && same_packed_move(best_move,stored.best_move)){
+                size_t n=std::min(hash_path.size(),size_t(pos.halfmove_clock()));
+                cert_meta[hash]={depth,score_to_tt(best,ply),pos.halfmove_clock(),bound,pack_move(best_move),std::vector<ZobristHash>(hash_path.end()-n,hash_path.end())};
+            }
+        }
     }
     return best;
 }
@@ -1730,7 +1774,7 @@
                     TranspositionTable& tt,
                     const std::vector<ZobristHash>& game_history) {
     SearchResult res;
-    mt_verify_hints=0; mt_probe_nodes=0;
+    mt_verify_hints=0; mt_probe_nodes=0; cert_meta.clear(); std::fill_n(eligible,8,0);std::fill_n(accepted,8,0);
     breakdown_reset();
     if (limits.search_decision_trace) {
         *limits.search_decision_trace = SearchDecisionTrace{};
@@ -2153,6 +2197,7 @@
         tt.store(root_hash, pack_move(iter_best),
                  score_to_tt(iter_score, /*ply=*/0),
                  depth, Bound::Exact);
+        if(mt_probe_mode>=10 && mt_probe_mode<20)cert_meta.erase(root_hash);
 
         // Track recent scores for the adaptive-aspiration heuristic above.
         score_history.push_back(iter_score);
@@ -2215,6 +2260,7 @@
         trace.pv_length = res.pv.size();
     }
     std::cerr<<"MTDPHINT "<<mt_verify_hints<<" "<<res.scan_verify_probes<<" "<<res.nodes<<" "<<res.score<<" "<<res.completed_depth<<" "<<mt_probe_nodes<<"\n";
+    if(mt_probe_mode>=10 && mt_probe_mode<20){std::cerr<<"TTCERT";for(int i=0;i<8;i++)std::cerr<<" "<<accepted[i]<<"/"<<eligible[i];std::cerr<<"\n";}
     return res;
 }
 

```

```diff
--- ../../../../mtdp_rc2_source/driver_legal_isolation.cpp	2026-12-25 12:59:40.618600111 +0100
+++ ../../../../mtdp_rc2_source/driver_tt_cert.cpp	2026-12-25 13:40:13.555889847 +0100
@@ -49,7 +49,7 @@
    int depth,mode;cin>>depth>>mode;
    SearchLimits v;v.max_depth=depth;v.max_nodes=(mode>=6?8000000:1600000);v.node_limit_mode=NodeLimitMode::Exact;v.threads=1;v.tt_mb=16;v.nnue=net.get();
    v.params.nmp_min_depth=99;v.params.rfp_max_depth=0;v.params.razor_max_depth=0;v.params.probcut_min_depth=0;v.params.multicut_min_depth=0;v.params.singular_min_depth=99;v.params.lmr_min_depth=99;v.params.lmp_max_depth=0;v.params.use_improving=false;
-   mt_probe_mode=mode; v.params.scan_verify_pruning=(mode!=0 && mode!=6);
+   mt_probe_mode=mode; v.params.scan_verify_pruning=(mode>=10?mode%2!=0:(mode!=0 && mode!=6));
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
j=old.Driver(4,'driver_tt_cert','all')
drivers={m:j for m in range(10,20)}
try:
  with (P/'contrast.jsonl').open('w',buffering=1) as out:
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

### holdout.py
```text
import sys,json,random
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'legal_hint'))
import run as old
import importlib.util
spec=importlib.util.spec_from_file_location('ablation',P.parent.parent/'loss300'/'ablation'/'run.py')
ab=importlib.util.module_from_spec(spec);spec.loader.exec_module(ab);old.ab=ab
old.P=P.parent/'legal_hint'
prev,gs,oo=old.load()
used={r['id'] for r in prev}|{r['id'] for r in json.loads((P.parent/'selection.json').read_text())}
idx=[]
for tag in ('losses','controls'):
 for f in sorted((P.parent.parent/'loss300').glob(tag+'_*.jsonl')):
  for l in f.open():
   g=json.loads(l)
   for r in g['rows']:
    if r['status'] in ('agree','compared') and r['played'].split()[2]=='0' and abs(r['root']['score'])<90:
     idx.append(dict(id=g['id'],white=g['white'],ply=r['ply'],fen=r['fen'],outcome=tag,phase=old.phase(r['fen'])))
rng=random.Random(20270106);rng.shuffle(idx)
cs=[]
for ph in range(3):
 n=0
 for r in idx:
  if r['phase']!=ph or r['id'] in used:continue
  cs.append(r);used.add(r['id']);n+=1
  if n==4:break
 assert n==4
rng.shuffle(cs)
(P/'holdout_selection.json').write_text(json.dumps(cs,sort_keys=True))
old.P=P
j=old.Driver(4,'driver_tt_cert','holdout')
try:
 with (P/'holdout.jsonl').open('w',buffering=1) as out:
  for i,r in enumerate(cs):
   rr={}
   # alternating order, no new probe in holdout; no-TT oracle within conservative mode
   for mode in ([0,6,20] if i%2==0 else [20,6,0]):
    old.prepare(j,r,gs[r['id'],r['white']],oo[r['id']])
    j.log.write('ROOT '+str(mode)+' '+json.dumps(r)+'\n');j.log.flush()
    # all baseline mode 0 cap 1.6M, no-TT/equal 8M, mark unfinished
    v=j.send(f'HINT 8 {mode}').split()
    assert v[0]=='BEST';rr[mode]=v
   out.write(json.dumps(dict(r,arms=rr))+'\n')
   print(r['id'],[(m,v[6],v[7],v[8],v[10]) for m,v in rr.items()],flush=True)
finally:j.close()

```

### holdout_selection.json
```text
[{"fen": "B:W26,38,K3,K6:B15,K41", "id": 108, "outcome": "losses", "phase": 0, "ply": 99, "white": false}, {"fen": "W:W29,30,35,36,43,47,48:B4,9,12,13,21,22,27", "id": 24, "outcome": "losses", "phase": 1, "ply": 78, "white": true}, {"fen": "W:W33,36,38,42,43,48:B11,13,14,18,25,27", "id": 105, "outcome": "losses", "phase": 0, "ply": 74, "white": true}, {"fen": "B:W27,30,34,36,39,40,41,42,43,44,45,47,48,49:B1,2,3,4,5,7,8,10,11,12,14,15,16,18", "id": 116, "outcome": "losses", "phase": 2, "ply": 21, "white": false}, {"fen": "W:W14:B27,32,K35", "id": 45, "outcome": "losses", "phase": 0, "ply": 128, "white": true}, {"fen": "B:W25,28,31,32,33,34,35,38,39,42,43,44,45,46,47,48,49,50:B1,2,3,4,5,6,7,8,9,10,13,14,15,16,17,18,19,24", "id": 30, "outcome": "losses", "phase": 2, "ply": 15, "white": false}, {"fen": "B:W47,48,K2,K35,K45:B15,25,36,K5", "id": 10, "outcome": "losses", "phase": 0, "ply": 119, "white": false}, {"fen": "W:W29,33,36,37,39,41,45,47,48,49:B2,3,7,8,11,15,16,17,18,19,20,21", "id": 1, "outcome": "losses", "phase": 1, "ply": 46, "white": true}, {"fen": "W:W29,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,48,49:B3,4,5,6,7,8,9,10,11,12,13,14,15,17,18,19,20,21", "id": 140, "outcome": "losses", "phase": 2, "ply": 10, "white": true}, {"fen": "W:W28,32,33,34,36,37,38,39,40,41,42,43,44,48:B1,2,3,6,8,9,10,11,12,13,14,15,17,18,25,30", "id": 181, "outcome": "losses", "phase": 2, "ply": 24, "white": true}, {"fen": "W:W15,26,30,34,35,36,42:B4,9,11,12,17,21,28,33", "id": 43, "outcome": "losses", "phase": 1, "ply": 94, "white": true}, {"fen": "W:W24,26,32,37,38,39,47,49:B6,9,13,15,16,23,45", "id": 64, "outcome": "losses", "phase": 1, "ply": 76, "white": true}]
```

### contrast.jsonl
```text
{"id": 164, "white": true, "ply": 102, "fen": "W:W42,48,K7:B3,14,16,35,K28", "outcome": "losses", "phase": 0, "arms": {"10": ["BEST", "7", "18", "0", "0", "0", "257905", "8", "-212", "96.5379", "96.535", "0"], "11": ["BEST", "7", "18", "0", "0", "0", "322203", "8", "-212", "605.164", "604.494", "0"], "12": ["BEST", "7", "18", "0", "0", "0", "329643", "8", "-211", "133.367", "133.367", "0"], "13": ["BEST", "7", "18", "0", "0", "0", "446933", "8", "-211", "823.052", "823.014", "0"], "14": ["BEST", "7", "18", "0", "0", "0", "355356", "8", "-212", "118.262", "118.261", "0"], "15": ["BEST", "7", "18", "0", "0", "0", "444078", "8", "-212", "789.474", "788.798", "0"], "16": ["BEST", "7", "18", "0", "0", "0", "346642", "8", "-212", "122.032", "122.033", "0"], "17": ["BEST", "7", "18", "0", "0", "0", "434937", "8", "-212", "634.95", "634.935", "0"], "18": ["BEST", "7", "18", "0", "0", "0", "295020", "8", "-212", "93.6874", "93.676", "0"], "19": ["BEST", "7", "18", "0", "0", "0", "376337", "8", "-212", "599.436", "599.39", "0"]}}
{"id": 50, "white": false, "ply": 135, "fen": "B:W13,K4,K19,K22:B6,K29", "outcome": "losses", "phase": 0, "arms": {"10": ["BEST", "29", "7", "0", "0", "0", "897750", "8", "-326", "372.081", "371.462", "0"], "11": ["BEST", "29", "7", "0", "0", "0", "1038611", "8", "-326", "1116.83", "1116.74", "0"], "12": ["BEST", "29", "7", "0", "0", "0", "1337900", "8", "-330", "525.22", "525.202", "0"], "13": ["BEST", "29", "7", "0", "0", "0", "2483689", "8", "-326", "2268.68", "2267.9", "0"], "14": ["BEST", "29", "7", "0", "0", "0", "1452774", "8", "-326", "606.738", "605.957", "0"], "15": ["BEST", "29", "7", "0", "0", "0", "1940094", "8", "-326", "1931.19", "1930.43", "0"], "16": ["BEST", "29", "7", "0", "0", "0", "1411613", "8", "-326", "559.704", "559.683", "0"], "17": ["BEST", "29", "7", "0", "0", "0", "1887647", "8", "-326", "1803.75", "1798.41", "0"], "18": ["BEST", "29", "7", "0", "0", "0", "859257", "8", "-326", "392.697", "392.687", "0"], "19": ["BEST", "29", "7", "0", "0", "0", "1050054", "8", "-326", "1186.47", "1183.64", "0"]}}
{"id": 89, "white": false, "ply": 125, "fen": "B:W11,36,K2,K50:B8,13,30,K1", "outcome": "losses", "phase": 0, "arms": {"10": ["BEST", "1", "7", "0", "0", "0", "87894", "8", "-203", "36.2946", "36.295", "0"], "11": ["BEST", "1", "7", "0", "0", "0", "116836", "8", "-203", "283.642", "283.632", "0"], "12": ["BEST", "30", "35", "0", "0", "0", "174700", "8", "-206", "65.8613", "65.861", "0"], "13": ["BEST", "1", "7", "0", "0", "0", "189357", "8", "-205", "489.747", "487.214", "0"], "14": ["BEST", "1", "7", "0", "0", "0", "158305", "8", "-203", "50.7909", "50.791", "0"], "15": ["BEST", "1", "7", "0", "0", "0", "189029", "8", "-203", "499.016", "499.008", "0"], "16": ["BEST", "1", "7", "0", "0", "0", "143250", "8", "-203", "48.9921", "48.992", "0"], "17": ["BEST", "1", "7", "0", "0", "0", "171746", "8", "-203", "389.006", "388.116", "0"], "18": ["BEST", "1", "7", "0", "0", "0", "99146", "8", "-203", "33.6939", "33.694", "0"], "19": ["BEST", "1", "7", "0", "0", "0", "140896", "8", "-203", "311.066", "311.049", "0"]}}
{"id": 17, "white": false, "ply": 105, "fen": "B:W19,25,48,K4:B12,17,K49", "outcome": "losses", "phase": 0, "arms": {"10": ["BEST", "49", "32", "0", "0", "0", "85736", "8", "-106", "27.0597", "27.059", "0"], "11": ["BEST", "49", "32", "0", "0", "0", "117838", "8", "-106", "293.719", "293.712", "0"], "12": ["BEST", "49", "32", "0", "0", "0", "105777", "8", "-106", "32.3553", "32.355", "0"], "13": ["BEST", "49", "32", "0", "0", "0", "145626", "8", "-106", "366.181", "366.163", "0"], "14": ["BEST", "49", "32", "0", "0", "0", "107175", "8", "-106", "34.5179", "34.518", "0"], "15": ["BEST", "49", "32", "0", "0", "0", "146359", "8", "-106", "367.112", "367.101", "0"], "16": ["BEST", "49", "32", "0", "0", "0", "103141", "8", "-106", "32.8134", "32.814", "0"], "17": ["BEST", "49", "32", "0", "0", "0", "141292", "8", "-106", "359.861", "359.059", "0"], "18": ["BEST", "49", "32", "0", "0", "0", "92814", "8", "-106", "29.1343", "29.135", "0"], "19": ["BEST", "49", "32", "0", "0", "0", "123875", "8", "-106", "306.577", "306.578", "0"]}}
{"id": 176, "white": false, "ply": 119, "fen": "B:W26,48,K1,K2,K50:B15,25,K18", "outcome": "losses", "phase": 0, "arms": {"10": ["BEST", "18", "9", "0", "0", "0", "593547", "8", "-394", "222.963", "222.956", "0"], "11": ["BEST", "18", "9", "0", "0", "0", "514601", "8", "-394", "609.669", "608.425", "0"], "12": ["BEST", "18", "9", "0", "0", "0", "1513987", "8", "-394", "561.217", "560.49", "0"], "13": ["BEST", "18", "9", "0", "0", "0", "709200", "8", "-394", "853.53", "853.416", "0"], "14": ["BEST", "18", "9", "0", "0", "0", "1543828", "8", "-394", "594.763", "594.758", "0"], "15": ["BEST", "18", "9", "0", "0", "0", "693624", "8", "-394", "810.584", "809.853", "0"], "16": ["BEST", "18", "9", "0", "0", "0", "1520043", "8", "-394", "549.292", "549.27", "0"], "17": ["BEST", "18", "9", "0", "0", "0", "690726", "8", "-394", "813.742", "813.736", "0"], "18": ["BEST", "18", "9", "0", "0", "0", "685564", "8", "-394", "265.318", "265.311", "0"], "19": ["BEST", "18", "9", "0", "0", "0", "492375", "8", "-394", "631.79", "631.777", "0"]}}
{"id": 91, "white": false, "ply": 167, "fen": "B:WK45:B35,K50", "outcome": "losses", "phase": 0, "arms": {"10": ["BEST", "50", "28", "0", "0", "0", "26947", "8", "5", "10.351", "10.351", "0"], "11": ["BEST", "50", "28", "0", "0", "0", "44433", "8", "5", "113.494", "113.494", "0"], "12": ["BEST", "50", "28", "0", "0", "0", "72094", "8", "5", "20.4364", "20.436", "0"], "13": ["BEST", "50", "28", "0", "0", "0", "109885", "8", "5", "233.123", "233.122", "0"], "14": ["BEST", "50", "28", "0", "0", "0", "71831", "8", "5", "19.5726", "19.572", "0"], "15": ["BEST", "50", "28", "0", "0", "0", "109180", "8", "5", "231.104", "231.102", "0"], "16": ["BEST", "50", "28", "0", "0", "0", "70583", "8", "5", "19.699", "19.699", "0"], "17": ["BEST", "50", "28", "0", "0", "0", "107606", "8", "5", "206.663", "206.652", "0"], "18": ["BEST", "50", "28", "0", "0", "0", "29329", "8", "5", "7.5433", "7.543", "0"], "19": ["BEST", "50", "28", "0", "0", "0", "47274", "8", "5", "112.781", "112.782", "0"]}}

```

### holdout.jsonl
```text
{"id": 108, "white": false, "ply": 99, "fen": "B:W26,38,K3,K6:B15,K41", "outcome": "losses", "phase": 0, "arms": {"0": ["BEST", "41", "23", "0", "0", "0", "181684", "8", "-238", "55.1689", "55.165", "0"], "6": ["BEST", "41", "23", "0", "0", "0", "515443", "8", "-238", "160.931", "160.931", "0"], "20": ["BEST", "41", "23", "0", "0", "0", "259874", "8", "-238", "82.0325", "82.033", "0"]}}
{"id": 24, "white": true, "ply": 78, "fen": "W:W29,30,35,36,43,47,48:B4,9,12,13,21,22,27", "outcome": "losses", "phase": 1, "arms": {"20": ["BEST", "30", "24", "0", "0", "0", "81505", "8", "-5", "15.0096", "15.01", "0"], "6": ["BEST", "30", "24", "0", "0", "0", "132611", "8", "-5", "21.9316", "21.932", "0"], "0": ["BEST", "30", "24", "0", "0", "0", "81501", "8", "-5", "13.2426", "13.243", "0"]}}
{"id": 105, "white": true, "ply": 74, "fen": "W:W33,36,38,42,43,48:B11,13,14,18,25,27", "outcome": "losses", "phase": 0, "arms": {"0": ["BEST", "42", "37", "0", "0", "0", "36388", "8", "-1", "6.29402", "6.294", "0"], "6": ["BEST", "42", "37", "0", "0", "0", "67845", "8", "-1", "10.9339", "10.935", "0"], "20": ["BEST", "42", "37", "0", "0", "0", "36388", "8", "-1", "5.60072", "5.6", "0"]}}
{"id": 116, "white": false, "ply": 21, "fen": "B:W27,30,34,36,39,40,41,42,43,44,45,47,48,49:B1,2,3,4,5,7,8,10,11,12,14,15,16,18", "outcome": "losses", "phase": 2, "arms": {"20": ["BEST", "11", "17", "0", "0", "0", "229397", "8", "18", "37.6343", "37.635", "0"], "6": ["BEST", "11", "17", "0", "0", "0", "367554", "8", "18", "56.4452", "56.446", "0"], "0": ["BEST", "11", "17", "0", "0", "0", "229397", "8", "18", "36.5168", "36.518", "0"]}}
{"id": 45, "white": true, "ply": 128, "fen": "W:W14:B27,32,K35", "outcome": "losses", "phase": 0, "arms": {"0": ["BEST", "14", "10", "0", "0", "0", "14583", "8", "-24", "3.43857", "3.437", "0"], "6": ["BEST", "14", "10", "0", "0", "0", "56812", "8", "-24", "13.1013", "13.101", "0"], "20": ["BEST", "14", "10", "0", "0", "0", "15257", "8", "-24", "3.38175", "3.381", "0"]}}
{"id": 30, "white": false, "ply": 15, "fen": "B:W25,28,31,32,33,34,35,38,39,42,43,44,45,46,47,48,49,50:B1,2,3,4,5,6,7,8,9,10,13,14,15,16,17,18,19,24", "outcome": "losses", "phase": 2, "arms": {"20": ["BEST", "18", "22", "0", "0", "0", "427416", "8", "-9", "68.7054", "68.707", "0"], "6": ["BEST", "18", "22", "0", "0", "0", "714829", "8", "-9", "111.809", "111.801", "0"], "0": ["BEST", "18", "22", "0", "0", "0", "427416", "8", "-9", "66.6523", "66.644", "0"]}}
{"id": 10, "white": false, "ply": 119, "fen": "B:W47,48,K2,K35,K45:B15,25,36,K5", "outcome": "losses", "phase": 0, "arms": {"0": ["BEST", "5", "46", "0", "0", "0", "229360", "8", "-350", "83.1087", "83.103", "0"], "6": ["BEST", "25", "30", "0", "0", "0", "470868", "8", "-349", "168.619", "168.62", "0"], "20": ["BEST", "25", "30", "0", "0", "0", "211506", "8", "-349", "78.0751", "78.076", "0"]}}
{"id": 1, "white": true, "ply": 46, "fen": "W:W29,33,36,37,39,41,45,47,48,49:B2,3,7,8,11,15,16,17,18,19,20,21", "outcome": "losses", "phase": 1, "arms": {"20": ["BEST", "37", "32", "0", "0", "0", "369533", "8", "-210", "70.3203", "70.321", "0"], "6": ["BEST", "37", "32", "0", "0", "0", "575525", "8", "-210", "99.3788", "99.38", "0"], "0": ["BEST", "37", "32", "0", "0", "0", "369529", "8", "-210", "67.6453", "67.646", "0"]}}
{"id": 140, "white": true, "ply": 10, "fen": "W:W29,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,48,49:B3,4,5,6,7,8,9,10,11,12,13,14,15,17,18,19,20,21", "outcome": "losses", "phase": 2, "arms": {"0": ["BEST", "37", "31", "0", "0", "0", "45141", "8", "-4", "7.00152", "7.001", "0"], "6": ["BEST", "37", "31", "0", "0", "0", "58946", "8", "-4", "8.98646", "8.986", "0"], "20": ["BEST", "37", "31", "0", "0", "0", "45141", "8", "-4", "6.95577", "6.956", "0"]}}
{"id": 181, "white": true, "ply": 24, "fen": "W:W28,32,33,34,36,37,38,39,40,41,42,43,44,48:B1,2,3,6,8,9,10,11,12,13,14,15,17,18,25,30", "outcome": "losses", "phase": 2, "arms": {"20": ["BEST", "28", "23", "0", "0", "0", "27335", "8", "-101", "4.45634", "4.457", "0"], "6": ["BEST", "28", "23", "0", "0", "0", "41951", "8", "-101", "6.90068", "6.901", "0"], "0": ["BEST", "28", "23", "0", "0", "0", "27335", "8", "-101", "4.20155", "4.202", "0"]}}
{"id": 43, "white": true, "ply": 94, "fen": "W:W15,26,30,34,35,36,42:B4,9,11,12,17,21,28,33", "outcome": "losses", "phase": 1, "arms": {"0": ["BEST", "36", "31", "0", "0", "0", "26954", "8", "-116", "4.96327", "4.963", "0"], "6": ["BEST", "36", "31", "0", "0", "0", "37168", "8", "-116", "6.20479", "6.204", "0"], "20": ["BEST", "36", "31", "0", "0", "0", "26954", "8", "-116", "4.39353", "4.393", "0"]}}
{"id": 64, "white": true, "ply": 76, "fen": "W:W24,26,32,37,38,39,47,49:B6,9,13,15,16,23,45", "outcome": "losses", "phase": 1, "arms": {"20": ["BEST", "37", "31", "0", "0", "0", "78318", "8", "-92", "19.5808", "19.581", "0"], "6": ["BEST", "37", "31", "0", "0", "0", "162726", "8", "-92", "38.9979", "38.999", "0"], "0": ["BEST", "37", "31", "0", "0", "0", "77954", "8", "-92", "17.3985", "17.398", "0"]}}

```

### driver_tt_cert-4-all.stderr
```text
ROOT 10 {"id": 164, "white": true, "ply": 102, "fen": "W:W42,48,K7:B3,14,16,35,K28", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 257905 -212 8 0
TTCERT 30269/30269 11047/30269 19255/30269 9213/30269 2119/30269 4789/30269 8201/30269 3433/30269
ROOT 11 {"id": 164, "white": true, "ply": 102, "fen": "W:W42,48,K7:B3,14,16,35,K28", "outcome": "losses", "phase": 0}
MTDPHINT 1971 3098 322203 -212 8 64189
TTCERT 29421/29421 10796/29421 18983/29421 8575/29421 1980/29421 4205/29421 7913/29421 2927/29421
ROOT 12 {"id": 164, "white": true, "ply": 102, "fen": "W:W42,48,K7:B3,14,16,35,K28", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 329643 -211 8 0
TTCERT 35010/35010 17711/35010 20794/35010 8899/35010 5149/35010 9066/35010 14213/35010 5819/35010
ROOT 13 {"id": 164, "white": true, "ply": 102, "fen": "W:W42,48,K7:B3,14,16,35,K28", "outcome": "losses", "phase": 0}
MTDPHINT 3201 4687 446933 -211 8 90574
TTCERT 39971/39971 18848/39971 22826/39971 9840/39971 5401/39971 9010/39971 14712/39971 5556/39971
ROOT 14 {"id": 164, "white": true, "ply": 102, "fen": "W:W42,48,K7:B3,14,16,35,K28", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 355356 -212 8 0
TTCERT 46183/46183 16664/46183 29239/46183 15292/46183 4879/46183 8385/46183 13236/46183 5299/46183
ROOT 15 {"id": 164, "white": true, "ply": 102, "fen": "W:W42,48,K7:B3,14,16,35,K28", "outcome": "losses", "phase": 0}
MTDPHINT 2824 4215 444078 -212 8 80595
TTCERT 47885/47885 16663/47885 29914/47885 15324/47885 4909/47885 7744/47885 12824/47885 4570/47885
ROOT 16 {"id": 164, "white": true, "ply": 102, "fen": "W:W42,48,K7:B3,14,16,35,K28", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 346642 -212 8 0
TTCERT 44182/44182 15558/44182 27111/44182 13332/44182 3801/44182 7299/44182 11981/44182 4693/44182
ROOT 17 {"id": 164, "white": true, "ply": 102, "fen": "W:W42,48,K7:B3,14,16,35,K28", "outcome": "losses", "phase": 0}
MTDPHINT 2383 3750 434937 -212 8 78121
TTCERT 46164/46164 15636/46164 28113/46164 13652/46164 3909/46164 6749/46164 11713/46164 3968/46164
ROOT 18 {"id": 164, "white": true, "ply": 102, "fen": "W:W42,48,K7:B3,14,16,35,K28", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 295020 -212 8 0
TTCERT 34525/34525 13011/34525 22040/34525 11001/34525 2976/34525 6016/34525 9902/34525 4094/34525
ROOT 19 {"id": 164, "white": true, "ply": 102, "fen": "W:W42,48,K7:B3,14,16,35,K28", "outcome": "losses", "phase": 0}
MTDPHINT 2196 3450 376337 -212 8 71120
TTCERT 36842/36842 13226/36842 23575/36842 11512/36842 3079/36842 5641/36842 9843/36842 3594/36842
ROOT 10 {"id": 50, "white": false, "ply": 135, "fen": "B:W13,K4,K19,K22:B6,K29", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 897750 -326 8 0
TTCERT 102630/102630 20681/102630 50630/102630 24852/102630 3845/102630 7582/102630 16400/102630 4948/102630
ROOT 11 {"id": 50, "white": false, "ply": 135, "fen": "B:W13,K4,K19,K22:B6,K29", "outcome": "losses", "phase": 0}
MTDPHINT 2874 5232 1038611 -326 8 169019
TTCERT 100706/100706 22360/100706 49515/100706 23580/100706 4631/100706 8447/100706 16994/100706 5198/100706
ROOT 12 {"id": 50, "white": false, "ply": 135, "fen": "B:W13,K4,K19,K22:B6,K29", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 1337900 -330 8 0
TTCERT 170160/170160 41348/170160 56973/170160 17883/170160 8466/170160 15776/170160 36318/170160 10541/170160
ROOT 13 {"id": 50, "white": false, "ply": 135, "fen": "B:W13,K4,K19,K22:B6,K29", "outcome": "losses", "phase": 0}
MTDPHINT 5045 9077 2483689 -326 8 274990
TTCERT 346069/346069 63993/346069 96832/346069 32227/346069 12693/346069 25626/346069 55102/346069 17875/346069
ROOT 14 {"id": 50, "white": false, "ply": 135, "fen": "B:W13,K4,K19,K22:B6,K29", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 1452774 -326 8 0
TTCERT 206085/206085 48766/206085 97652/206085 47218/206085 12037/206085 20599/206085 42491/206085 12851/206085
ROOT 15 {"id": 50, "white": false, "ply": 135, "fen": "B:W13,K4,K19,K22:B6,K29", "outcome": "losses", "phase": 0}
MTDPHINT 4283 7836 1940094 -326 8 260588
TTCERT 266377/266377 56859/266377 117026/266377 56367/266377 13804/266377 24015/266377 48352/266377 15685/266377
ROOT 16 {"id": 50, "white": false, "ply": 135, "fen": "B:W13,K4,K19,K22:B6,K29", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 1411613 -326 8 0
TTCERT 192173/192173 45987/192173 83306/192173 35246/192173 8949/192173 17768/192173 38954/192173 12107/192173
ROOT 17 {"id": 50, "white": false, "ply": 135, "fen": "B:W13,K4,K19,K22:B6,K29", "outcome": "losses", "phase": 0}
MTDPHINT 3892 7383 1887647 -326 8 258425
TTCERT 249667/249667 53298/249667 100515/249667 41975/249667 9994/249667 20502/249667 44177/249667 14818/249667
ROOT 18 {"id": 50, "white": false, "ply": 135, "fen": "B:W13,K4,K19,K22:B6,K29", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 859257 -326 8 0
TTCERT 99420/99420 24072/99420 49857/99420 24650/99420 5143/99420 9657/99420 18665/99420 6136/99420
ROOT 19 {"id": 50, "white": false, "ply": 135, "fen": "B:W13,K4,K19,K22:B6,K29", "outcome": "losses", "phase": 0}
MTDPHINT 2767 5004 1050054 -326 8 159550
TTCERT 101557/101557 24104/101557 52341/101557 24851/101557 5028/101557 9366/101557 18212/101557 6026/101557
ROOT 10 {"id": 89, "white": false, "ply": 125, "fen": "B:W11,36,K2,K50:B8,13,30,K1", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 87894 -203 8 0
TTCERT 5919/5919 5094/5919 4703/5919 761/5919 396/5919 1728/5919 4261/5919 1568/5919
ROOT 11 {"id": 89, "white": false, "ply": 125, "fen": "B:W11,36,K2,K50:B8,13,30,K1", "outcome": "losses", "phase": 0}
MTDPHINT 1211 1652 116836 -203 8 28753
TTCERT 6041/6041 4997/6041 4589/6041 798/6041 354/6041 1997/6041 3940/6041 1842/6041
ROOT 12 {"id": 89, "white": false, "ply": 125, "fen": "B:W11,36,K2,K50:B8,13,30,K1", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 174700 -206 8 0
TTCERT 20847/20847 18146/20847 17462/20847 5846/20847 4610/20847 8640/20847 16092/20847 7388/20847
ROOT 13 {"id": 89, "white": false, "ply": 125, "fen": "B:W11,36,K2,K50:B8,13,30,K1", "outcome": "losses", "phase": 0}
MTDPHINT 2374 3041 189357 -205 8 54601
TTCERT 15123/15123 12906/15123 12145/15123 4481/15123 3464/15123 7412/15123 11014/15123 6059/15123
ROOT 14 {"id": 89, "white": false, "ply": 125, "fen": "B:W11,36,K2,K50:B8,13,30,K1", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 158305 -203 8 0
TTCERT 21302/21302 17497/21302 18841/21302 7473/21302 4366/21302 8222/21302 15579/21302 7131/21302
ROOT 15 {"id": 89, "white": false, "ply": 125, "fen": "B:W11,36,K2,K50:B8,13,30,K1", "outcome": "losses", "phase": 0}
MTDPHINT 2404 3053 189029 -203 8 52051
TTCERT 16324/16324 12854/16324 13751/16324 5975/16324 3317/16324 7297/16324 10856/16324 6040/16324
ROOT 16 {"id": 89, "white": false, "ply": 125, "fen": "B:W11,36,K2,K50:B8,13,30,K1", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 143250 -203 8 0
TTCERT 17401/17401 16388/17401 14722/17401 3580/17401 3263/17401 7113/17401 14252/17401 6216/17401
ROOT 17 {"id": 89, "white": false, "ply": 125, "fen": "B:W11,36,K2,K50:B8,13,30,K1", "outcome": "losses", "phase": 0}
MTDPHINT 1838 2482 171746 -203 8 48307
TTCERT 13061/13061 11832/13061 10246/13061 2693/13061 2292/13061 6272/13061 9608/13061 5221/13061
ROOT 18 {"id": 89, "white": false, "ply": 125, "fen": "B:W11,36,K2,K50:B8,13,30,K1", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 99146 -203 8 0
TTCERT 8256/8256 6923/8256 6205/8256 1473/8256 961/8256 2845/8256 5337/8256 2549/8256
ROOT 19 {"id": 89, "white": false, "ply": 125, "fen": "B:W11,36,K2,K50:B8,13,30,K1", "outcome": "losses", "phase": 0}
MTDPHINT 1371 1882 140896 -203 8 34989
TTCERT 7974/7974 6539/7974 5952/7974 1434/7974 845/7974 3042/7974 5023/7974 2722/7974
ROOT 10 {"id": 17, "white": false, "ply": 105, "fen": "B:W19,25,48,K4:B12,17,K49", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 85736 -106 8 0
TTCERT 6567/6567 5438/6567 5262/6567 1300/6567 869/6567 2131/6567 4486/6567 1550/6567
ROOT 11 {"id": 17, "white": false, "ply": 105, "fen": "B:W19,25,48,K4:B12,17,K49", "outcome": "losses", "phase": 0}
MTDPHINT 1197 1883 117838 -106 8 30654
TTCERT 6647/6647 5648/6647 5646/6647 1257/6647 910/6647 2392/6647 4853/6647 1816/6647
ROOT 12 {"id": 17, "white": false, "ply": 105, "fen": "B:W19,25,48,K4:B12,17,K49", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 105777 -106 8 0
TTCERT 7889/7889 7034/7889 6526/7889 2157/7889 1931/7889 3289/7889 5989/7889 1981/7889
ROOT 13 {"id": 17, "white": false, "ply": 105, "fen": "B:W19,25,48,K4:B12,17,K49", "outcome": "losses", "phase": 0}
MTDPHINT 1585 2337 145626 -106 8 36276
TTCERT 8522/8522 7488/8522 6913/8522 2071/8522 1908/8522 3554/8522 6337/8522 2284/8522
ROOT 14 {"id": 17, "white": false, "ply": 105, "fen": "B:W19,25,48,K4:B12,17,K49", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 107175 -106 8 0
TTCERT 8351/8351 7038/8351 6979/8351 2562/8351 1930/8351 3292/8351 5988/8351 1982/8351
ROOT 15 {"id": 17, "white": false, "ply": 105, "fen": "B:W19,25,48,K4:B12,17,K49", "outcome": "losses", "phase": 0}
MTDPHINT 1585 2341 146359 -106 8 36307
TTCERT 8803/8803 7488/8803 7187/8803 2341/8803 1908/8803 3554/8803 6337/8803 2284/8803
ROOT 16 {"id": 17, "white": false, "ply": 105, "fen": "B:W19,25,48,K4:B12,17,K49", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 103141 -106 8 0
TTCERT 8051/8051 6834/8051 6654/8051 2248/8051 1725/8051 3089/8051 5759/8051 1796/8051
ROOT 17 {"id": 17, "white": false, "ply": 105, "fen": "B:W19,25,48,K4:B12,17,K49", "outcome": "losses", "phase": 0}
MTDPHINT 1506 2260 141292 -106 8 36040
TTCERT 8452/8452 7272/8452 6875/8452 1979/8452 1674/8452 3332/8452 6148/8452 2073/8452
ROOT 18 {"id": 17, "white": false, "ply": 105, "fen": "B:W19,25,48,K4:B12,17,K49", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 92814 -106 8 0
TTCERT 6863/6863 5892/6863 5615/6863 1549/6863 1152/6863 2389/6863 4874/6863 1602/6863
ROOT 19 {"id": 17, "white": false, "ply": 105, "fen": "B:W19,25,48,K4:B12,17,K49", "outcome": "losses", "phase": 0}
MTDPHINT 1249 1949 123875 -106 8 32224
TTCERT 7083/7083 6120/7083 5865/7083 1428/7083 1134/7083 2650/7083 5133/7083 1895/7083
ROOT 10 {"id": 176, "white": false, "ply": 119, "fen": "B:W26,48,K1,K2,K50:B15,25,K18", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 593547 -394 8 0
TTCERT 55381/55381 13847/55381 23329/55381 9154/55381 2318/55381 3836/55381 10735/55381 2257/55381
ROOT 11 {"id": 176, "white": false, "ply": 119, "fen": "B:W26,48,K1,K2,K50:B15,25,K18", "outcome": "losses", "phase": 0}
MTDPHINT 1756 2951 514601 -394 8 77990
TTCERT 28250/28250 11760/28250 14831/28250 5502/28250 2399/28250 3680/28250 9596/28250 2044/28250
ROOT 12 {"id": 176, "white": false, "ply": 119, "fen": "B:W26,48,K1,K2,K50:B15,25,K18", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 1513987 -394 8 0
TTCERT 188188/188188 44866/188188 52443/188188 14832/188188 8589/188188 13628/188188 38261/188188 8438/188188
ROOT 13 {"id": 176, "white": false, "ply": 119, "fen": "B:W26,48,K1,K2,K50:B15,25,K18", "outcome": "losses", "phase": 0}
MTDPHINT 2904 4179 709200 -394 8 88460
TTCERT 50715/50715 22367/50715 24424/50715 8861/50715 6857/50715 9079/50715 19807/50715 4899/50715
ROOT 14 {"id": 176, "white": false, "ply": 119, "fen": "B:W26,48,K1,K2,K50:B15,25,K18", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 1543828 -394 8 0
TTCERT 207345/207345 44191/207345 66552/207345 25399/207345 8316/207345 13107/207345 37602/207345 8229/207345
ROOT 15 {"id": 176, "white": false, "ply": 119, "fen": "B:W26,48,K1,K2,K50:B15,25,K18", "outcome": "losses", "phase": 0}
MTDPHINT 2900 4172 693624 -394 8 86188
TTCERT 53310/53310 22145/53310 27158/53310 10950/53310 6700/53310 8796/53310 19652/53310 4707/53310
ROOT 16 {"id": 176, "white": false, "ply": 119, "fen": "B:W26,48,K1,K2,K50:B15,25,K18", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 1520043 -394 8 0
TTCERT 196858/196858 41634/196858 56200/196858 17164/196858 5852/196858 10562/196858 34717/196858 7700/196858
ROOT 17 {"id": 176, "white": false, "ply": 119, "fen": "B:W26,48,K1,K2,K50:B15,25,K18", "outcome": "losses", "phase": 0}
MTDPHINT 2712 3975 690726 -394 8 85253
TTCERT 51727/51727 21544/51727 25220/51727 9250/51727 6003/51727 8075/51727 18898/51727 4416/51727
ROOT 18 {"id": 176, "white": false, "ply": 119, "fen": "B:W26,48,K1,K2,K50:B15,25,K18", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 685564 -394 8 0
TTCERT 63382/63382 17866/63382 27007/63382 10849/63382 3395/63382 5612/63382 13124/63382 3400/63382
ROOT 19 {"id": 176, "white": false, "ply": 119, "fen": "B:W26,48,K1,K2,K50:B15,25,K18", "outcome": "losses", "phase": 0}
MTDPHINT 1803 2922 492375 -394 8 71546
TTCERT 26763/26763 12607/26763 14757/26763 5188/26763 2802/26763 4326/26763 10541/26763 2419/26763
ROOT 10 {"id": 91, "white": false, "ply": 167, "fen": "B:WK45:B35,K50", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 26947 5 8 0
TTCERT 6195/6195 2498/6195 2672/6195 613/6195 246/6195 731/6195 2305/6195 574/6195
ROOT 11 {"id": 91, "white": false, "ply": 167, "fen": "B:WK45:B35,K50", "outcome": "losses", "phase": 0}
MTDPHINT 110 720 44433 5 8 17479
TTCERT 6195/6195 2498/6195 2672/6195 613/6195 246/6195 731/6195 2305/6195 574/6195
ROOT 12 {"id": 91, "white": false, "ply": 167, "fen": "B:WK45:B35,K50", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 72094 5 8 0
TTCERT 23373/23373 5673/23373 6783/23373 2186/23373 967/23373 1772/23373 5564/23373 1368/23373
ROOT 13 {"id": 91, "white": false, "ply": 167, "fen": "B:WK45:B35,K50", "outcome": "losses", "phase": 0}
MTDPHINT 229 1453 109885 5 8 37792
TTCERT 23373/23373 5673/23373 6783/23373 2186/23373 967/23373 1772/23373 5564/23373 1368/23373
ROOT 14 {"id": 91, "white": false, "ply": 167, "fen": "B:WK45:B35,K50", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 71831 5 8 0
TTCERT 23066/23066 5567/23066 6776/23066 2255/23066 934/23066 1818/23066 5455/23066 1437/23066
ROOT 15 {"id": 91, "white": false, "ply": 167, "fen": "B:WK45:B35,K50", "outcome": "losses", "phase": 0}
MTDPHINT 227 1445 109180 5 8 37338
TTCERT 23066/23066 5567/23066 6776/23066 2255/23066 934/23066 1818/23066 5455/23066 1437/23066
ROOT 16 {"id": 91, "white": false, "ply": 167, "fen": "B:WK45:B35,K50", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 70583 5 8 0
TTCERT 22795/22795 5433/22795 6372/22795 1971/22795 787/22795 1684/22795 5188/22795 1303/22795
ROOT 17 {"id": 91, "white": false, "ply": 167, "fen": "B:WK45:B35,K50", "outcome": "losses", "phase": 0}
MTDPHINT 113 1331 107606 5 8 37012
TTCERT 22795/22795 5433/22795 6372/22795 1971/22795 787/22795 1684/22795 5188/22795 1303/22795
ROOT 18 {"id": 91, "white": false, "ply": 167, "fen": "B:WK45:B35,K50", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 29329 5 8 0
TTCERT 6930/6930 2534/6930 2877/6930 706/6930 277/6930 753/6930 2448/6930 583/6930
ROOT 19 {"id": 91, "white": false, "ply": 167, "fen": "B:WK45:B35,K50", "outcome": "losses", "phase": 0}
MTDPHINT 112 739 47274 5 8 17937
TTCERT 6930/6930 2534/6930 2877/6930 706/6930 277/6930 753/6930 2448/6930 583/6930

```

### driver_tt_cert-4-holdout.stderr
```text
ROOT 0 {"id": 108, "white": false, "ply": 99, "fen": "B:W26,38,K3,K6:B15,K41", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 181684 -238 8 0
ROOT 6 {"id": 108, "white": false, "ply": 99, "fen": "B:W26,38,K3,K6:B15,K41", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 515443 -238 8 0
ROOT 20 {"id": 108, "white": false, "ply": 99, "fen": "B:W26,38,K3,K6:B15,K41", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 259874 -238 8 0
ROOT 20 {"id": 24, "white": true, "ply": 78, "fen": "W:W29,30,35,36,43,47,48:B4,9,12,13,21,22,27", "outcome": "losses", "phase": 1}
MTDPHINT 0 0 81505 -5 8 0
ROOT 6 {"id": 24, "white": true, "ply": 78, "fen": "W:W29,30,35,36,43,47,48:B4,9,12,13,21,22,27", "outcome": "losses", "phase": 1}
MTDPHINT 0 0 132611 -5 8 0
ROOT 0 {"id": 24, "white": true, "ply": 78, "fen": "W:W29,30,35,36,43,47,48:B4,9,12,13,21,22,27", "outcome": "losses", "phase": 1}
MTDPHINT 0 0 81501 -5 8 0
ROOT 0 {"id": 105, "white": true, "ply": 74, "fen": "W:W33,36,38,42,43,48:B11,13,14,18,25,27", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 36388 -1 8 0
ROOT 6 {"id": 105, "white": true, "ply": 74, "fen": "W:W33,36,38,42,43,48:B11,13,14,18,25,27", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 67845 -1 8 0
ROOT 20 {"id": 105, "white": true, "ply": 74, "fen": "W:W33,36,38,42,43,48:B11,13,14,18,25,27", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 36388 -1 8 0
ROOT 20 {"id": 116, "white": false, "ply": 21, "fen": "B:W27,30,34,36,39,40,41,42,43,44,45,47,48,49:B1,2,3,4,5,7,8,10,11,12,14,15,16,18", "outcome": "losses", "phase": 2}
MTDPHINT 0 0 229397 18 8 0
ROOT 6 {"id": 116, "white": false, "ply": 21, "fen": "B:W27,30,34,36,39,40,41,42,43,44,45,47,48,49:B1,2,3,4,5,7,8,10,11,12,14,15,16,18", "outcome": "losses", "phase": 2}
MTDPHINT 0 0 367554 18 8 0
ROOT 0 {"id": 116, "white": false, "ply": 21, "fen": "B:W27,30,34,36,39,40,41,42,43,44,45,47,48,49:B1,2,3,4,5,7,8,10,11,12,14,15,16,18", "outcome": "losses", "phase": 2}
MTDPHINT 0 0 229397 18 8 0
ROOT 0 {"id": 45, "white": true, "ply": 128, "fen": "W:W14:B27,32,K35", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 14583 -24 8 0
ROOT 6 {"id": 45, "white": true, "ply": 128, "fen": "W:W14:B27,32,K35", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 56812 -24 8 0
ROOT 20 {"id": 45, "white": true, "ply": 128, "fen": "W:W14:B27,32,K35", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 15257 -24 8 0
ROOT 20 {"id": 30, "white": false, "ply": 15, "fen": "B:W25,28,31,32,33,34,35,38,39,42,43,44,45,46,47,48,49,50:B1,2,3,4,5,6,7,8,9,10,13,14,15,16,17,18,19,24", "outcome": "losses", "phase": 2}
MTDPHINT 0 0 427416 -9 8 0
ROOT 6 {"id": 30, "white": false, "ply": 15, "fen": "B:W25,28,31,32,33,34,35,38,39,42,43,44,45,46,47,48,49,50:B1,2,3,4,5,6,7,8,9,10,13,14,15,16,17,18,19,24", "outcome": "losses", "phase": 2}
MTDPHINT 0 0 714829 -9 8 0
ROOT 0 {"id": 30, "white": false, "ply": 15, "fen": "B:W25,28,31,32,33,34,35,38,39,42,43,44,45,46,47,48,49,50:B1,2,3,4,5,6,7,8,9,10,13,14,15,16,17,18,19,24", "outcome": "losses", "phase": 2}
MTDPHINT 0 0 427416 -9 8 0
ROOT 0 {"id": 10, "white": false, "ply": 119, "fen": "B:W47,48,K2,K35,K45:B15,25,36,K5", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 229360 -350 8 0
ROOT 6 {"id": 10, "white": false, "ply": 119, "fen": "B:W47,48,K2,K35,K45:B15,25,36,K5", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 470868 -349 8 0
ROOT 20 {"id": 10, "white": false, "ply": 119, "fen": "B:W47,48,K2,K35,K45:B15,25,36,K5", "outcome": "losses", "phase": 0}
MTDPHINT 0 0 211506 -349 8 0
ROOT 20 {"id": 1, "white": true, "ply": 46, "fen": "W:W29,33,36,37,39,41,45,47,48,49:B2,3,7,8,11,15,16,17,18,19,20,21", "outcome": "losses", "phase": 1}
MTDPHINT 0 0 369533 -210 8 0
ROOT 6 {"id": 1, "white": true, "ply": 46, "fen": "W:W29,33,36,37,39,41,45,47,48,49:B2,3,7,8,11,15,16,17,18,19,20,21", "outcome": "losses", "phase": 1}
MTDPHINT 0 0 575525 -210 8 0
ROOT 0 {"id": 1, "white": true, "ply": 46, "fen": "W:W29,33,36,37,39,41,45,47,48,49:B2,3,7,8,11,15,16,17,18,19,20,21", "outcome": "losses", "phase": 1}
MTDPHINT 0 0 369529 -210 8 0
ROOT 0 {"id": 140, "white": true, "ply": 10, "fen": "W:W29,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,48,49:B3,4,5,6,7,8,9,10,11,12,13,14,15,17,18,19,20,21", "outcome": "losses", "phase": 2}
MTDPHINT 0 0 45141 -4 8 0
ROOT 6 {"id": 140, "white": true, "ply": 10, "fen": "W:W29,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,48,49:B3,4,5,6,7,8,9,10,11,12,13,14,15,17,18,19,20,21", "outcome": "losses", "phase": 2}
MTDPHINT 0 0 58946 -4 8 0
ROOT 20 {"id": 140, "white": true, "ply": 10, "fen": "W:W29,32,33,34,35,36,37,38,39,40,41,42,43,44,45,46,48,49:B3,4,5,6,7,8,9,10,11,12,13,14,15,17,18,19,20,21", "outcome": "losses", "phase": 2}
MTDPHINT 0 0 45141 -4 8 0
ROOT 20 {"id": 181, "white": true, "ply": 24, "fen": "W:W28,32,33,34,36,37,38,39,40,41,42,43,44,48:B1,2,3,6,8,9,10,11,12,13,14,15,17,18,25,30", "outcome": "losses", "phase": 2}
MTDPHINT 0 0 27335 -101 8 0
ROOT 6 {"id": 181, "white": true, "ply": 24, "fen": "W:W28,32,33,34,36,37,38,39,40,41,42,43,44,48:B1,2,3,6,8,9,10,11,12,13,14,15,17,18,25,30", "outcome": "losses", "phase": 2}
MTDPHINT 0 0 41951 -101 8 0
ROOT 0 {"id": 181, "white": true, "ply": 24, "fen": "W:W28,32,33,34,36,37,38,39,40,41,42,43,44,48:B1,2,3,6,8,9,10,11,12,13,14,15,17,18,25,30", "outcome": "losses", "phase": 2}
MTDPHINT 0 0 27335 -101 8 0
ROOT 0 {"id": 43, "white": true, "ply": 94, "fen": "W:W15,26,30,34,35,36,42:B4,9,11,12,17,21,28,33", "outcome": "losses", "phase": 1}
MTDPHINT 0 0 26954 -116 8 0
ROOT 6 {"id": 43, "white": true, "ply": 94, "fen": "W:W15,26,30,34,35,36,42:B4,9,11,12,17,21,28,33", "outcome": "losses", "phase": 1}
MTDPHINT 0 0 37168 -116 8 0
ROOT 20 {"id": 43, "white": true, "ply": 94, "fen": "W:W15,26,30,34,35,36,42:B4,9,11,12,17,21,28,33", "outcome": "losses", "phase": 1}
MTDPHINT 0 0 26954 -116 8 0
ROOT 20 {"id": 64, "white": true, "ply": 76, "fen": "W:W24,26,32,37,38,39,47,49:B6,9,13,15,16,23,45", "outcome": "losses", "phase": 1}
MTDPHINT 0 0 78318 -92 8 0
ROOT 6 {"id": 64, "white": true, "ply": 76, "fen": "W:W24,26,32,37,38,39,47,49:B6,9,13,15,16,23,45", "outcome": "losses", "phase": 1}
MTDPHINT 0 0 162726 -92 8 0
ROOT 0 {"id": 64, "white": true, "ply": 76, "fen": "W:W24,26,32,37,38,39,47,49:B6,9,13,15,16,23,45", "outcome": "losses", "phase": 1}
MTDPHINT 0 0 77954 -92 8 0

```
