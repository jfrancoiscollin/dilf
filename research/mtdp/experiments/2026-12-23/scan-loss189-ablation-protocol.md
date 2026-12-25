# Diagnostic de la recherche sur 189 positions de désaccord Scan – 25 décembre

Corpus figé avant calcul : les 189 cas sans score de mat du diagnostic 300 défaites, où Scan préfère l'alternative de >=0,50 pion à 400 et à 1200 ms. 119 prioritaires (111 petite marge du Jass gelé, huit préférence opposée) et 70 cas comparateurs où Jass a aussi préféré l'alternative de >=0,50. Corpus enrichi en erreurs, pas un holdout. Pas de modification des poids CURRICULUM ni du moteur de production.

Le driver est construit à partir des objets RC2 corrigés PR1098 (métadonnées de promotion de dames), mêmes macros de compilation et même poids. Replay exact de l'ouverture et de l'historique; résolution du coup complet via départ, arrivée, nombre et masque de prises, en recalculant le seul indicateur promotion; état FEN/hash/clock/terminal et chaîne forcée identiques aux données du diagnostic. Fresh new_game avant chaque enfant. NodeLimitMode::Exact, max depth 64, un thread, 16 MiB TT, ordres des dix requêtes randomisés par position. Toutes les configurations évaluent les deux enfants avec le même budget par enfant. Cinq bras préfixés :
- base 400k : référence pour sensibilité au budget.
- base 1600k : référence principale à coût de nœuds strict.
- NMP désactivé (nmp_min_depth=99, condition dans search.cpp; ne pas utiliser disable_null_move qui n'est pas consommé par ce corps).
- exemption de réduction/pruning des coups tranquilles forçants (no_reduce_forcing=1).
- quiescence avec sacrifice forçant supplémentaire (qs_forcing_depth=1).

Comparer à 1,6M nœuds par enfant : préférence signée et demi-pion, taux positif/fortement positif, changements appariés par rapport à base1600k, coût CPU, profondeur et budget réellement consommé. Ne jamais imputer les scores manquants; exclure mate dans n'importe quel bras du tableau numérique commun; analyser séparément les saturations. Strates préfixées prioritaire119/comparateur70, phase, contraste Scan; bootstrap par ouverture (5000, seed20261225) sur les deltas de taux de préférence, non preuve Elo. Une amélioration sur ce corpus doit être vérifiée sur des positions nouvelles à budget temps comparable. Même si Scan préfère un coup, ce n'est pas une preuve de vérité.

Smoke : id183, noirs, ply117; 5 bras, 10 recherches, états identiques, caps exacts; cas repris dans corpus complet. La première compilation sans macros n'était pas ABI compatible; recompilation avec les macros du Makefile de référence a résolu le problème avant tout résultat expérimental. 

## Code : driver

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

## Code : orchestration

```python
"""Frozen diagnostic ablation on all 189 nonmate stable Scan contrasts.
Not a holdout or strength test. Corrected PR1098 metadata, exact node budget,
fresh history per query; all logged at case completion."""
import sys,json,random,os,fcntl,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent.parent))
import match as m
BASE=P.parent.parent
ROOT=BASE.parent.parent
DRIVER=ROOT/'mtdp_rc2_source/driver_loss_diag'
WEIGHT=BASE.parent/'curriculum.pjtw.raw'
ARMS=[('base400k',400000,0),('base1600k',1600000,0),('no_nmp',1600000,1),('no_reduce_forcing',1600000,2),('qs_forcing1',1600000,3)]
def load():
    gs={(g['id'],g['opt_white']):g for f in ('games_2.jsonl','games_3.jsonl') for l in open(f) for g in [json.loads(l)]}
    oo={o['id']:o for o in json.load(open('openings.json'))}
    rr=[json.loads(l) for f in sorted(P.parent.glob('deep_*.jsonl')) for l in open(f)]
    assert len(rr)==463
    out=[]
    for r in rr:
        q=[(r['results'][a].get(k,{}).get('q')) for k in ('scan400','scan1200','jass1200') for a in ('played','best')]
        if any(v is None or abs(v)>=90 for v in q):continue
        d=[q[i+1]-q[i] for i in (0,2,4)]
        if min(d[:2])<.5:continue
        out.append(dict(r,reference_delta=d[1],old_delta=d[2],category='same' if d[2]>=.5 else 'opposed' if d[2]<=-.5 else 'small'))
    assert len(out)==189
    out.sort(key=lambda r:(r['id'],r['white'],r['ply']));random.Random(20261230).shuffle(out)
    return out,gs,oo
class Corrected(m.Jass):
    def __init__(self,core):
        self.log=open(P/f'driver-{core}.stderr','a')
        self.p=subprocess.Popen(['taskset','-c',str(core),str(DRIVER),str(WEIGHT)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,text=True,bufsize=1);assert self.read()=='READY'
def norm(s): 
    a=s.split();return a[0],a[1],a[2],a[4]
def move(j,s):
    legal=j.send('LEGAL').split(' ; ')[1:];ms=[x for x in legal if norm(x)==norm(s)]
    assert len(ms)==1,(s,ms)
    return j.send('MOVE '+ms[0])
def prepare(j,r,g,o,key):
    s=j.send(f"OPEN {o['seed']} {o['plies']}");assert s==o['state']
    for mm in g['moves'][:r['ply']]:s=move(j,mm[1])
    assert s.split()[6]==r['fen']
    s=move(j,r[key]);sig=-1;forced=0
    while s.split()[3]=='-' and int(s.split()[4])==1:
        s=j.send('MOVE '+j.send('LEGAL').split(' ; ')[1]);sig=-sig;forced+=1
    old=r['results'][key];assert s==old['state'] and sig==old['sign'] and forced==old['forced'],(s,old['state'])
    assert s.split()[3]=='-'
    return sig
def evaluate(j,r,g,o):
    out={k:r[k] for k in ('id','white','group','ply','fen','played','best','reference_delta','old_delta','category')}
    out['arms']={}
    order=[(k,arm,n,mode) for arm,n,mode in ARMS for k in ('played','best')]
    random.Random(r['id']*10000+r['ply']*2+int(r['white'])).shuffle(order)
    for k,arm,n,mode in order:
        sign=prepare(j,r,g,o,k)
        s=j.send(f'NODES {n} {mode}').split()
        assert s[0]=='BEST' and len(s)==12
        nd,dep,score,wall,cpu,stop=int(s[6]),int(s[7]),int(s[8]),float(s[9]),float(s[10]),int(s[11])
        assert nd<=n,(n,nd)
        q=sign*score/100 if nd>0 and dep>0 else None
        out['arms'].setdefault(arm,{})[k]=dict(q=q,nodes=nd,depth=dep,wall=wall,cpu=cpu,stop=stop,move=' '.join(s[1:6]))
    return out
def worker(core,cs,gs,oo):
    j=Corrected(core)
    try:
        f=P/f'ablation_{core}.jsonl';done=set()
        if f.exists():
            for l in f.read_text().splitlines():
                r=json.loads(l);done.add((r['id'],r['white'],r['ply']))
        with f.open('a',buffering=1) as fh:
            for r in cs:
                k=(r['id'],r['white'],r['ply'])
                if k in done:continue
                v=evaluate(j,r,gs[r['id'],r['white']],oo[r['id']]);fh.write(json.dumps(v,separators=(',',':'))+'\n');fh.flush();os.fsync(fh.fileno());done.add(k)
                print('ABL',core,len(done),len(cs),k,flush=True)
    finally:j.close()
if __name__=='__main__':
    cs,gs,oo=load();print('cases',len(cs),'driver',DRIVER,flush=True)
    if '--smoke' in sys.argv:
        j=Corrected(4)
        try:
            r=cs[0];print(json.dumps(evaluate(j,r,gs[r['id'],r['white']],oo[r['id']]),indent=2))
        finally:j.close()
        sys.exit()
    lock=open(P/'ablation.lock','w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    with ThreadPoolExecutor(4) as ex:
        fs=[ex.submit(worker,c,cs[i::4],gs,oo) for i,c in enumerate([2,3,6,7])]
        for f in fs:f.result()
    print('ABLATION COMPLETE',flush=True)
```
