# Où le NMP coupe-t-il, et peut-on lui faire confiance ?
25 décembre 2026. **Diagnostic, aucun changement de production.**

48 racines légales tirées du tournoi RC2–Scan, 8 par cellule phase × résultat (perte/non-perte), ouverture distincte pour chacune, plafond exact de 800k nœuds par moteur. Historique rejoué et métadonnées PR1098 corrigées. Le binaire de recherche instrumenté et la base ont conservé exactement coups, scores, profondeur complète, raison d'arrêt et 36 001 728 nœuds (trois recherches terminent avant plafonnement). Instrumentation séparée, sans modifier le tournoi en cours (autres cœurs 4/5). Les compteurs de probes ventilés par phase du **nœud** (pas de racine), présence d'une capture possible de l'adversaire, profondeur, mobilité et marge statique beta.

| Phase pièces | Menace adverse | Probes | Cutoffs | Taux | Nœuds consommés par probes |
|---|---|---:|---:|---:|---:|
| <=12 | Non | 125652 | 91676 | 72,96% | 2626896 |
| <=12 | Oui | 15976 | 4396 | 27,52% | 149491 |
| 13–24 | Non | 116316 | 90469 | 77,78% | 3836295 |
| 13–24 | Oui | 10241 | 4247 | 41,47% | 167219 |
| >=25 | Non | 83568 | 62265 | 74,51% | 3238689 |
| >=25 | Oui | 3675 | 1978 | 53,82% | 60632 |

355428 probes, 255031 cutoffs, 10079222 nœuds de probe (28,00% de la recherche). Un cutoff fréquent n'est pas nécessairement correct ; cette proportion est le **coût** des probes, pas le gain potentiel de leur suppression. À l'inverse, ne pas instrumenter en temps réel avant comparaison chronométrée. Sous menace adverse, taux de coupure et coût par probe plus bas ; menace seule ne suffit pas pour isoler les erreurs.

## Vérification empirique des cutoffs
1837 coupures échantillonnées de façon déterministe (ordinal modulo 128, profondeur <=8), dont 1617 sans horloge de répétition (clock=0, état après coup irréversible). 82 avec menace, 82 sans menace appariées phase/profondeur. Rejouer chaque FEN avec poids identiques, TT froide et budget 1,6M, à profondeur de la coupure, désactivant NMP/RFP/razoring/ProbCut/multicut/singular/LMR/LMP et improving. Quiescence de référence inchangée (donc ce n'est pas preuve minimax exacte universelle) ; la restriction clock=0 évite d'effacer une répétition réelle à la racine. Aucune recherche incomplète. Les scores de mat sont classés séparément plutôt que soustraits comme pions.

157 scores numériques : 6 contradictions de beta (4/79 sans menace, 2/78 avec menace), 4 avec écart >=25 cp. 7 scores terminaux/mat, deux pertes supplémentaires contredisent la coupure. Total 8/164, échantillon stratifié non représentatif du taux global; réestimation à profondeur +2 : **8/8 restent en dessous de beta**, tous depths complets ; deux autres basculent même en score de mat perdu. 6 contradictions en finale, 2 au milieu, aucune sur 30 échantillons de début. Pas de garantie pour les zones non couvertes, notamment horloge non nulle (risque répétitions/zugzwang). 
Exemples :
- B:W10,17,22,25,32,35,38:B16,20,23, depth8, beta=-610, null=-571, ref=-789 puis -29990 (depth10). Menace adverse.
- B:W16,20,49:B13,18,22, depth8, beta=-166, null=-141, ref=-279 puis -307 (depth10), sans menace.
- B:W7,29,32,49:B13,17,22,25, depth6, beta=-222, marge statique 205, null=-26, ref=-274 puis -296 (depth8), sans menace. Même marge statique élevée ne garantit pas la coupure.
- W:W25,33,35,36,37,38,39,40,42,43,48:B3,8,9,10,13,14,16,18,21,22,24,27,28, depth6 beta=-208, ref=-227 puis -211 (depth8).

## Candidat de recherche
Le NMP est une approximation : passer le trait ne fait pas partie des coups légaux aux dames ; obligation de capture, tempo et zugzwang invalident la prémisse, même sans menace adverse immédiate. Une coupure par beta n'est mathématiquement sûre que si **un vrai coup légal** est certifié à la profondeur visée avec valeur >= beta (et mêmes règles/historique). On peut utiliser le null pour suggérer une coupure, puis vérifier un vrai coup ou abandonner la coupure si le certificat manque. À tester :
1. garde de phase <=12 ou <=24, sans sélectionner la marge sur le petit échantillon ;
2. restreindre le NMP aux positions sans menace, à marge suffisante et mobilité réelle, en gardant un bras "global off" et une référence; ne pas prétendre que ces filtres prouvent la sûreté.
3. NMP comme guide de recherche, pas certificat ; utiliser une vérification par action légale, ou le bras existant scan_verify_pruning (distinct, vérification à profondeur réduite donc encore heuristique). Établir coût et Elo sur ouvertures inédites, pas promettre un gain par suppression globale. Tournoi 200 parties global off en cours séparément.

## Modifications de l’instrumentation (diff par rapport à src/search.cpp)

```diff
--- ../../mtdp_rc2_source/src/search.cpp	2026-12-24 23:02:16.791425604 +0100
+++ ../../mtdp_rc2_source/search_nmp_diag.cpp	2026-12-25 10:20:32.942975534 +0100
@@ -37,6 +37,11 @@
 #include <memory>
 #include <cassert>
 namespace jass {
+// Isolated NMP diagnostic; counters only, fixed-node comparisons.
+struct NmpDiagBucket { uint64_t probes=0, cuts=0, nodes=0; };
+thread_local NmpDiagBucket nmp_diag[3][2][3][2][3]{};
+thread_local uint64_t nmp_diag_ordinal=0;
+
 #ifdef L_PROFILE
 thread_local uint64_t l_eligible=0,l_cmp_full=0,l_cmp_done=0,l_order_calls=0;
 #endif
@@ -1115,13 +1120,31 @@
                     const int R          = params.nmp_r_base + depth / params.nmp_r_div;
                     const int reduced    = depth - 1 - R;
                     const int safe_depth = reduced < 1 ? 1 : reduced;
+                    const bool diag_threat=opponent_can_capture(pos);
+                    const int diag_pieces=popcount(all);
+                    const int diag_phase=diag_pieces<=12?0:diag_pieces<=24?1:2;
+                    const int diag_depth=depth<=5?0:depth<=8?1:2;
+                    const int diag_mob=moves.size()<=2?0:1;
+                    const int diag_margin=eval-beta<50?0:eval-beta<150?1:2;
+                    auto &db=nmp_diag[diag_phase][diag_threat][diag_depth][diag_mob][diag_margin];
+                    auto diag_n0=nodes;
+                    ++db.probes;
                     const Position null_pos = pos.after_null();
                     push_accumulator_null(ply);
                     was_null = true;
                     const int null_score = -negamax(null_pos, safe_depth, ply + 1,
                                                     -beta, -beta + 1);
                     was_null = false;
+                    db.nodes += nodes-diag_n0;
                     if (!stopped && null_score >= beta) {
+                        ++db.cuts;
+                        ++nmp_diag_ordinal;
+                        // Systematic deterministic sample of cutoffs <=8 for independent re-evaluation.
+                        if(depth<=8 && (nmp_diag_ordinal%128)==1) {
+                            std::cerr<<"NMPSAMPLE "<<pos.to_fen()<<" "<<pos.halfmove_clock()<<" "<<depth<<" "<<ply<<" "<<beta<<" "<<eval<<" "<<null_score<<" "<<diag_pieces<<" "<<diag_threat<<" "<<moves.size()<<" "<<(nodes-diag_n0)<<" "<<hash_path.size();
+                            for(auto h:hash_path)std::cerr<<" "<<h;
+                            std::cerr<<"\n";
+                        }
                         return beta;
                     }
                 }
@@ -1682,6 +1705,8 @@
                     TranspositionTable& tt,
                     const std::vector<ZobristHash>& game_history) {
     SearchResult res;
+    for(auto &a:nmp_diag)for(auto &b:a)for(auto &c:b)for(auto &d:c)for(auto &e:d)e={};
+    nmp_diag_ordinal=0;
     breakdown_reset();
     if (limits.search_decision_trace) {
         *limits.search_decision_trace = SearchDecisionTrace{};
@@ -2165,6 +2190,10 @@
         trace.pv_hash = search_decision_pv_hash_v1(res.pv);
         trace.pv_length = res.pv.size();
     }
+    for(int phase=0;phase<3;++phase)for(int threat=0;threat<2;++threat)for(int depth=0;depth<3;++depth)for(int mob=0;mob<2;++mob)for(int margin=0;margin<3;++margin){
+        auto &b=nmp_diag[phase][threat][depth][mob][margin]; if(b.probes)std::cerr<<"NMPBUCKET "<<phase<<" "<<threat<<" "<<depth<<" "<<mob<<" "<<margin<<" "<<b.probes<<" "<<b.cuts<<" "<<b.nodes<<"\n";
+    }
+    std::cerr<<"NMPEND "<<res.nodes<<" "<<res.score<<" "<<res.completed_depth<<"\n";
     return res;
 }
 
```

## run.py

```python
"""Diagnostic-only NMP probe/cutoff sampling. 48 root positions, 8 per phase/outcome.
Exact 800k baseline and instrumented, no effect on tournament cores."""
import sys,json,random,subprocess,os,fcntl
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'loss300'/'ablation'))
import run as ab
import match as m
BASE=P.parent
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
    rng=random.Random(20261231);rng.shuffle(idx);used=set();cs=[]
    for tag in ('losses','controls'):
        for ph in (0,1,2):
            here=[r for r in idx if r['outcome']==tag and r['phase']==ph]
            count=0
            for r in here:
                if r['id'] in used:continue
                cs.append(r);used.add(r['id']);count+=1
                if count==8:break
            assert count==8
    rng.shuffle(cs);assert len(cs)==48==len(used)
    return cs,gs,oo
class Driver(m.Jass):
 def __init__(self,core,kind):
    self.log=open(P/f'{kind}-{core}.stderr','a')
    self.p=subprocess.Popen(['taskset','-c',str(core),str(SRC/kind),str(WEIGHT)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,text=True,bufsize=1);assert self.read()=='READY'
def prepare(j,r,g,o):
 s=j.send(f"OPEN {o['seed']} {o['plies']}");assert s==o['state']
 for mm in g['moves'][:r['ply']]:s=ab.move(j,mm[1])
 assert s.split()[6]==r['fen']
def worker(core,cs,gs,oo):
 base=Driver(core,'driver_loss_diag');diag=Driver(core,'driver_nmp_diag')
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
            v=j.send('NODES 800000 0').split()
            a[name]=v
        # Ignore only wall/CPU, compare move, nodes, complete depth, score, stop reason.
        assert a['base'][:9]==a['diag'][:9] and a['base'][11]==a['diag'][11],(a,r)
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

## verify.py

```python
"""Conservative fresh-search reference for sampled real NMP fail-highs.
Only irreversible clock=0; matched phase/depth no-threat samples."""
import sys,json,random,subprocess,os,fcntl,collections as C
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent));import match as m
BASE=P.parent;SRC=BASE.parent.parent/'mtdp_rc2_source';WEIGHT=BASE.parent/'curriculum.pjtw.raw'
def load():
    rr=[]
    for f in sorted(P.glob('driver_nmp_diag-*.stderr')):
        root=None
        for line in f.open():
            if line.startswith('ROOT '):root=json.loads(line[5:])
            if not line.startswith('NMPSAMPLE '):continue
            t=line.split();fen=t[1];clock,depth,ply,beta,ev,ns,pcs,thr,mob,n,nh=map(int,t[2:13])
            assert len(t[13:])==nh
            if clock or abs(beta)>=9000:continue
            ph=0 if pcs<=12 else 1 if pcs<=24 else 2
            rr.append(dict(fen=fen,depth=depth,ply=ply,beta=beta,static=ev,null=ns,pcs=pcs,phase=ph,threat=thr,mobility=mob,probe_nodes=n,root=root['id']))
    # deterministic one-to-one matching of sampled threat/no-threat cutoffs by phase/depth.
    rng=random.Random(20270102);rng.shuffle(rr)
    groups=C.defaultdict(lambda:[[],[]])
    for r in rr:groups[r['phase'],r['depth']][r['threat']].append(r)
    cases=[]
    for k,(a,b) in sorted(groups.items()):
        n=min(len(a),len(b))
        cases.extend(a[:n]+b[:n])
    rng.shuffle(cases)
    return [dict(r,id=i) for i,r in enumerate(cases)]
class Driver(m.Jass):
 def __init__(self,core):
    self.log=open(P/f'verify-{core}.stderr','a')
    self.p=subprocess.Popen(['taskset','-c',str(core),str(SRC/'driver_nmp_verify'),str(WEIGHT)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,text=True,bufsize=1);assert self.read()=='READY'
def worker(core,cs):
 j=Driver(core)
 try:
    f=P/f'verify_{core}.jsonl';done=set()
    if f.exists():done={json.loads(l)['id'] for l in f.open()}
    with f.open('a',buffering=1) as fh:
      for r in cs:
        if r['id'] in done:continue
        v=j.send(f"VERIFY {r['fen']} 0 {r['depth']}").split();assert v[0]=='VERIFY' and len(v)==5
        sc,dep,n,stop=map(int,v[1:]);assert n<=1600000
        out=dict(r,reference=sc,completed_depth=dep,nodes=n,stop=stop)
        fh.write(json.dumps(out,separators=(',',':'))+'\n');fh.flush();os.fsync(fh.fileno());done.add(r['id'])
        print('VERIFY',core,len(done),len(cs),flush=True)
 finally:j.close()
if __name__=='__main__':
 cs=load();print('samples',len(cs),'threat',sum(r['threat'] for r in cs),flush=True)
 p=P/'verify-selection.json';txt=json.dumps(cs,sort_keys=True)
 if p.exists():assert p.read_text()==txt
 else:p.write_text(txt)
 lock=open(P/'verify.lock','w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 with ThreadPoolExecutor(2) as ex:
    fs=[ex.submit(worker,c,cs[i::2]) for i,c in enumerate([4,5])]
    for f in fs:f.result()
 print('VERIFY COMPLETE',flush=True)
```

## recheck.py

```python
import sys,json,collections as C,random
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'nmp_probe'));import verify as v
from concurrent.futures import ThreadPoolExecutor
R=[json.loads(l) for f in sorted(P.glob('verify_*.jsonl')) for l in f.open()]
bad=[r for r in R if r['reference']<r['beta']]
print('disagreements including terminal bands',len(bad))
assert len(bad)==8
# Only recheck the empirical contradictions at depth + 2, same reference settings.
def work(core,rs):
 j=v.Driver(core)
 try:
  with (P/f'recheck_{core}.jsonl').open('w',buffering=1) as f:
   for r in rs:
    target=r['depth']+2
    t=j.send(f"VERIFY {r['fen']} 0 {target}").split()
    sc,dep,n,stop=map(int,t[1:]);f.write(json.dumps(dict(r,recheck=sc,recheck_depth=dep,recheck_nodes=n,recheck_stop=stop,target_depth=target))+'\n')
    print(r['id'],r['beta'],r['reference'],sc,dep,target,flush=True)
 finally:j.close()
with ThreadPoolExecutor(2) as ex:
 fs=[ex.submit(work,c,bad[i::2]) for i,c in enumerate([4,5])]
 for f in fs:f.result()
```

## Driver de vérification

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
