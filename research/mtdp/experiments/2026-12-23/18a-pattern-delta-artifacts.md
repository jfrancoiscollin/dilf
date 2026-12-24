# Pattern-delta and restricted cache artifacts

Reference RC1 source merge 730282cb640621997754420673feb91ac6d492ca and direct specialization chapter 16. The cache eval patch applies on top of direct, other patches against RC1. No weights included. 

## pattern_delta_rc1/actual_pattern_delta.py

```python
import json,collections,pathlib,re,struct,hashlib,numpy as np
root=pathlib.Path('..'); header=(root/'release_preflight/rc_native/pattern_jass/src/pattern.hpp').read_text();patrows=re.findall(r'\{\{\s*((?:\d+\s*,\s*){11}\d+)\s*\},\s*"([^"]+)"\}',header); patterns=[[int(q) for q in a.split(',')] for a,name in patrows];assert len(patterns)==8 and all(len(p)==12 for p in patterns)
weight=root/'curriculum.pjtw.raw';raw=weight.read_bytes();magic,version,scale,n,n_ext=struct.unpack_from('<5I',raw); assert n==len(patterns)*531441 and hashlib.sha256(raw).hexdigest()=='319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1'; vals=np.frombuffer(raw,dtype='<i4',count=2*n,offset=20).reshape(2,n);pow3=[3**j for j in range(12)];off=[i*531441 for i in range(len(patterns))]
print('champion patterns',len(patterns),'buckets',n,'scale',scale,'version',version)
for i in range(len(patterns)):
 v=vals[:,off[i]:off[i]+531441];pairs=np.unique(v.T,axis=0); print(i,patrows[i][1],'distinct pairs',len(pairs),'zero pairs',int(np.count_nonzero(np.all(v==0,axis=0))), 'range',int(v.min()),int(v.max()))
def parse(fen):
 trait,*s=fen.split(':');b={}
 for side in s:
  for v in side[1:].split(','):
   if not v:continue
   k=v.startswith('K');sq=int(v[1:] if k else v);assert sq not in b and 1<=sq<=50;b[sq]=(side[0],k)
 return trait,b
refs=[[] for _ in range(51)]
for i,p in enumerate(patterns):
 for j,s in enumerate(p):refs[s].append((i,pow3[j]))
def cell(x):return 0 if x is None or x[1] else (1 if x[0]=='B' else 2)
def full(b):return [sum(cell(b.get(s))*pow3[j] for j,s in enumerate(p)) for p in patterns]
for name in ['elo_400','elo_confirm_400']:
 p=root/name;pool=json.loads((p/'openings.json').read_text());count=collections.defaultdict(collections.Counter);n_game=0; changed_weight=0; equal_weight=0; checks=0
 for f in p.glob('games_*.jsonl'):
  for line in f.open():
   g=json.loads(line);n_game+=1;trait,b=parse(pool[g['id']]['state'].split()[-1]);idx=full(b)
   for m in g['moves']:
    f0,t,nc,prom,mask=map(int,m[1].split());assert b[f0][0]==trait;caps=[sq for sq in range(1,51) if mask>>(sq-1)&1];assert len(caps)==nc and all(sq in b and b[sq][0]!=trait for sq in caps);assert f0==t or t not in b;touch=set([f0,t,*caps]);before={sq:cell(b.get(sq)) for sq in touch};prev=idx.copy();phase='end' if len(b)<=12 else 'mid' if len(b)<=24 else 'early';c,k=b.pop(f0)
    for sq in caps:del b[sq]
    b[t]=(c,k or bool(prom));trait='B' if trait=='W' else 'W'
    for sq in touch:
     delta=cell(b.get(sq))-before[sq]
     if delta:
      for i,mult in refs[sq]:idx[i]+=delta*mult
    # independent full index check on every edge
    assert idx==full(b);chs=[i for i,(a,z) in enumerate(zip(prev,idx)) if a!=z]; eq=0
    for i in chs:
     a,z=off[i]+prev[i],off[i]+idx[i];eq+=int(vals[0,a]==vals[0,z] and vals[1,a]==vals[1,z])
    for category in ('all',phase,'capture' if nc else 'king_quiet' if k else 'man_quiet'):
     co=count[category];co['moves']+=1;co['changed']+=len(chs);co['same_weight_despite_changed']+=eq;co[f'k{len(chs)}']+=1
    checks+=1
   assert (trait,b)==parse(g['final_state'].split()[-1])
 print(name,'games',n_game,'checked',checks)
 for key,c in count.items():print(key,dict(c),'reused_fraction',round(1-c['changed']/(len(patterns)*c['moves']),4))
```

## pattern_delta_rc1/actual_pattern_delta.log

```
champion patterns 8 buckets 4251528 scale 1000 version 515
0 v_top_0 distinct pairs 17721 zero pairs 499129 range -1355 918
1 v_top_1 distinct pairs 16701 zero pairs 501110 range -1420 842
2 v_top_2 distinct pairs 16731 zero pairs 500735 range -1227 815
3 v_top_3 distinct pairs 17215 zero pairs 499662 range -1723 1158
4 v_bot_0 distinct pairs 17215 zero pairs 499662 range -1158 1723
5 v_bot_1 distinct pairs 16731 zero pairs 500735 range -815 1227
6 v_bot_2 distinct pairs 16701 zero pairs 501110 range -842 1420
7 v_bot_3 distinct pairs 17721 zero pairs 499129 range -918 1355
elo_400 games 400 checked 63085
all {'moves': 63085, 'changed': 137751, 'same_weight_despite_changed': 74, 'k2': 17633, 'k1': 5391, 'k3': 8301, 'k4': 9592, 'k5': 3938, 'k6': 2209, 'k0': 15902, 'k7': 73, 'k8': 46} reused_fraction 0.7271
early {'moves': 19286, 'changed': 55811, 'same_weight_despite_changed': 24, 'k2': 7598, 'k1': 2159, 'k3': 3377, 'k4': 3499, 'k5': 1643, 'k6': 947, 'k7': 40, 'k8': 19, 'k0': 4} reused_fraction 0.6383
man_quiet {'moves': 35448, 'changed': 91492, 'same_weight_despite_changed': 39, 'k2': 16008, 'k1': 5229, 'k3': 5705, 'k4': 6117, 'k6': 719, 'k5': 1670} reused_fraction 0.6774
capture {'moves': 11990, 'changed': 46259, 'same_weight_despite_changed': 35, 'k5': 2268, 'k4': 3475, 'k3': 2596, 'k2': 1625, 'k0': 255, 'k6': 1490, 'k7': 73, 'k1': 162, 'k8': 46} reused_fraction 0.5177
mid {'moves': 16245, 'changed': 48688, 'same_weight_despite_changed': 42, 'k4': 3518, 'k3': 3234, 'k1': 1555, 'k2': 5541, 'k6': 793, 'k5': 1437, 'k0': 122, 'k7': 26, 'k8': 19} reused_fraction 0.6254
king_quiet {'moves': 15647, 'changed': 0, 'same_weight_despite_changed': 0, 'k0': 15647} reused_fraction 1.0
end {'moves': 27554, 'changed': 33252, 'same_weight_despite_changed': 8, 'k5': 858, 'k0': 15776, 'k2': 4494, 'k3': 1690, 'k4': 2575, 'k1': 1677, 'k6': 469, 'k7': 7, 'k8': 8} reused_fraction 0.8492
elo_confirm_400 games 366 checked 54632
all {'moves': 54632, 'changed': 124096, 'same_weight_despite_changed': 75, 'k2': 15915, 'k3': 7578, 'k4': 8601, 'k1': 5000, 'k6': 1890, 'k5': 3589, 'k0': 11946, 'k8': 52, 'k7': 61} reused_fraction 0.7161
early {'moves': 18089, 'changed': 51425, 'same_weight_despite_changed': 14, 'k2': 7190, 'k3': 3218, 'k4': 3210, 'k1': 2176, 'k6': 797, 'k5': 1449, 'k8': 19, 'k7': 28, 'k0': 2} reused_fraction 0.6446
man_quiet {'moves': 32025, 'changed': 82174, 'same_weight_despite_changed': 40, 'k2': 14431, 'k3': 5175, 'k4': 5439, 'k1': 4863, 'k6': 583, 'k5': 1534} reused_fraction 0.6793
capture {'moves': 10868, 'changed': 41922, 'same_weight_despite_changed': 35, 'k4': 3162, 'k3': 2403, 'k6': 1307, 'k5': 2055, 'k2': 1484, 'k1': 137, 'k0': 207, 'k8': 52, 'k7': 61} reused_fraction 0.5178
mid {'moves': 14553, 'changed': 43868, 'same_weight_despite_changed': 46, 'k4': 3123, 'k2': 4973, 'k5': 1364, 'k3': 2859, 'k1': 1379, 'k6': 715, 'k8': 21, 'k0': 91, 'k7': 28} reused_fraction 0.6232
end {'moves': 21990, 'changed': 28803, 'same_weight_despite_changed': 15, 'k2': 3752, 'k5': 776, 'k6': 378, 'k1': 1445, 'k4': 2268, 'k3': 1501, 'k0': 11853, 'k8': 12, 'k7': 5} reused_fraction 0.8363
king_quiet {'moves': 11739, 'changed': 0, 'same_weight_despite_changed': 0, 'k0': 11739} reused_fraction 1.0
```

## pattern_delta_rc1/probe_profile.cpp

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
extern "C" void mtdp_profile_print();
struct Sample {Position p;vector<ZobristHash> hist;};
uint64_t digest=14695981039346656037ULL;
void mix(uint64_t x){digest^=x;digest*=1099511628211ULL;}
void moveout(ostream& os,Move m){os<<int(m.from)<<','<<int(m.to)<<','<<int(m.num_captures)<<','<<m.promotes<<','<<m.captured;}
string receipt(SearchResult const&r){ostringstream o;o<<r.score<<' '<<r.depth<<' '<<r.completed_depth<<' '<<r.effective_depth<<' '<<int(r.stop_reason)<<' '<<r.aborted_iteration<<' '<<r.nodes<<' '<<r.eval_calls<<' '<<r.qnodes<<' '<<r.qsearch_calls<<' '<<r.moves_searched<<' '<<r.terminal_hits<<' '<<r.tt_hits<<' '<<r.tt_probes<<' '<<r.cutoffs<<' ';moveout(o,r.best_move);for(auto m:r.pv){o<<' ';moveout(o,m);}return o.str();}
int main(int argc,char**argv){
 int mode=argc>2?atoi(argv[2]):0; int hold=argc>3?atoi(argv[3]):0;
 unsetenv("MTDP_PACK16");unsetenv("JASS_DENSE_REMAP");string err;
 auto rw=scan_eval::load_scan_weights(argv[1],&err);if(!rw||rw->pat.size()!=4251528){cerr<<err;return 2;}
 auto ref=make_unique<scan_eval::ScanEvalNetwork>(move(*rw));
 vector<Sample> samples;unordered_set<ZobristHash> seen;int tested=0,kings=0,oneSide=0,singleCamp=0,bothKingCamp=0;
 for(unsigned seed:(hold?std::array<unsigned,4>{86257u,23167u,97813u,41719u}:std::array<unsigned,4>{51479u,29401u,70177u,93503u})){
  mt19937 rng(seed);int n=0;
  while(n<(mode?2:8)){Position p=Position::start_position();vector<ZobristHash> hist;int len=15+int(rng()%110);bool fail=false;
   for(int j=0;j<len;j++){
    array<float,scan_eval::NUM_EXTRAS> x;scan_eval::compute_extras(p,x);
    mix(p.hash());mix(static_cast<uint64_t>(ref->evaluate(p)));
    for(float a:x){uint32_t u;memcpy(&u,&a,4);mix(u);}
    tested++;auto kb=p.black_kings(),kw=p.white_kings();oneSide+=bool(kb)!=bool(kw);singleCamp+=bool(kb && !(kb&(kb-1)))||bool(kw && !(kw&(kw-1)));bothKingCamp+=bool(kb)&&bool(kw);MoveList ml;generate_legal_moves(p,ml);if(ml.empty()){fail=true;break;}hist.push_back(p.hash());p=p.after(ml[rng()%ml.size()]);}
   if(fail||!p.whites()||!p.blacks()||seen.contains(p.hash()))continue;MoveList ml;generate_legal_moves(p,ml);if(ml.size()<2)continue;bool hasKing=p.white_kings()||p.black_kings();if(hasKing!=(n%2==1))continue;seen.insert(p.hash());samples.push_back({p,hist});n++;if(p.white_kings()||p.black_kings())kings++;}
 }
 cout<<"STATIC "<<tested<<" "<<samples.size()<<" "<<kings<<" "<<digest<<" oneSide="<<oneSide<<" singleCamp="<<singleCamp<<" bothKingCamp="<<bothKingCamp<<endl;
 SearchLimits lim;lim.tt_mb=4;lim.threads=1;lim.max_depth=9;lim.node_limit_mode=NodeLimitMode::Exact;lim.max_nodes=mode?2000:16000;lim.nnue=ref.get();if(mode){lim.max_depth=6;lim.params.qs_forcing_depth=mode==2?1:0;lim.params.qs_promo_depth=2;}
 auto one=[&](Sample const&s){TranspositionTable tt;tt.resize_mb(lim.tt_mb);return search(s.p,lim,tt,s.hist);};
 vector<string> expected;
 uint64_t nodes=0,evals=0;
 for(auto&s:samples){auto r=one(s);auto z=receipt(r);expected.push_back(z);cout<<"ROOT "<<s.p.hash()<<" "<<z<<'\n';nodes+=r.nodes;evals+=r.eval_calls;}
 cout<<"READY "<<nodes<<" "<<evals<<endl;
 mtdp_profile_print();
 if(mode)return 0;
 for(int g;cin>>g;){if(g<0||g>=8)return 0;auto st=chrono::steady_clock::now();auto cst=clock();vector<SearchResult> results;results.reserve(4);for(int idx=g*4;idx<(g+1)*4;idx++)results.push_back(one(samples[idx]));
 double cp=1000.0*(clock()-cst)/CLOCKS_PER_SEC;
 double wall=chrono::duration<double,milli>(chrono::steady_clock::now()-st).count();
 for(int j=0;j<4;j++)if(receipt(results[j])!=expected[g*4+j]){cerr<<"timing differs";return 6;}
 cout<<"TIME "<<g<<" "<<setprecision(10)<<cp<<" "<<wall<<endl;
 }
}
```

## cache_candidate/PLAN.md

```
# Cache of exact raw pattern sums — restricted equality fast path
The CURRICULUM source uses 8 active base-3 men-only patterns, not historical 32. For F(P)=(sum_p mg_p(idx_p), sum_p eg_p(idx_p)) where P=(black_pattern_occupancy,white_pattern_occupancy), equal P implies identical idx and exact integer sums for immutable network. Cache only raw sums, not the phase blend, extras, nonlinear drawish scaling or final evaluation; all those still computed for current position. KING_AWARE_PATTERNS uses actual pat_black/pat_white. Two 64-bit keys compare exactly, no probabilistic hash. Per Searcher and per ply, cache can come from parent or previous same ply even unrelated, as long as exact key matches. No invalidation needed because key equality sufficient. Cache only when identical, else original gather. No eager gather per edge, unlike earlier generic cache/weight-delta attempts. No model or decision change. Experimental header adds methods without model layout changes; for initial proof link same ABI objects; rebuild all TUs if candidate warrants integration. Fixed-node parity on new discovery/holdout and timing comparison vs direct-specialized candidate. No production modification.
```

## cache_candidate/probe.cpp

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
string receipt(SearchResult const&r){ostringstream o;o<<r.score<<' '<<r.depth<<' '<<r.completed_depth<<' '<<r.effective_depth<<' '<<int(r.stop_reason)<<' '<<r.aborted_iteration<<' '<<r.nodes<<' '<<r.eval_calls<<' '<<r.qnodes<<' '<<r.qsearch_calls<<' '<<r.moves_searched<<' '<<r.terminal_hits<<' '<<r.tt_hits<<' '<<r.tt_probes<<' '<<r.cutoffs<<' ';moveout(o,r.best_move);for(auto m:r.pv){o<<' ';moveout(o,m);}return o.str();}
int main(int argc,char**argv){
 int mode=argc>2?atoi(argv[2]):0; int hold=argc>3?atoi(argv[3]):0;
 unsetenv("MTDP_PACK16");unsetenv("JASS_DENSE_REMAP");string err;
 auto rw=scan_eval::load_scan_weights(argv[1],&err);if(!rw||rw->pat.size()!=4251528){cerr<<err;return 2;}
 auto ref=make_unique<scan_eval::ScanEvalNetwork>(move(*rw));
 vector<Sample> samples;unordered_set<ZobristHash> seen;int tested=0,kings=0,oneSide=0,singleCamp=0,bothKingCamp=0;
 for(unsigned seed:(hold?std::array<unsigned,4>{24317u,61813u,70937u,96517u}:std::array<unsigned,4>{18407u,59221u,73847u,96179u})){
  mt19937 rng(seed);int n=0;
  while(n<(mode?2:8)){Position p=Position::start_position();vector<ZobristHash> hist;int len=15+int(rng()%110);bool fail=false;
   for(int j=0;j<len;j++){
    array<float,scan_eval::NUM_EXTRAS> x;scan_eval::compute_extras(p,x);
    mix(p.hash());mix(static_cast<uint64_t>(ref->evaluate(p)));
    for(float a:x){uint32_t u;memcpy(&u,&a,4);mix(u);}
    tested++;auto kb=p.black_kings(),kw=p.white_kings();oneSide+=bool(kb)!=bool(kw);singleCamp+=bool(kb && !(kb&(kb-1)))||bool(kw && !(kw&(kw-1)));bothKingCamp+=bool(kb)&&bool(kw);MoveList ml;generate_legal_moves(p,ml);if(ml.empty()){fail=true;break;}hist.push_back(p.hash());p=p.after(ml[rng()%ml.size()]);}
   if(fail||!p.whites()||!p.blacks()||seen.contains(p.hash()))continue;MoveList ml;generate_legal_moves(p,ml);if(ml.size()<2)continue;bool hasKing=p.white_kings()||p.black_kings();if(hasKing!=(n%2==1))continue;seen.insert(p.hash());samples.push_back({p,hist});n++;if(p.white_kings()||p.black_kings())kings++;}
 }
 cout<<"STATIC "<<tested<<" "<<samples.size()<<" "<<kings<<" "<<digest<<" oneSide="<<oneSide<<" singleCamp="<<singleCamp<<" bothKingCamp="<<bothKingCamp<<endl;
 SearchLimits lim;lim.tt_mb=4;lim.threads=1;lim.max_depth=9;lim.node_limit_mode=NodeLimitMode::Exact;lim.max_nodes=mode?2000:16000;lim.nnue=ref.get();if(mode){lim.max_depth=6;lim.params.qs_forcing_depth=mode==2?1:0;lim.params.qs_promo_depth=2;}
 auto one=[&](Sample const&s){TranspositionTable tt;tt.resize_mb(lim.tt_mb);return search(s.p,lim,tt,s.hist);};
 vector<string> expected;
 uint64_t nodes=0,evals=0;
 for(auto&s:samples){auto r=one(s);auto z=receipt(r);expected.push_back(z);cout<<"ROOT "<<s.p.hash()<<" "<<z<<'\n';nodes+=r.nodes;evals+=r.eval_calls;}
 cout<<"READY "<<nodes<<" "<<evals<<endl;
 if(mode)return 0;
 for(int g;cin>>g;){if(g<0||g>=8)return 0;auto st=chrono::steady_clock::now();auto cst=clock();vector<SearchResult> results;results.reserve(4);for(int idx=g*4;idx<(g+1)*4;idx++)results.push_back(one(samples[idx]));
 double cp=1000.0*(clock()-cst)/CLOCKS_PER_SEC;
 double wall=chrono::duration<double,milli>(chrono::steady_clock::now()-st).count();
 for(int j=0;j<4;j++)if(receipt(results[j])!=expected[g*4+j]){cerr<<"timing differs";return 6;}
 cout<<"TIME "<<g<<" "<<setprecision(10)<<cp<<" "<<wall<<endl;
 }
}
```

## cache_candidate/run_compare.py

```python
import subprocess,statistics as st,json,itertools,sys,pathlib
arms=['ref','cache'];hold=int(sys.argv[1]) if len(sys.argv)>1 else 0;orders=list(itertools.permutations(range(2)));rows=[]
for core in (2,3):
 ps=[subprocess.Popen(['taskset','-c',str(core),'./probe_'+arm,'../../curriculum.pjtw.raw','0',str(hold)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1) for arm in arms]
 try:
  receipts=[]
  for arm,p in zip(arms,ps):
   receipt=[]
   while True:
    l=p.stdout.readline()
    if not l:raise RuntimeError('exit '+str(p.poll()))
    receipt.append(l)
    if l.startswith('READY '):break
   pathlib.Path(f'receipt_{hold}_{core}_{arm}.txt').write_text(''.join(receipt));receipts.append(receipt)
  assert all(r==receipts[0] for r in receipts), 'receipt mismatch'
  print('PARITY:',core,hold,receipts[0][0].strip(),receipts[0][-1].strip(),flush=True)
  for rep in range(6):
   for group in range(8):
    ts=[None]*2;order=orders[(rep+group+core)%len(orders)]
    for i in order:
     p=ps[i];p.stdin.write(f'{group}\n');p.stdin.flush();l=p.stdout.readline().split();assert l[:2]==['TIME',str(group)],l;ts[i]=list(map(float,l[2:]))
    rows.append(dict(core=core,rep=rep,group=group,times=ts))
  pathlib.Path(f'times_{hold}.json').write_text(json.dumps(rows,indent=2))
 finally:
  for p in ps:
   if p.poll() is None:p.stdin.write('-1\n');p.stdin.flush();p.wait(timeout=10)
for core in (0,2,3):
 s=[r for r in rows if not core or r['core']==core]
 for i in (1,):
  rr=[r['times'][i][0]/r['times'][0][0] for r in s];print('core',core,arms[i],'n',len(rr),'total',sum(r['times'][i][0] for r in s)/sum(r['times'][0][0] for r in s),'median',st.median(rr),'wins',sum(x<1 for x in rr),flush=True)
```

## cache_candidate/discovery.log

```
PARITY: 2 0 STATIC 13653 32 16 13129524821830044411 oneSide=1677 singleCamp=1734 bothKingCamp=95 READY 350186 164497
PARITY: 3 0 STATIC 13653 32 16 13129524821830044411 oneSide=1677 singleCamp=1734 bothKingCamp=95 READY 350186 164497
core 0 cache n 96 total 0.7698504096561796 median 0.9869210861871152 wins 50
core 2 cache n 48 total 0.8391110325739155 median 1.0569239335684952 wins 21
core 3 cache n 48 total 0.7187533666794921 median 0.9563593413702394 wins 29
```

## cache_candidate/holdout.log

```
PARITY: 2 1 STATIC 10621 32 16 5474234955339732397 oneSide=1252 singleCamp=1248 bothKingCamp=33 READY 397618 177167
PARITY: 3 1 STATIC 10621 32 16 5474234955339732397 oneSide=1252 singleCamp=1248 bothKingCamp=33 READY 397618 177167
core 0 cache n 96 total 0.93252338219403 median 0.9379477807224734 wins 53
core 2 cache n 48 total 0.8966652535266225 median 0.9331351093057434 wins 27
core 3 cache n 48 total 0.9642504655252322 median 0.9582452746433219 wins 26
```

## deep/probe.cpp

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
string receipt(SearchResult const&r){ostringstream o;o<<r.score<<' '<<r.depth<<' '<<r.completed_depth<<' '<<r.effective_depth<<' '<<int(r.stop_reason)<<' '<<r.aborted_iteration<<' '<<r.nodes<<' '<<r.eval_calls<<' '<<r.qnodes<<' '<<r.qsearch_calls<<' '<<r.moves_searched<<' '<<r.terminal_hits<<' '<<r.tt_hits<<' '<<r.tt_probes<<' '<<r.cutoffs<<' ';moveout(o,r.best_move);for(auto m:r.pv){o<<' ';moveout(o,m);}return o.str();}
int main(int argc,char**argv){
 int mode=argc>2?atoi(argv[2]):0; int hold=argc>3?atoi(argv[3]):0;
 unsetenv("MTDP_PACK16");unsetenv("JASS_DENSE_REMAP");string err;
 auto rw=scan_eval::load_scan_weights(argv[1],&err);if(!rw||rw->pat.size()!=4251528){cerr<<err;return 2;}
 auto ref=make_unique<scan_eval::ScanEvalNetwork>(move(*rw));
 vector<Sample> samples;unordered_set<ZobristHash> seen;int tested=0,kings=0,oneSide=0,singleCamp=0,bothKingCamp=0;
 for(unsigned seed:(hold?std::array<unsigned,4>{24317u,61813u,70937u,96517u}:std::array<unsigned,4>{28909u,63803u,79181u,94781u})){
  mt19937 rng(seed);int n=0;
  while(n<(mode?2:12)){Position p=Position::start_position();vector<ZobristHash> hist;int len=15+int(rng()%110);bool fail=false;
   for(int j=0;j<len;j++){
    array<float,scan_eval::NUM_EXTRAS> x;scan_eval::compute_extras(p,x);
    mix(p.hash());mix(static_cast<uint64_t>(ref->evaluate(p)));
    for(float a:x){uint32_t u;memcpy(&u,&a,4);mix(u);}
    tested++;auto kb=p.black_kings(),kw=p.white_kings();oneSide+=bool(kb)!=bool(kw);singleCamp+=bool(kb && !(kb&(kb-1)))||bool(kw && !(kw&(kw-1)));bothKingCamp+=bool(kb)&&bool(kw);MoveList ml;generate_legal_moves(p,ml);if(ml.empty()){fail=true;break;}hist.push_back(p.hash());p=p.after(ml[rng()%ml.size()]);}
   if(fail||!p.whites()||!p.blacks()||seen.contains(p.hash()))continue;MoveList ml;generate_legal_moves(p,ml);if(ml.size()<2)continue;bool hasKing=p.white_kings()||p.black_kings();if(hasKing!=(n%2==1))continue;seen.insert(p.hash());samples.push_back({p,hist});n++;if(p.white_kings()||p.black_kings())kings++;}
 }
 cout<<"STATIC "<<tested<<" "<<samples.size()<<" "<<kings<<" "<<digest<<" oneSide="<<oneSide<<" singleCamp="<<singleCamp<<" bothKingCamp="<<bothKingCamp<<endl;
 SearchLimits lim;lim.tt_mb=4;lim.threads=1;lim.max_depth=10;lim.node_limit_mode=NodeLimitMode::Exact;lim.max_nodes=mode?2000:32000;lim.nnue=ref.get();if(mode){lim.max_depth=6;lim.params.qs_forcing_depth=mode==2?1:0;lim.params.qs_promo_depth=2;}
 auto one=[&](Sample const&s){TranspositionTable tt;tt.resize_mb(lim.tt_mb);return search(s.p,lim,tt,s.hist);};
 vector<string> expected;
 uint64_t nodes=0,evals=0;
 for(auto&s:samples){auto r=one(s);auto z=receipt(r);expected.push_back(z);cout<<"ROOT "<<s.p.hash()<<" "<<z<<'\n';nodes+=r.nodes;evals+=r.eval_calls;}
 cout<<"READY "<<nodes<<" "<<evals<<endl;
 if(mode)return 0;
 for(int g;cin>>g;){if(g<0||g>=12)return 0;auto st=chrono::steady_clock::now();auto cst=clock();vector<SearchResult> results;results.reserve(4);for(int idx=g*4;idx<(g+1)*4;idx++)results.push_back(one(samples[idx]));
 double cp=1000.0*(clock()-cst)/CLOCKS_PER_SEC;
 double wall=chrono::duration<double,milli>(chrono::steady_clock::now()-st).count();
 for(int j=0;j<4;j++)if(receipt(results[j])!=expected[g*4+j]){cerr<<"timing differs";return 6;}
 cout<<"TIME "<<g<<" "<<setprecision(10)<<cp<<" "<<wall<<endl;
 }
}
```

## deep/run_compare.py

```python
import subprocess,statistics as st,json,itertools,sys,pathlib
arms=['ref','direct','cache'];hold=int(sys.argv[1]) if len(sys.argv)>1 else 0;orders=list(itertools.permutations(range(3)));rows=[]
for core in (2,3):
 ps=[subprocess.Popen(['taskset','-c',str(core),'./probe_'+arm,'../../../curriculum.pjtw.raw','0',str(hold)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1) for arm in arms]
 try:
  receipts=[]
  for arm,p in zip(arms,ps):
   receipt=[]
   while True:
    l=p.stdout.readline()
    if not l:raise RuntimeError('exit '+str(p.poll()))
    receipt.append(l)
    if l.startswith('READY '):break
   pathlib.Path(f'receipt_{hold}_{core}_{arm}.txt').write_text(''.join(receipt));receipts.append(receipt)
  assert all(r==receipts[0] for r in receipts), 'receipt mismatch'
  print('PARITY:',core,hold,receipts[0][0].strip(),receipts[0][-1].strip(),flush=True)
  for rep in range(6):
   for group in range(12):
    ts=[None]*3;order=orders[(rep+group+core)%len(orders)]
    for i in order:
     p=ps[i];p.stdin.write(f'{group}\n');p.stdin.flush();l=p.stdout.readline().split();assert l[:2]==['TIME',str(group)],l;ts[i]=list(map(float,l[2:]))
    rows.append(dict(core=core,rep=rep,group=group,times=ts))
  pathlib.Path(f'times_{hold}.json').write_text(json.dumps(rows,indent=2))
 finally:
  for p in ps:
   if p.poll() is None:p.stdin.write('-1\n');p.stdin.flush();p.wait(timeout=10)
for core in (0,2,3):
 s=[r for r in rows if not core or r['core']==core]
 for i in (1,2):
  rr=[r['times'][i][0]/r['times'][0][0] for r in s];print('core',core,arms[i],'n',len(rr),'total',sum(r['times'][i][0] for r in s)/sum(r['times'][0][0] for r in s),'median',st.median(rr),'wins',sum(x<1 for x in rr),flush=True)
```

## deep/confirmation.log

```
PARITY: 2 0 STATIC 14320 48 24 11124467064590548178 oneSide=1630 singleCamp=1509 bothKingCamp=35 READY 1111895 507252
PARITY: 3 0 STATIC 14320 48 24 11124467064590548178 oneSide=1630 singleCamp=1509 bothKingCamp=35 READY 1111895 507252
core 0 direct n 144 total 0.8116829343789593 median 0.890144878126061 wins 91
core 0 cache n 144 total 0.9696812988087934 median 0.9689850251528603 wins 81
core 2 direct n 72 total 0.8413531995525043 median 0.9083292839525354 wins 43
core 2 cache n 72 total 1.0834095328129063 median 0.9521923491141899 wins 39
core 3 direct n 72 total 0.7862508848098151 median 0.8613554753969148 wins 48
core 3 cache n 72 total 0.8721984462732275 median 0.9701772081402034 wins 42
```

## telemetry.patch

```diff
--- a/src/search.cpp
+++ b/src/search.cpp
@@ -37,6 +37,23 @@
 #include <memory>
 #include <cassert>
 namespace jass {
+// MTDP telemetry only: number of equal pattern indices among legal search
+// neighbors. No cache or evaluation change; no timing claims.
+namespace {
+struct MtdpProfile { uint64_t n=0,parent=0,sibling=0,repeat=0,sameply=0,eligible=0;
+ uint64_t parent_changed=0,sibling_changed=0,sameply_changed=0,best_changed=0,any_best_changed=0;
+ std::array<uint64_t,pattern_jass::NUM_PATTERNS+1> best_hist{};
+};
+thread_local MtdpProfile mtdp_profile;
+}
+extern "C" void mtdp_profile_print() {
+ const auto& p=mtdp_profile;
+ std::cout << "METRIC "<<p.n<<" parent="<<p.parent<<" parent_changed="<<p.parent_changed
+ <<" sibling="<<p.sibling<<" sibling_changed="<<p.sibling_changed<<" repeat="<<p.repeat
+ <<" sameply="<<p.sameply<<" sameply_changed="<<p.sameply_changed<<" eligible="<<p.eligible
+ <<" best_changed="<<p.best_changed<<" any_best_changed="<<p.any_best_changed<<" hist=";
+ for(auto x:p.best_hist)std::cout<<x<<",";std::cout<<std::endl;
+}
 #ifdef L_PROFILE
 thread_local uint64_t l_eligible=0,l_cmp_full=0,l_cmp_done=0,l_order_calls=0;
 #endif
@@ -374,6 +391,30 @@
     // index is side-to-move-independent).
     const scan_eval::ScanEvalNetwork*     scan_nnue{nullptr};
     std::array<scan_eval::ScanAccumulator, MAX_PLY + 2> scan_accs{};
+    struct MtdpSnapshot {
+        std::array<uint32_t,pattern_jass::NUM_PATTERNS> idx{};
+        uint64_t self=0,parent=0; bool valid=false;
+    };
+    mutable std::array<MtdpSnapshot,MAX_PLY+2> mtdp_snapshot{};
+    std::array<uint64_t,MAX_PLY+2> mtdp_generation{};
+    uint64_t mtdp_serial=0;
+    void mtdp_note_eval(std::size_t p) const noexcept {
+        const auto& idx=scan_accs[p].idx;
+        auto& m=mtdp_profile; ++m.n;
+        auto changes=[&](const auto& a){unsigned d=0;for(size_t i=0;i<idx.size();++i)d+=idx[i]!=a[i];return d;};
+        unsigned best=idx.size(),any_best=idx.size(); bool eligible=false;
+        auto& last=mtdp_snapshot[p];
+        if(last.valid){unsigned d=changes(last.idx);++m.sameply;m.sameply_changed+=d;any_best=std::min(any_best,d);
+            if(last.self==mtdp_generation[p]){++m.repeat;eligible=true;best=std::min(best,d);}
+            else if(p>0&&last.parent==mtdp_generation[p-1]){++m.sibling;m.sibling_changed+=d;eligible=true;best=std::min(best,d);}
+        }
+        if(p>0){const auto& par=mtdp_snapshot[p-1];if(par.valid&&par.self==mtdp_generation[p-1]){
+            unsigned d=changes(par.idx);++m.parent;m.parent_changed+=d;eligible=true;best=std::min(best,d);
+        }}
+        m.eligible+=eligible;m.best_changed+=best;m.any_best_changed+=std::min(best,any_best);++m.best_hist[best];
+        last={idx,mtdp_generation[p],p?mtdp_generation[p-1]:0,true};
+    }
+
 
     // Set to true while a Null-Move Pruning probe is in progress, so
     // the recursive negamax doesn't try another null move on top
@@ -407,6 +448,7 @@
                 : accumulators[ply].black;
             s = mlpq_nnue->evaluate_with_accumulator(pos, acc.data.data());
         } else if (scan_nnue) {
+            mtdp_note_eval(static_cast<std::size_t>(ply));
             s = scan_nnue->evaluate_with_idx(
                 pos, scan_accs[static_cast<std::size_t>(ply)].idx.data());
         } else if (t3_f6_nnue) {
@@ -482,6 +524,7 @@
         if (scan_nnue) {
             scan_accs[pi1] = scan_accs[pi];
             scan_accs[pi1].apply_move(pos_before, pos_after);
+            mtdp_generation[pi1]=++mtdp_serial;
         }
     }
 
@@ -494,7 +537,7 @@
         const std::size_t pi1 = pi + 1;
         if (pi1 >= accumulators.size()) return;
         if (mlpq_nnue) accumulators[pi1] = accumulators[pi];
-        if (scan_nnue) scan_accs[pi1]    = scan_accs[pi];
+        if (scan_nnue) {scan_accs[pi1] = scan_accs[pi];mtdp_generation[pi1]=++mtdp_serial;}
     }
 
     // Returns true if `h` repeats an ancestor on the current search path. A
```

## cache_eval.patch

```diff
--- a/src/scan_eval.cpp
+++ b/src/scan_eval.cpp
@@ -584,8 +584,24 @@
     return evaluate_with_idx(pos, idx.data());
 }
 
-int ScanEvalNetwork::evaluate_with_idx(const Position& pos,
-                                       const std::uint32_t* idx) const noexcept {
+int ScanEvalNetwork::evaluate_with_idx(const Position& pos,const uint32_t* idx) const noexcept {
+    return evaluate_impl(pos,idx,nullptr,nullptr);
+}
+int ScanEvalNetwork::evaluate_with_cache(const Position& pos,const uint32_t* idx,
+                                         PatternSumCache& current,const PatternSumCache* parent) const noexcept {
+    return evaluate_impl(pos,idx,&current,parent);
+}
+int ScanEvalNetwork::evaluate_impl(const Position& pos,const uint32_t* idx,
+                                    PatternSumCache* current,const PatternSumCache* parent) const noexcept {
+    int64_t smg=0,seg=0;
+    uint64_t black=0,white=0;
+    const PatternSumCache* hit=nullptr;
+    if(current){
+        black=pat_black(pos);white=pat_white(pos);
+        if(current->valid&&current->black==black&&current->white==white)hit=current;
+        else if(parent&&parent->valid&&parent->black==black&&parent->white==white)hit=parent;
+    }
+    if(hit){smg=hit->mg;seg=hit->eg;}else{
     static constexpr auto offsets = pattern_jass::pattern_offsets();
     // The 32 gather columns depend only on `idx` (no memory latency), so compute
     // them ALL first, then software-prefetch the weight lines a few patterns ahead
@@ -605,7 +621,7 @@
         cols[i] = offsets[i] + r;
     }
     constexpr std::size_t PF = 4;   // prefetch distance (patterns ahead)
-    std::int64_t smg = 0, seg = 0;
+
     if (!w_.remap8.empty()) {
         // B2 V1 palette path : uint8 remap (~17 MB, L3-friendly) → compact pat.
         // Two prefetched passes ; byte-identical (pat[remap8[col]] == old pat[col]).
@@ -665,6 +681,8 @@
             seg += pw.eg;
         }
     }
+    }
+    if(current)*current={black,white,smg,seg,true};
     double pat_mg = static_cast<double>(smg), pat_eg = static_cast<double>(seg);
 
     double ext_mg=0.0,ext_eg=0.0;
```

## cache_header.patch

```diff
--- a/src/scan_eval.hpp
+++ b/src/scan_eval.hpp
@@ -287,6 +287,14 @@
 // eval ; used by load (env JASS_DENSE_REMAP=1) and the --eval-selfcheck harness.
 void compact_scan_weights(ScanWeights& w);
 
+// Raw pattern sums, keyed by complete pattern occupancy. Per-search cache;
+// only valid for a single immutable ScanEvalNetwork.
+struct PatternSumCache {
+    uint64_t black=0,white=0;
+    int64_t mg=0,eg=0;
+    bool valid=false;
+};
+
 class ScanEvalNetwork : public INetwork {
 public:
     explicit ScanEvalNetwork(ScanWeights w);
@@ -300,12 +308,17 @@
     int evaluate_with_idx(const Position& pos,
                           const std::uint32_t* idx) const noexcept;
 
+    int evaluate_with_cache(const Position& pos, const uint32_t* idx,
+                            PatternSumCache& current, const PatternSumCache* parent) const noexcept;
+
     std::uint32_t scale() const noexcept { return w_.scale; }
     std::size_t   count() const noexcept {
         return 2 * ((w_.mtdp_pat16.empty()?w_.pat.size():w_.mtdp_pat16.size()) + NUM_EXTRAS);
     }
 
 private:
+    int evaluate_impl(const Position& pos,const uint32_t* idx,
+                      PatternSumCache* current,const PatternSumCache* parent) const noexcept;
     ScanWeights w_;
 };
```

## cache_search.patch

```diff
--- a/src/search.cpp
+++ b/src/search.cpp
@@ -374,6 +374,7 @@
     // index is side-to-move-independent).
     const scan_eval::ScanEvalNetwork*     scan_nnue{nullptr};
     std::array<scan_eval::ScanAccumulator, MAX_PLY + 2> scan_accs{};
+    mutable std::array<scan_eval::PatternSumCache, MAX_PLY + 2> pattern_sums{};
 
     // Set to true while a Null-Move Pruning probe is in progress, so
     // the recursive negamax doesn't try another null move on top
@@ -407,8 +408,8 @@
                 : accumulators[ply].black;
             s = mlpq_nnue->evaluate_with_accumulator(pos, acc.data.data());
         } else if (scan_nnue) {
-            s = scan_nnue->evaluate_with_idx(
-                pos, scan_accs[static_cast<std::size_t>(ply)].idx.data());
+            const auto pi=static_cast<std::size_t>(ply);
+            s = scan_nnue->evaluate_with_cache(pos,scan_accs[pi].idx.data(),pattern_sums[pi],pi?&pattern_sums[pi-1]:nullptr);
         } else if (t3_f6_nnue) {
             s = t3_f6_nnue->base_network()->evaluate(pos);
         } else if (nnue) {
```

## leaf_profile.log

```
READY 340895 156948
METRIC 156948 parent=86187 parent_changed=184230 sibling=52440 sibling_changed=169207 repeat=3158 sameply=156525 sameply_changed=683644 eligible=95009 best_changed=693382 any_best_changed=516427 hist=15107,14075,37294,12008,11704,2725,1975,76,61984,
READY 373895 165525
METRIC 165525 parent=79986 parent_changed=156414 sibling=52352 sibling_changed=144872 repeat=2934 sameply=165104 sameply_changed=667923 eligible=92054 best_changed=760852 any_best_changed=529074 hist=22395,11037,32944,11787,10089,2545,1144,51,73533,
```
