# Comparaison en jeu des deux candidats NMP
25 décembre 2026. Deux pilotes de 200 parties chacun, même pool indépendant de 100 ouvertures (25 chacune à 4/6/8/10 plies), deux couleurs par ouverture, pool SHA be99b8e2d4c29026ce9ba72227fa7b9554cb208d20d7053e8862bf949858cb3b. Exclut toutes ouvertures du tournoi Scan, ancien pool, tournoi NMP global et son démarrage interrompu. Référence RC2 corrigé PR1098, poids CURRICULUM inchangés SHA 319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1. Même binaire SHA 775197fe9bd6f345580a0fbbe3ae0cf5d4e4e022b6d6621972e9659c754de848 pour les deux pilotes. Préchauffage explicite bitbases avant READY; 100ms/coup, TT16 MiB, 1 thread, CAP300 demi-coups, état et légalité contrôlés par les deux moteurs, CPU AMD EPYC7763. 
- Gate24: cores2/3, candidat mode5, eg_no_nmp=true, eg_pieces=24, base mode0.
- Verify: cores6/7, candidat mode6, nmp_min_depth=99 et scan_verify_pruning=true, base mode0.
Aucun autre paramètre. Deux bras sans changement de production. Rapporter WDL, Elo, CI95 bootstrap par ouverture (20000, seed826431); sensibilité first violation >120/150ms; scores de paires comparés sur mêmes ouvertures et bootstrap apparié entre bras (ne pas inférer supériorité par différence d'Elo non appariée). Ne pas arrêter tôt. Si différence non significative, ne pas promouvoir. Les deux comparaisons sont exploratoires, confirmation indépendante avant production.

## Code commun driver

```cpp
#include "src/scan_eval.hpp"
#include "src/bitbase.hpp"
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
  }else if(cmd=="SEARCH"||cmd=="DEPTH"||cmd=="NODES"||cmd=="TIME"){
   if(cmd=="TIME"){int arm;cin>>l.movetime_ms>>arm;l.max_nodes=0;l.max_depth=64;l.node_limit_mode=NodeLimitMode::Periodic;l.params=SearchParams{};if(arm==1)l.params.nmp_min_depth=99;if(arm==4){l.params.eg_no_nmp=true;l.params.eg_pieces=12;}if(arm==5){l.params.eg_no_nmp=true;l.params.eg_pieces=24;}if(arm==6){l.params.nmp_min_depth=99;l.params.scan_verify_pruning=true;}}else if(cmd=="NODES"){int arm;cin>>l.max_nodes>>arm;l.movetime_ms=0;l.max_depth=64;l.node_limit_mode=NodeLimitMode::Exact;l.params=SearchParams{};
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

## gate24

```python
"""200-game paired 100ms pilot, corrected RC2 baseline versus NMP off only at <=24 pieces.
New openings (disjoint from prior tournaments), same binary and weights."""
import sys,json,random,os,time,fcntl,subprocess,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent.parent));import match as m
BASE=P.parent.parent
DRIVER=BASE.parent.parent/'mtdp_rc2_source/driver_nmp_candidates'
WEIGHT=BASE.parent/'curriculum.pjtw.raw'
CORES=[2, 3];MS=100;CAP=300;OPT=5
class Jass(m.Jass):
 def __init__(self,core,arm):
    self.log=open(P/f'driver-{core}-{arm}.stderr','a')
    self.p=subprocess.Popen(['taskset','-c',str(core),str(DRIVER),str(WEIGHT)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,text=True,bufsize=1);assert self.read()=='READY'
    self.arm=arm
 def warm(self):
    self.send('FEN B:W31,K3,K6,K14:B15,K16')
    self.send(f'TIME {MS} {self.arm}')
def get_pool(a):
 p=P/'openings.json'
 if p.exists():return json.loads(p.read_text())
 old=json.loads((BASE/'openings.json').read_text())+json.loads((BASE/'old-openings.json').read_text())+json.loads((BASE/'nmp_match'/'discarded-prewarm'/'openings.json').read_text())+json.loads((BASE/'nmp_match'/'openings.json').read_text())
 seen={x['state'].split()[1] for x in old};fens={x['state'].split()[6] for x in old};pool=[]
 for group,seed0 in enumerate([99173293,19345583,26179021,57601987]):
    rng=random.Random(seed0);n=4+2*group
    while len(pool)<25*(group+1):
        seed=rng.randrange(1,2**32-1);s=a.send(f'OPEN {seed} {n}');t=s.split()
        if t[3]!='-' or t[1] in seen or t[6] in fens or int(t[4])<2 or int(t[5])!=0:continue
        seen.add(t[1]);fens.add(t[6]);pool.append(dict(id=len(pool),seed=seed,plies=n,state=s,group=group))
 p.write_text(json.dumps(pool,indent=2));return pool
def game(a,b,o,ow,cap):
 s=a.send(f"OPEN {o['seed']} {o['plies']}");assert s==b.send(f"OPEN {o['seed']} {o['plies']}")==o['state']
 moves=[];stats={k:dict(nodes=0,depth=0,wall=0.,cpu=0.,plies=0,late_120=0,late_150=0,max_wall=0.) for k in ('base','opt')}
 for ply in range(cap+1):
    t=s.split();res=t[3]
    if res!='-' or ply==cap:
        if res=='-':res='DCAP'
        score=.5 if res.startswith('D') else float((res=='W')==ow)
        return dict(id=o['id'],opt_white=ow,result=res,score=score,plies=ply,stats=stats,moves=moves,final_state=s)
    opt=(t[2]=='W')==ow;j=b if opt else a;arm='opt' if opt else 'base'
    legal=j.send('LEGAL').split(' ; ')[1:]
    st=time.monotonic();r=j.send(f'TIME {MS} {j.arm}').split();wall=(time.monotonic()-st)*1000
    assert r[0]=='BEST' and len(r)==12
    mm=' '.join(r[1:6]);assert mm in legal
    n,d,sc,cpu=int(r[6]),int(r[7]),int(r[8]),float(r[10])
    q=stats[arm];q['nodes']+=n;q['depth']+=d;q['wall']+=wall;q['cpu']+=cpu;q['plies']+=1;q['late_120']+=wall>120;q['late_150']+=wall>150;q['max_wall']=max(q['max_wall'],wall)
    moves.append([arm,mm,n,d,sc,wall,cpu,dict(stop_reason=int(r[11]),internal_wall_ms=float(r[9]))])
    s=a.send('MOVE '+mm);assert s==b.send('MOVE '+mm)
def worker(core,cs,smoke=False):
 a=Jass(core,0);b=Jass(core,OPT)
 try:
    a.warm();b.warm()
    if smoke:
      for ow in [True,False]:
        r=game(a,b,cs[0],ow,60);print('SMOKE',ow,r['result'],r['plies'],'captures',sum(int(m[1].split()[2])>0 for m in r['moves']),flush=True)
      return
    path=P/f'games_{core}.jsonl';done=set()
    if path.exists():
        for l in path.open():
            r=json.loads(l);k=r['id'],r['opt_white'];assert k not in done;done.add(k)
    with path.open('a',buffering=1) as fh:
      for o in cs:
        for ow in (bool(o['id']%2),not bool(o['id']%2)):
          k=o['id'],ow
          if k in done:continue
          r=game(a,b,o,ow,CAP);r['core']=core;r['finished_at']=time.time()
          fh.write(json.dumps(r,separators=(',',':'))+'\n');fh.flush();os.fsync(fh.fileno());done.add(k)
          print('GAME',core,len(done),2*len(cs),o['id'],ow,r['score'],r['plies'],flush=True)
 finally:a.close();b.close()
if __name__=='__main__':
 lock=open(P/'match.lock','w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 a=Jass(CORES[0],0)
 try:pool=get_pool(a)
 finally:a.close()
 print('OPENINGS',len(pool),hashlib.sha256((P/'openings.json').read_bytes()).hexdigest(),flush=True)
 if '--prepare' in sys.argv:sys.exit()
 if '--smoke' in sys.argv:worker(CORES[0],pool,True);sys.exit()
 with ThreadPoolExecutor(len(CORES)) as ex:
    fs=[ex.submit(worker,c,pool[i::len(CORES)]) for i,c in enumerate(CORES)]
    for f in fs:f.result()
 print('COMPLETE',flush=True)
```

## verify

```python
"""200-game paired 100ms pilot, corrected RC2 baseline versus NMP off + Scan verification pruning.
New openings (disjoint from prior tournaments), same binary and weights."""
import sys,json,random,os,time,fcntl,subprocess,hashlib
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent.parent));import match as m
BASE=P.parent.parent
DRIVER=BASE.parent.parent/'mtdp_rc2_source/driver_nmp_candidates'
WEIGHT=BASE.parent/'curriculum.pjtw.raw'
CORES=[6, 7];MS=100;CAP=300;OPT=6
class Jass(m.Jass):
 def __init__(self,core,arm):
    self.log=open(P/f'driver-{core}-{arm}.stderr','a')
    self.p=subprocess.Popen(['taskset','-c',str(core),str(DRIVER),str(WEIGHT)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,text=True,bufsize=1);assert self.read()=='READY'
    self.arm=arm
 def warm(self):
    self.send('FEN B:W31,K3,K6,K14:B15,K16')
    self.send(f'TIME {MS} {self.arm}')
def get_pool(a):
 p=P/'openings.json'
 if p.exists():return json.loads(p.read_text())
 old=json.loads((BASE/'openings.json').read_text())+json.loads((BASE/'old-openings.json').read_text())+json.loads((BASE/'nmp_match'/'discarded-prewarm'/'openings.json').read_text())+json.loads((BASE/'nmp_match'/'openings.json').read_text())
 seen={x['state'].split()[1] for x in old};fens={x['state'].split()[6] for x in old};pool=[]
 for group,seed0 in enumerate([99173293,19345583,26179021,57601987]):
    rng=random.Random(seed0);n=4+2*group
    while len(pool)<25*(group+1):
        seed=rng.randrange(1,2**32-1);s=a.send(f'OPEN {seed} {n}');t=s.split()
        if t[3]!='-' or t[1] in seen or t[6] in fens or int(t[4])<2 or int(t[5])!=0:continue
        seen.add(t[1]);fens.add(t[6]);pool.append(dict(id=len(pool),seed=seed,plies=n,state=s,group=group))
 p.write_text(json.dumps(pool,indent=2));return pool
def game(a,b,o,ow,cap):
 s=a.send(f"OPEN {o['seed']} {o['plies']}");assert s==b.send(f"OPEN {o['seed']} {o['plies']}")==o['state']
 moves=[];stats={k:dict(nodes=0,depth=0,wall=0.,cpu=0.,plies=0,late_120=0,late_150=0,max_wall=0.) for k in ('base','opt')}
 for ply in range(cap+1):
    t=s.split();res=t[3]
    if res!='-' or ply==cap:
        if res=='-':res='DCAP'
        score=.5 if res.startswith('D') else float((res=='W')==ow)
        return dict(id=o['id'],opt_white=ow,result=res,score=score,plies=ply,stats=stats,moves=moves,final_state=s)
    opt=(t[2]=='W')==ow;j=b if opt else a;arm='opt' if opt else 'base'
    legal=j.send('LEGAL').split(' ; ')[1:]
    st=time.monotonic();r=j.send(f'TIME {MS} {j.arm}').split();wall=(time.monotonic()-st)*1000
    assert r[0]=='BEST' and len(r)==12
    mm=' '.join(r[1:6]);assert mm in legal
    n,d,sc,cpu=int(r[6]),int(r[7]),int(r[8]),float(r[10])
    q=stats[arm];q['nodes']+=n;q['depth']+=d;q['wall']+=wall;q['cpu']+=cpu;q['plies']+=1;q['late_120']+=wall>120;q['late_150']+=wall>150;q['max_wall']=max(q['max_wall'],wall)
    moves.append([arm,mm,n,d,sc,wall,cpu,dict(stop_reason=int(r[11]),internal_wall_ms=float(r[9]))])
    s=a.send('MOVE '+mm);assert s==b.send('MOVE '+mm)
def worker(core,cs,smoke=False):
 a=Jass(core,0);b=Jass(core,OPT)
 try:
    a.warm();b.warm()
    if smoke:
      for ow in [True,False]:
        r=game(a,b,cs[0],ow,60);print('SMOKE',ow,r['result'],r['plies'],'captures',sum(int(m[1].split()[2])>0 for m in r['moves']),flush=True)
      return
    path=P/f'games_{core}.jsonl';done=set()
    if path.exists():
        for l in path.open():
            r=json.loads(l);k=r['id'],r['opt_white'];assert k not in done;done.add(k)
    with path.open('a',buffering=1) as fh:
      for o in cs:
        for ow in (bool(o['id']%2),not bool(o['id']%2)):
          k=o['id'],ow
          if k in done:continue
          r=game(a,b,o,ow,CAP);r['core']=core;r['finished_at']=time.time()
          fh.write(json.dumps(r,separators=(',',':'))+'\n');fh.flush();os.fsync(fh.fileno());done.add(k)
          print('GAME',core,len(done),2*len(cs),o['id'],ow,r['score'],r['plies'],flush=True)
 finally:a.close();b.close()
if __name__=='__main__':
 lock=open(P/'match.lock','w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 a=Jass(CORES[0],0)
 try:pool=get_pool(a)
 finally:a.close()
 print('OPENINGS',len(pool),hashlib.sha256((P/'openings.json').read_bytes()).hexdigest(),flush=True)
 if '--prepare' in sys.argv:sys.exit()
 if '--smoke' in sys.argv:worker(CORES[0],pool,True);sys.exit()
 with ThreadPoolExecutor(len(CORES)) as ex:
    fs=[ex.submit(worker,c,pool[i::len(CORES)]) for i,c in enumerate(CORES)]
    for f in fs:f.result()
 print('COMPLETE',flush=True)
```
