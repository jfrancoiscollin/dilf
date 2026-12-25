# Alternatives au NMP global : garde de phase et vérification Scan
25 décembre 2026. Même corpus diagnostic 189, préfixé et entièrement rejoué à 1,6M nœuds par enfant pour trois bras supplémentaires, même binaire sauf paramètres, même poids. Comparateurs base et NMP off gelés du test initial. Aucune valeur manquante/mate et 378/378 caps exacts par bras. Le test ne constitue pas un holdout, seule la comparaison en jeu peut établir la force. 

| Configuration | Préférences 189 | Prioritaires 119 | Témoins 70 | Fortement opposées 119 | CPU médian apparié prioritaire |
|---|---:|---:|---:|---:|---:|
| Base | 123 | 59 | 64 | 12 | 1 |
| Off global | 159 | 93 | 66 | 11 | 1,001 |
| Off <=12 | 137 | 71 | 66 | 13 | 0,982 |
| Off <=24 | 153 | 88 | 65 | 11 | 0,980 |
| Off + Scan verify pruning | 140 | 76 | 64 | 6 | 0,888 |

Garde24 reproduit presque le signal global (88 vs 93/119) ; amélioration +24,37 pp IC95 descriptif [+13,04 ; +35,54]. Elle maintient le NMP en début de partie. La vérification inspirée de Scan (scan_verify_pruning=true, NMP off) remplace le null par une recherche sur **même position/trait** à fenêtre relevée et 40% profondeur (non-PV et d>=3); ce n'est pas un certificat minimax exact. Sur le corpus prioritaire, +14,29 points, IC95 [+4,31 ; +24,60], profondeur moyenne 20,75 vs 20,01 et CPU -11,2% médian apparié. Oppositions fortes 12→6. Comparaison de CPU de deux campagnes (même CPU, cœurs différents) à confirmer en temps réel. 
Deux candidats pour tournois : garde24 (NMP maintenu seulement au-dessus de 24 pièces) et vérification Scan (NMP global off). Ne pas présumer du gain Elo après le pilote global off +8,7 non significatif. En jeu, même poids, même architecture et ouvertures inédites, paires couleurs, temps égal ; ne pas promouvoir sur ces diagnostics. 

```text
cases 189
base1600k excluded 0 full cap 378 / 378
no_nmp excluded 0 full cap 378 / 378
gate12 excluded 0 full cap 378 / 378
gate24 excluded 0 full cap 378 / 378
verify_pruning excluded 0 full cap 378 / 378

STRATUM all 189
base1600k positive 123 strong 64 opposed 14 median 0.19 avg_depth 19.93 median_cpu 953.7
no_nmp positive 159 strong 83 opposed 12 median 0.41 avg_depth 19.53 median_cpu 953.0
  vs base + / - 47 11 delta_pp 19.05 CI95 11.64 26.53 median CPU ratio 1.004
gate12 positive 137 strong 74 opposed 13 median 0.26 avg_depth 19.84 median_cpu 951.1
  vs base + / - 28 14 delta_pp 7.41 CI95 1.0 14.12 median CPU ratio 0.987
gate24 positive 153 strong 80 opposed 12 median 0.35 avg_depth 19.6 median_cpu 970.7
  vs base + / - 45 15 delta_pp 15.87 CI95 8.42 23.53 median CPU ratio 0.99
verify_pruning positive 140 strong 80 opposed 6 median 0.36 avg_depth 20.69 median_cpu 852.5
  vs base + / - 34 17 delta_pp 8.99 CI95 2.05 16.32 median CPU ratio 0.893

STRATUM priority 119
base1600k positive 59 strong 9 opposed 12 median 0.0 avg_depth 20.01 median_cpu 945.4
no_nmp positive 93 strong 31 opposed 11 median 0.25 avg_depth 19.5 median_cpu 944.5
  vs base + / - 44 10 delta_pp 28.57 CI95 17.46 39.47 median CPU ratio 1.001
gate12 positive 71 strong 20 opposed 13 median 0.07 avg_depth 19.85 median_cpu 951.1
  vs base + / - 24 12 delta_pp 10.08 CI95 0.81 19.83 median CPU ratio 0.982
gate24 positive 88 strong 30 opposed 11 median 0.23 avg_depth 19.58 median_cpu 971.8
  vs base + / - 41 12 delta_pp 24.37 CI95 13.04 35.54 median CPU ratio 0.98
verify_pruning positive 76 strong 28 opposed 6 median 0.15 avg_depth 20.75 median_cpu 849.0
  vs base + / - 30 13 delta_pp 14.29 CI95 4.31 24.6 median CPU ratio 0.888

STRATUM witness 70
base1600k positive 64 strong 55 opposed 2 median 0.81 avg_depth 19.79 median_cpu 965.5
no_nmp positive 66 strong 52 opposed 1 median 0.88 avg_depth 19.59 median_cpu 966.6
  vs base + / - 3 1 delta_pp 2.86 CI95 -2.74 8.7 median CPU ratio 1.011
gate12 positive 66 strong 54 opposed 0 median 0.895 avg_depth 19.84 median_cpu 928.3
  vs base + / - 4 2 delta_pp 2.86 CI95 -4.29 9.86 median CPU ratio 0.988
gate24 positive 65 strong 50 opposed 1 median 0.835 avg_depth 19.62 median_cpu 968.2
  vs base + / - 4 3 delta_pp 1.43 CI95 -5.8 8.57 median CPU ratio 0.999
verify_pruning positive 64 strong 52 opposed 0 median 0.83 avg_depth 20.6 median_cpu 863.9
  vs base + / - 4 4 delta_pp 0 CI95 -7.46 7.69 median CPU ratio 0.903
```

```python
"""Diagnostic-only three alternatives: gates 12/24 and Scan verification,
on original 189 cases. Baseline/global-off results are frozen."""
import sys,json,os,fcntl
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent.parent/'loss300'/'ablation'))
import run as ab
import match as m
BASE=P.parent.parent
SRC=BASE.parent.parent/'mtdp_rc2_source'
ab.DRIVER=SRC/'driver_nmp_alternatives'
ab.ARMS=[('gate12',1600000,4),('gate24',1600000,5),('verify_pruning',1600000,6)]
def worker(core,cs,gs,oo):
 j=ab.Corrected(core)
 try:
    f=P/f'alt_{core}.jsonl';done=set()
    if f.exists():
      for l in f.open():
        r=json.loads(l);done.add((r['id'],r['white'],r['ply']))
    with f.open('a',buffering=1) as fh:
      for r in cs:
        k=r['id'],r['white'],r['ply']
        if k in done:continue
        v=ab.evaluate(j,r,gs[r['id'],r['white']],oo[r['id']])
        fh.write(json.dumps(v,separators=(',',':'))+'\n');fh.flush();os.fsync(fh.fileno());done.add(k)
        print('ALTERNATIVE',core,len(done),len(cs),k,flush=True)
 finally:j.close()
if __name__=='__main__':
 cs,gs,oo=ab.load();print('cases',len(cs),flush=True)
 lock=open(P/'alt.lock','w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 with ThreadPoolExecutor(2) as ex:
    fs=[ex.submit(worker,c,cs[i::2],gs,oo) for i,c in enumerate([4,5])]
    for f in fs:f.result()
 print('ALT COMPLETE',flush=True)
```

```python
import json,statistics as S,random,collections as C
from pathlib import Path
P=Path(__file__).resolve().parent
Q=[json.loads(l) for f in (P.parent.parent/'loss300'/'ablation').glob('ablation_*.jsonl') for l in f.open()]
base={(r['id'],r['white'],r['ply']):r for r in Q}
A=['base1600k','no_nmp','gate12','gate24','verify_pruning']
R=[json.loads(l) for f in P.glob('alt_*.jsonl') for l in f.open()]
assert len(R)==len(set((r['id'],r['white'],r['ply']) for r in R))
for r in R:
 q=base[r['id'],r['white'],r['ply']]
 assert all(r[k]==q[k] for k in ('fen','played','best','category'))
 r['arms'].update({a:q['arms'][a] for a in ('base1600k','no_nmp')})
def valid(r,a):return all(v['q'] is not None and abs(v['q'])<90 for v in r['arms'][a].values())
def delta(r,a):return r['arms'][a]['best']['q']-r['arms'][a]['played']['q']
print('cases',len(R))
for a in A:
 print(a,'excluded',sum(not valid(r,a) for r in R),'full cap',sum(v['nodes']==1600000 for r in R for v in r['arms'][a].values()),'/',2*len(R))
Q=[r for r in R if all(valid(r,a) for a in A)]
def stat(rows,tag):
 print('\nSTRATUM',tag,len(rows))
 for a in A:
  D=[delta(r,a) for r in rows];cpu=[sum(v['cpu'] for v in r['arms'][a].values()) for r in rows]
  print(a,'positive',sum(d>0 for d in D),'strong',sum(d>=.5 for d in D),'opposed',sum(d<=-.5 for d in D),'median',round(S.median(D),3) if D else None,'avg_depth',round(S.mean(v['depth'] for r in rows for v in r['arms'][a].values()),2) if rows else None,'median_cpu',round(S.median(cpu),1) if cpu else None)
  if a=='base1600k' or not rows:continue
  v=[int(delta(r,a)>0)-int(delta(r,'base1600k')>0) for r in rows]
  group=C.defaultdict(list)
  for r,d in zip(rows,v):group[r['id']].append(d)
  groups=list(group.values());rng=random.Random(20261225);boot=[]
  for i in range(5000):
    x=rng.choices(groups,k=len(groups));boot.append(sum(sum(g) for g in x)/sum(map(len,x)))
  boot.sort()
  print('  vs base + / -',v.count(1),v.count(-1),'delta_pp',round(100*S.mean(v),2),'CI95',round(100*boot[125],2),round(100*boot[4874],2),'median CPU ratio',round(S.median(c/sum(x['cpu'] for x in r['arms']['base1600k'].values()) for r,c in zip(rows,cpu)),3))
stat(Q,'all')
stat([r for r in Q if r['category']!='same'],'priority')
stat([r for r in Q if r['category']=='same'],'witness')
```

```cpp
#include "src/scan_eval.hpp"
#include "src/engine.hpp"
#include "src/movegen.hpp"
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
  }else if(cmd=="SEARCH"||cmd=="DEPTH"||cmd=="NODES"){
   if(cmd=="NODES"){int arm;cin>>l.max_nodes>>arm;l.movetime_ms=0;l.max_depth=64;l.node_limit_mode=NodeLimitMode::Exact;l.params=SearchParams{};
   if(arm==1)l.params.nmp_min_depth=99;
   if(arm==2)l.params.no_reduce_forcing=1;
   if(arm==3)l.params.qs_forcing_depth=1;
   if(arm==4){l.params.eg_no_nmp=true;l.params.eg_pieces=12;}
   if(arm==5){l.params.eg_no_nmp=true;l.params.eg_pieces=24;}
   if(arm==6){l.params.nmp_min_depth=99;l.params.scan_verify_pruning=true;}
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
