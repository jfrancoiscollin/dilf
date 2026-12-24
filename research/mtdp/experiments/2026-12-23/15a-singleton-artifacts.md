# RC1 singleton mobility reproducible artifacts

Reference: Jass merge `730282cb640621997754420673feb91ac6d492ca`; compile flags documented in [15](15-singleton-mobility-rc1.md). Exact CURRICULUM weights not included. Candidate patches apply separately to RC1 `src/scan_eval.cpp`, do not stack. Probe compiled with same engine source/object ABI and portable flag. Source and logs:

## PLAN.md

```
# Singleton king mobility identity on RC1
Reference: validated post-merge RC1 source (merge 730282cb640621997754420673feb91ac6d492ca), portable compiled objects, original six eval flags, unchanged CURRICULUM.

For exactly one king k of a color, its four open diagonal rays are pairwise disjoint (distinct points on rays only intersect at k, not reachable). Thus directional slide count equals |R(k)|, which equals |R\A|+|R∩A| where A is the opponent-man attacked-square bitboard. This is valid for both exact per-king and standard union feature definitions when exactly one king. With multiple kings this equality is NOT imposed: the source algorithm retains directional multiplicities. Empty camp has no reachable squares so its opposing attack mask is unnecessary. The numerical count is an integer <= playable squares, exactly representable in float. No learned weight/feature change. Contrast prior K2: tested ray-first rewrite for all kings and fused broader loops, rejected timing; this candidate uses original reach and restricts reuse to singleton, with separately measured attack-gate-only arm.

Discovery and independent holdout seeds in probe.cpp. 32 roots each (16 kingless,16 with kings; exact node cap16000,h9), plus h6 tactical variants. Require identical preamble including static scores/extras and full search receipt. Test core2/3 only, serial balanced interleave ref/gate/single, no reserved tournament cores. Report total CPU and per-core median; retain only if independent holdout reproducibly faster, not simply on synthetic microkernel. No change to production. Exact flag check first; no mixing with pinned tournament results.
```

## probe.cpp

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
 for(unsigned seed:(hold?std::array<unsigned,4>{73461u,93869u,19273u,54697u}:std::array<unsigned,4>{52301u,17659u,61493u,82981u})){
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

## run_compare.py

```python
import subprocess,statistics as st,json,itertools,sys,pathlib
arms=['ref','gate','single'];hold=int(sys.argv[1]) if len(sys.argv)>1 else 0;orders=list(itertools.permutations(range(3)));rows=[]
for core in (2,3):
 ps=[subprocess.Popen(['taskset','-c',str(core),'./probe_'+arm,'../curriculum.pjtw.raw','0',str(hold)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1) for arm in arms]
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

## actual_prevalence.py

```python
import json,collections,pathlib
root=pathlib.Path('..');
def parse(fen):
 trait,*s=fen.split(':');b={}
 for side in s:
  for v in side[1:].split(','):
   if not v:continue
   k=v.startswith('K');sq=int(v[1:] if k else v);assert sq not in b and 1<=sq<=50;b[sq]=(side[0],k)
 return trait,b
for name in ['elo_400','elo_confirm_400']:
 p=root/name;pool=json.loads((p/'openings.json').read_text()); counts=collections.defaultdict(collections.Counter);n_game=0
 for f in p.glob('games_*.jsonl'):
  for line in f.open():
   g=json.loads(line);n_game+=1;trait,b=parse(pool[g['id']]['state'].split()[-1]);
   for m in g['moves']:
    w=sum(c=='W' and k for c,k in b.values());z=sum(c=='B' and k for c,k in b.values());phase='early' if len(b)>24 else 'mid' if len(b)>12 else 'end'
    for key in ('all',phase):
     co=counts[key];co['positions']+=1;co['anyking']+=bool(w or z);co['one_side_only']+=bool(w)!=bool(z);co['single_camp']+=w==1 or z==1;co['multi_3_plus']+=max(w,z)>=3;co['single_camps']+=(w==1)+(z==1)
    f0,t,nc,prom,mask=map(int,m[1].split());assert b[f0][0]==trait;caps=[sq for sq in range(1,51) if mask>>(sq-1)&1];assert len(caps)==nc and all(sq in b and b[sq][0]!=trait for sq in caps);assert f0==t or t not in b;c,k=b.pop(f0)
    for sq in caps:del b[sq]
    b[t]=(c,k or bool(prom));trait='B' if trait=='W' else 'W'
   assert (trait,b)==parse(g['final_state'].split()[-1])
 print(name,'games',n_game)
 for k,c in counts.items():print(k,dict(c),'single%',round(100*c['single_camp']/c['positions'],2),'3plus%',round(100*c['multi_3_plus']/c['positions'],2))
```

## actual_prevalence.log

```
elo_400 games 400
all {'positions': 63085, 'anyking': 23009, 'one_side_only': 4614, 'single_camp': 22615, 'multi_3_plus': 946, 'single_camps': 32505} single% 35.85 3plus% 1.5
early {'positions': 19286, 'anyking': 61, 'one_side_only': 61, 'single_camp': 61, 'multi_3_plus': 0, 'single_camps': 61} single% 0.32 3plus% 0.0
mid {'positions': 16245, 'anyking': 921, 'one_side_only': 763, 'single_camp': 891, 'multi_3_plus': 0, 'single_camps': 1032} single% 5.48 3plus% 0.0
end {'positions': 27554, 'anyking': 22027, 'one_side_only': 3790, 'single_camp': 21663, 'multi_3_plus': 946, 'single_camps': 31412} single% 78.62 3plus% 3.43
elo_confirm_400 games 366
all {'positions': 54632, 'anyking': 18104, 'one_side_only': 4186, 'single_camp': 17770, 'multi_3_plus': 611, 'single_camps': 24724} single% 32.53 3plus% 1.12
early {'positions': 18089, 'anyking': 49, 'one_side_only': 42, 'single_camp': 49, 'multi_3_plus': 0, 'single_camps': 56} single% 0.27 3plus% 0.0
mid {'positions': 14553, 'anyking': 866, 'one_side_only': 778, 'single_camp': 866, 'multi_3_plus': 0, 'single_camps': 954} single% 5.95 3plus% 0.0
end {'positions': 21990, 'anyking': 17189, 'one_side_only': 3366, 'single_camp': 16855, 'multi_3_plus': 611, 'single_camps': 23714} single% 76.65 3plus% 2.78
```

## discovery.log

```
PARITY: 2 0 STATIC 10895 32 16 2292534330601364813 oneSide=1442 singleCamp=1424 bothKingCamp=59 READY 339865 155203
PARITY: 3 0 STATIC 10895 32 16 2292534330601364813 oneSide=1442 singleCamp=1424 bothKingCamp=59 READY 339865 155203
core 0 gate n 96 total 0.937394155745845 median 0.9365036622744067 wins 56
core 0 single n 96 total 0.9616987269096438 median 0.9847861918174841 wins 50
core 2 gate n 48 total 0.9914966259253435 median 0.9187668375332344 wins 30
core 2 single n 48 total 0.9877952515875638 median 0.9898407090684583 wins 25
core 3 gate n 48 total 0.9001658768426544 median 0.9707421402483174 wins 26
core 3 single n 48 total 0.9437415302069735 median 0.9761778231545297 wins 25
```

## holdout.log

```
PARITY: 2 1 STATIC 9671 32 16 11808802409298995920 oneSide=1016 singleCamp=1041 bothKingCamp=52 READY 362579 166464
PARITY: 3 1 STATIC 9671 32 16 11808802409298995920 oneSide=1016 singleCamp=1041 bothKingCamp=52 READY 362579 166464
core 0 gate n 96 total 1.0297343225804998 median 0.988379994504406 wins 48
core 0 single n 96 total 1.0526217411694845 median 1.017413212541734 wins 47
core 2 gate n 48 total 1.235542780550054 median 1.0156975211545598 wins 23
core 2 single n 48 total 1.0664920675061114 median 0.9968356574385124 wins 24
core 3 gate n 48 total 0.9538038792572556 median 0.9653455093136778 wins 25
core 3 single n 48 total 1.0475044586332443 median 1.034887164632364 wins 23
```

## gate.patch

```diff
--- a/src/scan_eval.cpp
+++ b/src/scan_eval.cpp
@@ -379,8 +379,8 @@
     // the block AND its two man_attacks() sweeps (≈16 shifts) — BYTE-IDENTICAL.
     if (pos.black_kings() | pos.white_kings()) {
         const Bitboard empty_km = pos.empties();
-        const Bitboard watt = man_attacks(pos.white_men(), empty_km);  // squares attacked by WHITE men
-        const Bitboard batt = man_attacks(pos.black_men(), empty_km);  // squares attacked by BLACK men
+        const Bitboard watt = pos.black_kings() ? man_attacks(pos.white_men(), empty_km) : 0;  // squares attacked by WHITE men
+        const Bitboard batt = pos.white_kings() ? man_attacks(pos.black_men(), empty_km) : 0;  // squares attacked by BLACK men
 #ifdef JASS_SCAN_EXACT_EVAL
         // Scan 3.1 iterates over kings and counts every reachable square for
         // every king.  The normal Jass feature intentionally uses a union,
```

## single.patch

```diff
--- a/src/scan_eval.cpp
+++ b/src/scan_eval.cpp
@@ -334,8 +334,21 @@
 
     out[EXTRA_BLACK_MEN] = static_cast<float>(popcount(pos.black_men()));
     out[EXTRA_WHITE_MEN] = static_cast<float>(popcount(pos.white_men()));
+#ifdef JASS_KING_MOBILITY
+    const Bitboard bk = pos.black_kings(), wk = pos.white_kings();
+    const bool single_bk = bk && !(bk & (bk - 1));
+    const bool single_wk = wk && !(wk & (wk - 1));
+    const Bitboard empty = pos.empties();
+    out[EXTRA_BLACK_MOB] = static_cast<float>(
+        single_bk ? popcount(shift_sw(pos.black_men()) & empty) + popcount(shift_se(pos.black_men()) & empty)
+                  : mobility(pos, Color::Black));
+    out[EXTRA_WHITE_MOB] = static_cast<float>(
+        single_wk ? popcount(shift_nw(pos.white_men()) & empty) + popcount(shift_ne(pos.white_men()) & empty)
+                  : mobility(pos, Color::White));
+#else
     out[EXTRA_BLACK_MOB] = static_cast<float>(mobility(pos, Color::Black));
     out[EXTRA_WHITE_MOB] = static_cast<float>(mobility(pos, Color::White));
+#endif
     out[EXTRA_BLACK_BAL] = lr_balance(pos.black_men());
     out[EXTRA_WHITE_BAL] = lr_balance(pos.white_men());
 
@@ -379,8 +392,8 @@
     // the block AND its two man_attacks() sweeps (≈16 shifts) — BYTE-IDENTICAL.
     if (pos.black_kings() | pos.white_kings()) {
         const Bitboard empty_km = pos.empties();
-        const Bitboard watt = man_attacks(pos.white_men(), empty_km);  // squares attacked by WHITE men
-        const Bitboard batt = man_attacks(pos.black_men(), empty_km);  // squares attacked by BLACK men
+        const Bitboard watt = pos.black_kings() ? man_attacks(pos.white_men(), empty_km) : 0;  // squares attacked by WHITE men
+        const Bitboard batt = pos.white_kings() ? man_attacks(pos.black_men(), empty_km) : 0;  // squares attacked by BLACK men
 #ifdef JASS_SCAN_EXACT_EVAL
         // Scan 3.1 iterates over kings and counts every reachable square for
         // every king.  The normal Jass feature intentionally uses a union,
@@ -412,6 +425,8 @@
         out[EXTRA_BK_DENIED]  = static_cast<float>(popcount(bkr & watt));
         out[EXTRA_WK_DENIED]  = static_cast<float>(popcount(wkr & batt));
 #endif
+        if (single_bk) out[EXTRA_BLACK_MOB] += out[EXTRA_BK_SAFEMOB] + out[EXTRA_BK_DENIED];
+        if (single_wk) out[EXTRA_WHITE_MOB] += out[EXTRA_WK_SAFEMOB] + out[EXTRA_WK_DENIED];
     }
 #endif
```
