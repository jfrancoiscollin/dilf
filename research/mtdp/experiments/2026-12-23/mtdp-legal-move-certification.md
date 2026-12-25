# MTDP — utiliser la recherche réduite pour proposer un vrai coup, pas pour certifier seule
25 décembre 2026. **Certificat déterministe dans un modèle minimax à horizon d avec bornes valides; test moteur exploratoire dans le modèle de référence conservateur.**
Pour une position s, (V_d(s)=\max_{a\in A(s)}[-V_{d-1}(T(s,a))]), où T inclut l'historique et règles de nulle. Si une recherche de l'enfant donne une borne haute valide U sur V_{d-1}, alors -U est une borne basse valide de la valeur du coup. Si -U>=beta, on peut certifier V_d(s)>=beta par ce seul coup légal. La recherche réduite (marge fixe/adaptative, politique ou NMP) ne sert qu'à sélectionner le candidat a, pas à prouver la coupure. Si la vérification n'est pas achevée ou ne satisfait pas le seuil, fallback alpha-beta normal. Avec une fenêtre nulle enfant [-beta,-beta+1], un fail-low valide à profondeur d-1 est le certificat; l'expérience ci-dessous utilise full-window froid pour obtenir une valeur de référence, non une intégration alpha-beta. La garantie n'est pas une garantie du résultat réel de partie, ni d'exactitude si la recherche de l'enfant emploie des coupures spéculatives ou une fonction terminale différente. TT et règles d'historique doivent respecter les mêmes hypothèses. 

## Pilot sur le lot réel déjà gelé
348 labels réels, 344 nonmate complets, 223 train/121 test, ouverture-disjoint (75/41). Même recherche prudente, profondeur r=floor(.4d), marge 10*d fixe (pas de retuning). Si le score court exact du modèle franchit beta+m, prendre le meilleur vrai coup court, vérifier sa légalité (liste native), appliquer et chercher le successeur à d-1 avec historique de la racine, mêmes poids CURRICULUM, TT froide et caps identiques. Horloge de la racine nulle; horloge successeur calculée par movegen, signe inversé. Comparer au full-window d de référence, pas à l'heuristique de vérification telle qu'implémentée dans Scan. Le score court et le compte de nœuds reproduisent exactement les labels sauvegardés. 

| Lot | Coupures courtes proposées | Contredites par référence | Certificats achevés >= beta | Contredits par référence | Coût estimé vs recherche complète |
|---|---:|---:|---:|---:|---:|
| Train 223 | 106 | 1 | 102 | 0 | -20,15 % de nœuds |
| Test 121 | 50 | 1 | 49 | 0 | -17,84 % de nœuds |
| Ensemble 344 | 156 | 2 | 151 | 0 | — |

155/156 enfants numériques achevés, un fallback. Sur tous les enfants numériques achevés le score du candidat ne dépasse jamais la valeur complète du modèle (max delta 0). Deux contradictions de la vérification courte éliminées par la vérification du vrai coup; trois propositions supplémentaires non certifiées ou manquantes. 
Coût estimé train : baseline full reference 3 636 650 nœuds ; court + enfant vérifié + full fallback 2 903 862 (-20,15%). Test : 2 309 262 ->1 897 346 (-17,84%). La marge nominale seule épargne 48,72% train /23,94% test mais produit des erreurs. **Ce coût compare des évaluations full-window froides et n'est pas une mesure de gain réel dans alpha-beta** : une coupure standard utilise déjà une recherche de vrai coup narrow-window ; les gains réels dépendent de l'ordre des coups, du réemploi TT, des fenêtres, et de la façon de reprendre le parcours si le candidat échoue. Aucun changement de production. Prochaine étape : intégrer une variante qui réutilise le meilleur coup du probe comme premier candidat et une borne vraie à profondeur complète, éviter double recherche; comparer même scores/nœuds avec référence alpha-beta non spéculative, puis coût CPU et Elo à budget temps égal. Tester sur nouvelles ouvertures, règles de nullité et mate séparées.

## Code reproductible

```python
"""Proof-oriented alternative: use reduced search to propose a *legal* action,
verify its full-depth child independently. Same frozen pilot train/test.
Not a claim of exact minimax for selective quiescence."""
import sys,json,os,fcntl,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__).resolve().parent
BASE=P.parent.parent
sys.path.insert(0,str(BASE));import match as m
SRC=BASE.parent.parent/'mtdp_rc2_source';WEIGHT=BASE.parent/'curriculum.pjtw.raw'
def load():
    R=[json.loads(l) for f in sorted(P.parent.glob('label_*.jsonl')) for l in f.open()]
    out=[]
    for r in R:
        v={int(k):x for k,x in r['values'].items()}
        if not all(x['depth']==k and abs(x['score'])<9000 for k,x in v.items()):continue
        dd=max(1,r['d']*40//100)
        # Freeze nominal margin 10*d. Only candidate cuts from short reference.
        if v[dd]['score']<r['beta']+10*r['d']:continue
        out.append(dict(r,shortdepth=dd,reference=v[r['d']]['score'],reference_nodes=v[r['d']]['nodes'],shortscore=v[dd]['score'],shortnodes=v[dd]['nodes']))
    return out
class Driver(m.Jass):
 def __init__(self,core):
    self.log=open(P/f'cert-{core}.stderr','a')
    self.p=subprocess.Popen(['taskset','-c',str(core),str(SRC/'driver_legal_cert'),str(WEIGHT)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,text=True,bufsize=1);assert self.read()=='READY'
def worker(core,cs):
 j=Driver(core)
 try:
    f=P/f'cert_{core}.jsonl';done=set()
    if f.exists():done={json.loads(l)['id'] for l in f.open()}
    with f.open('a',buffering=1) as fh:
      for r in cs:
        if r['id'] in done:continue
        v=j.send(f"CERTIFY {r['fen']} {r['d']} {r['shortdepth']}").split();assert v[0]=='CERTIFY' and len(v)==13
        sc,dep,ns,child,cdep,cn,stop=map(int,v[1:8])
        assert sc==r['shortscore'] and dep==r['shortdepth'] and ns==r['shortnodes']
        out=dict(r,child_score=child,child_depth=cdep,child_nodes=cn,child_stop=stop,move=' '.join(v[8:]))
        fh.write(json.dumps(out,separators=(',',':'))+'\n');fh.flush();os.fsync(fh.fileno());done.add(r['id'])
        print('CERT',core,len(done),len(cs),flush=True)
 finally:j.close()
if __name__=='__main__':
 cs=load();print('cases',len(cs),'test',sum(r['split']=='test' for r in cs),flush=True)
 lock=open(P/'cert.lock','w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 with ThreadPoolExecutor(2) as ex:
    fs=[ex.submit(worker,c,cs[i::2]) for i,c in enumerate([4,5])]
    for f in fs:f.result()
 print('CERT COMPLETE',flush=True)
```

```cpp
#include "src/scan_eval.hpp"
#include "src/engine.hpp"
#include "src/movegen.hpp"
#include "src/bitbase.hpp"
#include "src/tt.hpp"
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
  }else if(cmd=="CERTIFY"){
   string fen;int depth,shortdepth;cin>>fen>>depth>>shortdepth;auto p=Position::from_fen(fen);if(!p){cout<<"FAIL CERTIFY FEN"<<endl;return 8;}
   SearchLimits v;v.max_depth=shortdepth;v.max_nodes=1600000;v.node_limit_mode=NodeLimitMode::Exact;v.threads=1;v.tt_mb=16;v.nnue=net.get();
   v.params.nmp_min_depth=99;v.params.rfp_max_depth=0;v.params.razor_max_depth=0;v.params.probcut_min_depth=0;v.params.multicut_min_depth=0;v.params.singular_min_depth=99;v.params.lmr_min_depth=99;v.params.lmp_max_depth=0;v.params.use_improving=false;
   auto r=jass::search(*p,v);
   MoveList legal;generate_legal_moves(*p,legal);
   if(find(legal.begin(),legal.end(),r.best_move)==legal.end()){cout<<"FAIL CERTIFY MOVE"<<endl;return 9;}
   auto child=p->after(r.best_move);v.max_depth=depth-1;
   TranspositionTable tt;tt.resize_mb(v.tt_mb);
   vector<ZobristHash> hist{p->hash()};
   auto c=jass::search(child,v,tt,hist);
   cout<<"CERTIFY "<<r.score<<' '<<r.completed_depth<<' '<<r.nodes<<' '<<-c.score<<' '<<c.completed_depth<<' '<<c.nodes<<' '<<int(c.stop_reason)<<' ';printmove(r.best_move);cout<<endl;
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

## Rapport

```python
import json
from pathlib import Path
P=Path(__file__).resolve().parent
R=[json.loads(l) for f in P.glob('cert_*.jsonl') for l in f.open()]
L=[json.loads(l) for f in P.parent.glob('label_*.jsonl') for l in f.open()]
Q=[r for r in L if all(v['depth']==int(k) and abs(v['score'])<9000 for k,v in r['values'].items())]
assert len(R)==len(set(r['id'] for r in R))==156
for tag in ('train','test'):
 r=[x for x in R if x['split']==tag];q=[x for x in Q if x['split']==tag];by={x['id']:x for x in r}
 elig=[x for x in r if x['child_depth']==x['d']-1 and abs(x['child_score'])<9000]
 accept=[x for x in elig if x['child_score']>=x['beta']]
 contra=[x for x in accept if x['reference']<x['beta']]
 cost=sum(x['values'][str(x['d'])]['nodes'] for x in q)
 spent=0;nominal=0;certcuts={x['id'] for x in accept}
 for x in q:
  v=x['values'];sh=v[str(max(1,x['d']*40//100))]['nodes'];full=v[str(x['d'])]['nodes']
  spent+=sh;nominal+=sh
  if x['id'] in by:
   spent+=by[x['id']]['child_nodes']
   if x['id'] not in certcuts:spent+=full
  else:spent+=full;nominal+=full
 print(tag,'all',len(q),'proposed',len(r),'valid child',len(elig),'cert',len(accept),'contradictions',len(contra),'orig false',sum(x['reference']<x['beta'] for x in r),'cost',cost,'spent',spent,'savings',1-spent/cost,'nominal',1-nominal/cost)
 print('reference violations',[(x['id'],x['beta'],x['reference'],x['child_score']) for x in contra])
 print('child>root discrepancy',sum(x['child_score']>x['reference'] for x in elig),'max',max(x['child_score']-x['reference'] for x in elig))
```

```text
train all 223 proposed 106 valid child 105 cert 102 contradictions 0 orig false 1 cost 3636650 spent 2903862 savings 0.20150083180949496 nominal 0.48718078451321956
reference violations []
child>root discrepancy 0 max 0
test all 121 proposed 50 valid child 50 cert 49 contradictions 0 orig false 1 cost 2309262 spent 1897346 savings 0.17837560224868376 nominal 0.23940852099068877
reference violations []
child>root discrepancy 0 max 0
```
