# MTDP — premier prototype de vérification légale dans le moteur (rejet)
25 décembre 2026. Suite [mtdp-legal-move-certification.md](mtdp-legal-move-certification.md).
Hypothèse : la recherche réduite peut proposer un vrai coup mais ne jamais couper directement. Prototype séparé : conserver probe Scan 40% et marge fixe ; si fail-high, récupérer seulement un coup légal depuis TT, le passer premier au tri, revenir au parcours normal à pleine profondeur. Aucune coupure directe basée sur le score réduit, aucun changement de poids, pas de production. Les caches TT et historique sont encore partagés avec le probe ; ils peuvent influer sur le parcours (hypothèse, pas attribution causale démontrée).
Référence prudente NMP/RFP/razoring/ProbCut/multicut/singular/LMR/LMP/improving off, quiescence originale. Binaire unique mode0 sans probe, mode1 avec hint ; 36 racines nouvelles par rapport aux 120 du pilot (12 par phase, ouvertures distinctes seed20270105), même profondeur 8 et plafond 1,6M nœuds, mêmes poids CURRICULUM, historiques exacts. Deux cœurs 4/5, AMD EPYC7763. Tous les cas achevés à profondeur 8.

| Phase | Nœuds base | Nœuds hint |
|---|---:|---:|
| <=12 | 2 173 563 | 2 740 777 |
| 13–24 | 706 432 | 793 262 |
| >=25 | 1 631 662 | 1 948 175 |
| Total | 4 511 657 | 5 482 214 |

+21,51% nœuds, CPU total 1302,015→1545,356ms (+18,69%). Scores identiques 33/36, choix identiques 34/36. Différences 3 (toutes positions avec dames, phase finale) :
- id164, W:W42,48,K7:B3,14,16,35,K28 : -209→-208, 7–45→7–18.
- id50, B:W13,K4,K19,K22:B6,K29 : -330→-361, même 29–12.
- id89, B:W11,36,K2,K50:B8,13,30,K1 : -204→-206, 1–7→30–35.
Le formalisme reste valide pour un vrai modèle minimax et des bornes certifiées ; le prototype ne respecte pas un contrôle d'équivalence du moteur. Rejet. Examiner effet de TT et historique (spécialement en finales avec cycles), absence de coupure spéculative directe ne garantit pas invariance de l'implémentation. Une intégration candidate minimale consiste à déclencher uniquement si aucune suggestion TT utilisable et à profondeur suffisante (IID), isoler les bornes du probe et éviter de modifier historique ou TT de référence. Une vérification explicitement narrow-window d-1 d'un vrai coup, avec mêmes règles/historique, peut alors servir de certificat dans un modèle exact; ne pas prétendre qu'un score sélectif est une preuve. Mesurer contre l'alpha-beta existant, non contre full-window de référence. 

## Diff prototype

```diff
--- ../../mtdp_rc2_source/src/search.cpp	2026-12-24 23:02:16.791425604 +0100
+++ ../../mtdp_rc2_source/search_legal_hint.cpp	2026-12-25 10:58:19.522099893 +0100
@@ -37,6 +37,8 @@
 #include <memory>
 #include <cassert>
 namespace jass {
+thread_local uint64_t mt_verify_hints=0;
+
 #ifdef L_PROFILE
 thread_local uint64_t l_eligible=0,l_cmp_full=0,l_cmp_done=0,l_order_calls=0;
 #endif
@@ -1014,6 +1016,8 @@
     // the same board/side with a narrow raised-beta window at 40% depth and
     // a phantom ply+1. The probe is allowed only at non-PV eval nodes and
     // cannot recurse into another verification probe (`prune=false` in Scan).
+    Move verify_hint{};
+    bool verify_hint_valid=false;
     if (params.scan_verify_pruning
         && !suppress_scan_verify
         && (beta - alpha) == 1
@@ -1032,8 +1036,15 @@
             suppress_scan_verify = false;
             if (stopped) return 0;
             if (score >= new_beta) {
-                ++scan_verify_cutoffs;
-                return score - margin;
+                // A shallow score alone is not a cutoff certificate. Retrieve
+                // only the legal action hint; the ordinary full-depth loop
+                // must still verify the real move.
+                TTEntry candidate;
+                if(tt->probe(hash,candidate)) {
+                    for(const auto&m:moves) if(same_packed_move(m,candidate.best_move)){
+                        verify_hint=m;verify_hint_valid=true;++mt_verify_hints;break;
+                    }
+                }
             }
         }
     }
@@ -1195,13 +1206,15 @@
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
@@ -1682,6 +1695,7 @@
                     TranspositionTable& tt,
                     const std::vector<ZobristHash>& game_history) {
     SearchResult res;
+    mt_verify_hints=0;
     breakdown_reset();
     if (limits.search_decision_trace) {
         *limits.search_decision_trace = SearchDecisionTrace{};
@@ -2165,7 +2179,8 @@
         trace.pv_hash = search_decision_pv_hash_v1(res.pv);
         trace.pv_length = res.pv.size();
     }
+    std::cerr<<"MTDPHINT "<<mt_verify_hints<<" "<<res.scan_verify_probes<<" "<<res.nodes<<" "<<res.score<<" "<<res.completed_depth<<"\n";
     return res;
 }
 
-}  // namespace jass
+} // namespace jass
```

```python
"""Diagnostic-only NMP probe/cutoff sampling. 48 root positions, 8 per phase/outcome.
Exact 800k baseline and instrumented, no effect on tournament cores."""
import sys,json,random,subprocess,os,fcntl
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent.parent/'loss300'/'ablation'))
import run as ab
import match as m
BASE=P.parent.parent
SRC=BASE.parent.parent/'mtdp_rc2_source'
WEIGHT=BASE.parent/'curriculum.pjtw.raw'
def pieces(fen):return sum(len([x for x in t[1:].split(',') if x]) for t in fen.split(':')[1:])
def phase(fen):n=pieces(fen);return 0 if n<=12 else 1 if n<=24 else 2
def load():
    gs={(g['id'],g['opt_white']):g for f in ('games_2.jsonl','games_3.jsonl') for l in open(f) for g in [json.loads(l)]}
    oo={o['id']:o for o in json.load(open('openings.json'))}
    idx=[]
    for tag in ('losses','controls'):
        for f in sorted((BASE/'loss300').glob(tag+'_*.jsonl')):
            for l in f.open():
                g=json.loads(l)
                for r in g['rows']:
                    if r['status'] in ('agree','compared') and r['played'].split()[2]=='0' and abs(r['root']['score'])<90:
                        idx.append(dict(id=g['id'],white=g['white'],ply=r['ply'],fen=r['fen'],outcome=tag,phase=phase(r['fen'])))
    rng=random.Random(20270105);rng.shuffle(idx);used={r["id"] for r in json.loads((P.parent/"selection.json").read_text())};cs=[]
    for ph in (0,1,2):
        here=[r for r in idx if r['phase']==ph]
        count=0
        for r in here:
            if r['id'] in used:continue
            cs.append(r);used.add(r['id']);count+=1
            if count==12:break
        assert count==12
    rng.shuffle(cs);assert len(cs)==36==len(used)-120
    return cs,gs,oo
class Driver(m.Jass):
 def __init__(self,core,kind,tag):
    self.log=open(P/f'{kind}-{core}-{tag}.stderr','a')
    self.p=subprocess.Popen(['taskset','-c',str(core),str(SRC/kind),str(WEIGHT)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,text=True,bufsize=1);assert self.read()=='READY'
def prepare(j,r,g,o):
 s=j.send(f"OPEN {o['seed']} {o['plies']}");assert s==o['state']
 for mm in g['moves'][:r['ply']]:s=ab.move(j,mm[1])
 assert s.split()[6]==r['fen']
def worker(core,cs,gs,oo):
 base=Driver(core,'driver_legal_hint','base');diag=Driver(core,'driver_legal_hint','hint')
 try:
    f=P/f'probe_{core}.jsonl';done=set()
    if f.exists():done={json.loads(l)['id'] for l in f.open()}
    with f.open('a',buffering=1) as fh:
      for r in cs:
        if r['id'] in done:continue
        g=gs[r['id'],r['white']];o=oo[r['id']]
        a={}
        for name,j in [('base',base),('diag',diag)]:
            prepare(j,r,g,o)
            j.log.write('ROOT '+json.dumps(r)+'\n');j.log.flush()
            v=j.send(f'HINT 8 {int(name=="diag")}').split()
            a[name]=v
        # Ignore only wall/CPU, compare move, nodes, complete depth, score, stop reason.
        if int(a['base'][7])==8 and int(a['diag'][7])==8 and a['base'][8]!=a['diag'][8]:print('SCORE MISMATCH',r['id'],a['base'][8],a['diag'][8],flush=True)
        fh.write(json.dumps(dict(r,base=a['base'],diag=a['diag']),separators=(',',':'))+'\n');fh.flush();os.fsync(fh.fileno());done.add(r['id'])
        print('PROBE',core,len(done),len(cs),r['id'],flush=True)
 finally:base.close();diag.close()
if __name__=='__main__':
 cs,gs,oo=load();print('roots',len(cs),flush=True)
 p=P/'selection.json';txt=json.dumps(cs,sort_keys=True)
 if p.exists():assert p.read_text()==txt
 else:p.write_text(txt)
 lock=open(P/'probe.lock','w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 with ThreadPoolExecutor(2) as ex:
    fs=[ex.submit(worker,c,cs[i::2],gs,oo) for i,c in enumerate([4,5])]
    for f in fs:f.result()
 print('PROBE COMPLETE',flush=True)
```

```cpp
#include "src/scan_eval.hpp"
#include "src/engine.hpp"
#include "src/movegen.hpp"
#include "src/bitbase.hpp"
#include <iostream>
#include <random>
#include <chrono>
#include <algorithm>
#include <cstdlib>
using namespace jass;using namespace std;
void printmove(Move m){cout<<int(m.from)<<' '<<int(m.to)<<' '<<int(m.num_captures)<<' '<<m.promotes<<' '<<m.captured;}
string terminal(const Engine&e, const MoveList& ml){
 const auto& p=e.position();
 if(ml.empty()) return p.side_to_move()==Color::White?"B":"W";
 if(p.halfmove_clock()>=FIFTY_MOVE_PLIES)return "D25";
 if(count(e.hash_history().begin(),e.hash_history().end(),p.hash())>=2)return "D3";
 return "-";
}
void state(const Engine&e){const auto& p=e.position();MoveList ml;generate_legal_moves(p,ml);cout<<"STATE "<<p.hash()<<' '<<(p.side_to_move()==Color::White?"W":"B")<<' '<<terminal(e,ml)<<' '<<ml.size()<<' '<<p.halfmove_clock()<<' '<<p.to_fen()<<endl;}
int main(int argc,char**argv){
 unsetenv("MTDP_PACK16");unsetenv("JASS_DENSE_REMAP");string err;
 auto rw=scan_eval::load_scan_weights(argv[1],&err);
#ifdef PACKED_ARM
 if(!rw||rw->pat.size()!=0||rw->mtdp_pat16.size()!=4251528){cerr<<err;return 2;}
#else
 if(!rw||rw->pat.size()!=4251528){cerr<<err;return 2;}
#endif
 auto net=make_unique<scan_eval::ScanEvalNetwork>(move(*rw));
 Engine e(16);e.use_book(false);e.set_nnue(net.get());
 SearchLimits l;l.max_depth=64;l.threads=1;l.tt_mb=16;l.nnue=net.get();
 warm_kings_endgame_bitbases();
 cout<<"READY"<<endl;
 for(string cmd;cin>>cmd;){
  if(cmd=="QUIT")return 0;
  if(cmd=="OPEN"){
   unsigned seed;int n;cin>>seed>>n;mt19937 rng(seed);e.new_game();
   for(int i=0;i<n;i++){MoveList ml;generate_legal_moves(e.position(),ml);if(!ml.size()||!e.apply_move(ml[rng()%ml.size()])){cout<<"FAIL OPEN"<<endl;return 3;}}
   state(e);
  }else if(cmd=="FEN"){
   string fen;cin>>fen;e.new_game();if(!e.set_position_fen(fen)){cout<<"FAIL FEN"<<endl;return 7;}state(e);
  }else if(cmd=="MOVE"){
   int f,t,n,p;uint64_t cap;cin>>f>>t>>n>>p>>cap;Move m; m.from=Square(f);m.to=Square(t);m.num_captures=n;m.promotes=p;m.captured=cap;
   if(!e.apply_move(m)){cout<<"FAIL MOVE"<<endl;return 4;}
   state(e);
  }else if(cmd=="LEGAL"){
   MoveList ml;generate_legal_moves(e.position(),ml);cout<<"LEGAL";for(const auto&m:ml){cout<<" ; ";printmove(m);}cout<<endl;
  }else if(cmd=="HINT"){
   int depth,mode;cin>>depth>>mode;
   SearchLimits v;v.max_depth=depth;v.max_nodes=1600000;v.node_limit_mode=NodeLimitMode::Exact;v.threads=1;v.tt_mb=16;v.nnue=net.get();
   v.params.nmp_min_depth=99;v.params.rfp_max_depth=0;v.params.razor_max_depth=0;v.params.probcut_min_depth=0;v.params.multicut_min_depth=0;v.params.singular_min_depth=99;v.params.lmr_min_depth=99;v.params.lmp_max_depth=0;v.params.use_improving=false;
   v.params.scan_verify_pruning=(mode==1);
   auto st=chrono::steady_clock::now();auto cl=clock();auto r=e.search(v);
   MoveList ml;generate_legal_moves(e.position(),ml);if(find(ml.begin(),ml.end(),r.best_move)==ml.end()){cout<<"FAIL HINT MOVE"<<endl;return 9;}
   auto wall=chrono::duration<double,milli>(chrono::steady_clock::now()-st).count();
   double cpu=1000.0*(clock()-cl)/CLOCKS_PER_SEC;
   cout<<"BEST ";printmove(r.best_move);cout<<' '<<r.nodes<<' '<<r.completed_depth<<' '<<r.score<<' '<<wall<<' '<<cpu<<' '<<int(r.stop_reason)<<endl;
  }else if(cmd=="VERIFY"){
   string fen;int clock,depth;cin>>fen>>clock>>depth;auto p=Position::from_fen(fen);if(!p){cout<<"FAIL VERIFY FEN"<<endl;return 8;}
   p->set_halfmove_clock(clock);
   SearchLimits v;v.max_depth=depth;v.max_nodes=1600000;v.node_limit_mode=NodeLimitMode::Exact;v.threads=1;v.tt_mb=16;v.nnue=net.get();
   v.params.nmp_min_depth=99;v.params.rfp_max_depth=0;v.params.razor_max_depth=0;v.params.probcut_min_depth=0;v.params.multicut_min_depth=0;v.params.singular_min_depth=99;v.params.lmr_min_depth=99;v.params.lmp_max_depth=0;v.params.use_improving=false;
   auto r=jass::search(*p,v);
   cout<<"VERIFY "<<r.score<<' '<<r.completed_depth<<' '<<r.nodes<<' '<<int(r.stop_reason)<<endl;
  }else if(cmd=="SEARCH"||cmd=="DEPTH"||cmd=="NODES"){
   if(cmd=="NODES"){int arm;cin>>l.max_nodes>>arm;l.movetime_ms=0;l.max_depth=64;l.node_limit_mode=NodeLimitMode::Exact;l.params=SearchParams{};
   if(arm==1)l.params.nmp_min_depth=99;
   if(arm==2)l.params.no_reduce_forcing=1;
   if(arm==3)l.params.qs_forcing_depth=1;
   }else if(cmd=="DEPTH"){int promo;cin>>l.max_depth>>promo;l.movetime_ms=0;l.max_nodes=200000;l.params.ext_promotion=promo;}else{cin>>l.movetime_ms;l.max_depth=64;l.max_nodes=0;l.params.ext_promotion=false;} auto st=chrono::steady_clock::now();auto cl=clock();auto r=e.search(l);
   MoveList ml;generate_legal_moves(e.position(),ml);
   if(find(ml.begin(),ml.end(),r.best_move)==ml.end()){cout<<"FAIL SEARCH"<<endl;return 5;}
   auto wall=chrono::duration<double,milli>(chrono::steady_clock::now()-st).count();
   double cpu=1000.0*(clock()-cl)/CLOCKS_PER_SEC;
   cout<<"BEST ";printmove(r.best_move);cout<<' '<<r.nodes<<' '<<r.completed_depth<<' '<<r.score<<' '<<wall<<' '<<cpu<<' '<<int(r.stop_reason)<<endl;
  }else {cout<<"FAIL CMD"<<endl;return 6;}
 }
}

```
