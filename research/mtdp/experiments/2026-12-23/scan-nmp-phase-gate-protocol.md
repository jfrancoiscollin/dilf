# Confirmation des gardes NMP sur ouvertures disjointes
25 décembre 2026. Pilot 189 cas issu de 142 ouvertures, conservé sans réanalyse. Sélection sur les 58 ouvertures restantes du tournoi : 49 offrent au moins un contraste 100ms >=0,50 non-mate. Une seule position par ouverture (24 défaites, 11 nulles, 14 victoires); priorité racine Scan >=-1,50, puis plus grand écart, plus tôt, départage déterministe. Aucun usage des résultats du nouveau test pour déterminer les seuils. Corpus entièrement disjoint par ouverture du pilot NMP, mais provient toujours du même tournoi : confirmation diagnostique, pas Elo, pas preuve causale. 

Scan 400 et 1200 ms sur les deux enfants avec historique exact, même procédure que diagnostic. Éligible si scores non-mate et delta >=0,50 aux deux budgets. Sur cet ensemble, comparer Jass corrigé PR1098 à node limit exact 1,6M par enfant, mêmes poids CURRICULUM, TT16MiB, une thread, 4 bras : base, NMP totalement off, NMP off uniquement si <=12 pièces (phase finale), NMP off <=24 pièces (milieu/finale). Les deux gates sont les seuils de phase déjà utilisés dans le diagnostic. L'ordre des requêtes est randomisé comme pilot, état exact et replay vérifié. Rapport sur toutes les positions éligibles, exclusion du mat/missing dans les contrastes numériques, taux de préférence, changements appariés, intervalles descriptifs bootstrap par ouverture et coût CPU. Les bras restent des prototypes jusqu'au tournoi à cadence égale. 

Driver comme celui du pilot avec deux arms nouveaux : eg_no_nmp=true, eg_pieces=12 ou 24. Les autres paramètres d'endgame de la base sont false, donc les gates affectent uniquement le NMP dans ce corps. Code et corpus de sélection figés avant les requêtes.

## Script

```python
"""One case per opening disjoint from the 189 pilot cases. Stage1 score-based
selection, deep Scan then fixed exact nodes. Frozen phase gates <=12, <=24."""
import sys,json,random,os,fcntl
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import deepen as d
sys.path.insert(0,str(P.parent/'ablation'))
import run as ab
import match as m
BASE=P.parent.parent
ab.DRIVER=BASE.parent.parent/'mtdp_rc2_source/driver_loss_gate'
ab.ARMS=[('base1600k',1600000,0),('no_nmp',1600000,1),('gate12',1600000,4),('gate24',1600000,5)]
def load():
    pilot,gs,oo=ab.load();used={r['id'] for r in pilot}
    assert len(used)==142
    candidates={}
    for tag in ('losses','controls'):
        for f in sorted(P.parent.glob(tag+'_*.jsonl')):
            for l in f.open():
                g=json.loads(l)
                if g['id'] in used:continue
                for r in g['rows']:
                    if r['status']!='compared' or r['delta']<.5 or any(abs(v['score'])>=90 for v in r['children'].values()):continue
                    k=g['id'];c=dict(id=k,white=g['white'],group=g['group'],row=r,labels=['fresh_gate'],outcome=gs[k,g['white']]['score'])
                    # Prefer initially playable; within band use biggest delta, deterministic ties.
                    score=(r['root']['score']>=-1.5,r['delta'],-r['ply'],g['white'])
                    if k not in candidates or score>candidates[k][0]:candidates[k]=score,c
    cs=[v[1] for k,v in sorted(candidates.items())];assert len(cs)==49
    assert not used.intersection(c['id'] for c in cs)
    random.Random(20261230).shuffle(cs)
    return cs,gs,oo
def worker(core,cs,gs,oo):
    j=m.Jass(core);s=m.Scan(core);a=ab.Corrected(core)
    try:
        path=P/f'gate_{core}.jsonl';done=set()
        if path.exists():
            for l in path.open():done.add(json.loads(l)['id'])
        with path.open('a',buffering=1) as fh:
            for c in cs:
                if c['id'] in done:continue
                g=gs[c['id'],c['white']];o=oo[c['id']]
                r=d.evaluate(j,s,c,g,o);r['outcome']=c['outcome']
                q=[r['results'][k].get(arm,{}).get('q') for arm in ('scan400','scan1200') for k in ('played','best')]
                if any(v is None or abs(v)>=90 for v in q):r['status']='missing_or_mate'
                elif min(q[1]-q[0],q[3]-q[2])<.5:r['status']='unstable'
                else:
                    r['reference_delta']=q[3]-q[2]
                    j0,j1=[r['results'][k].get('jass1200',{}).get('q') for k in ('played','best')]
                    r['old_delta']=j1-j0 if j0 is not None and j1 is not None else None
                    r['category']='fresh';r['status']='stable'
                    r['ablation']=ab.evaluate(a,r,g,o)
                fh.write(json.dumps(r,separators=(',',':'))+'\n');fh.flush();os.fsync(fh.fileno());done.add(c['id'])
                print('GATE',core,len(done),len(cs),c['id'],r['status'],flush=True)
    finally:j.close();s.close();a.close()
if __name__=='__main__':
    cs,gs,oo=load();print('FRESH',len(cs),'outcomes', {k:sum(c['outcome']==k for c in cs) for k in (0,.5,1)},flush=True)
    # selection persisted before any query, stable on restart
    p=P/'selection.json';txt=json.dumps(cs,sort_keys=True)
    if p.exists():assert p.read_text()==txt
    else:p.write_text(txt)
    if '--selection' in sys.argv:sys.exit()
    lock=open(P/'gate.lock','w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    with ThreadPoolExecutor(4) as ex:
        fs=[ex.submit(worker,c,cs[i::4],gs,oo) for i,c in enumerate([2,3,6,7])]
        for f in fs:f.result()
    print('GATE COMPLETE',flush=True)
```

## Driver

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
