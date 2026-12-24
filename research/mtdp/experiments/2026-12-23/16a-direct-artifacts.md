# RC1 diagonal specialization artifacts

Reference RC1 source merge 730282cb640621997754420673feb91ac6d492ca. Same flags and weights as chapter [16](16-direct-diagonal-rc1.md). Apply patch against RC1 scan_eval.cpp. Reproducible test source, scripts, logs.

## PLAN.md

```
# Direct directional specialization on RC1
Reference exact portable RC1 post-merge 730282cb640621997754420673feb91ac6d492ca. Inspect x86-64-v3 object: original mobility and compute_extras contain indirect call *%r12 for shift invocation inside loops. Specialize each of the four shifts at compile time. The frontier recurrence F_1=S(K)&E and F_(i+1)=S(F_i)&E is unchanged for each S, so by induction all frontiers match, direction-count sums and union unchanged (even for multiple kings and repeated reach). Empty kings return zero, exactly. No changed learned feature, no weights. This is different from earlier ray-mask K2 or singleton reuse: no table lookup or change in algorithm; eliminate indirect dispatch only.
Predefined new discovery seeds 51479,29401,70177,93503; holdout 86257,23167,97813,41719. Exact h9/cap16k 32 roots per lot and 6x8 balanced timing pairs per core 2/3. Require all receipts equal; report native timings separately by core and lot. Only retain favorable reproducible candidate on independent data, do not change production. Verify machine code eliminates indirect shift calls; check standard vs exact feature configuration separately if promising.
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
arms=['ref','direct'];hold=int(sys.argv[1]) if len(sys.argv)>1 else 0;orders=list(itertools.permutations(range(2)));rows=[]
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

## discovery.log

```
PARITY: 2 0 STATIC 13384 32 16 10805895578180164869 oneSide=1840 singleCamp=1820 bothKingCamp=52 READY 340895 156948
PARITY: 3 0 STATIC 13384 32 16 10805895578180164869 oneSide=1840 singleCamp=1820 bothKingCamp=52 READY 340895 156948
core 0 direct n 96 total 0.973125176507373 median 0.9195067422645682 wins 58
core 2 direct n 48 total 0.9838363887148519 median 0.9195067422645682 wins 31
core 3 direct n 48 total 0.9608379634955976 median 0.9211721164059211 wins 27
```

## holdout.log

```
PARITY: 2 1 STATIC 9122 32 16 6104848175881052612 oneSide=968 singleCamp=953 bothKingCamp=27 READY 373895 165525
PARITY: 3 1 STATIC 9122 32 16 6104848175881052612 oneSide=968 singleCamp=953 bothKingCamp=27 READY 373895 165525
core 0 direct n 96 total 0.8956089150872942 median 0.8916509390192887 wins 59
core 2 direct n 48 total 0.803460938102932 median 0.8499258411983124 wins 34
core 3 direct n 48 total 0.9761969456288492 median 0.966025849898047 wins 25
```

## direct.patch

```diff
--- a/src/scan_eval.cpp
+++ b/src/scan_eval.cpp
@@ -89,34 +89,33 @@
     return (((even & NOT_COL_LAST) << 6) | (odd << 5)) & FULL_BB;
 }
 
-using ShiftFn = Bitboard (*)(Bitboard) noexcept;
-constexpr std::array<ShiftFn, 4> ALL_SHIFTS = {
-    shift_nw, shift_ne, shift_sw, shift_se};
-
-// King slide mobility : empties reachable by sliding from `kings` through
-// empty squares, summed over all 4 diagonals (counts each reachable empty
-// square once per direction it is reached from).
-int king_slide_mobility(Bitboard kings, Bitboard empty) noexcept {
+// Fixed directional operations: the function pointer is a template parameter,
+// never loaded or indirectly called inside the frontier loop. Integer sums
+// and bitwise union preserve the exact previous directional multiplicities.
+template<Bitboard (*Shift)(Bitboard) noexcept>
+int slide_count(Bitboard kings, Bitboard empty) noexcept {
     int count = 0;
-    for (const ShiftFn shift : ALL_SHIFTS) {
-        Bitboard frontier = shift(kings) & empty;
-        while (frontier) {
-            count += popcount(frontier);
-            frontier = shift(frontier) & empty;
-        }
-    }
+    for (Bitboard frontier = Shift(kings) & empty; frontier; frontier = Shift(frontier) & empty)
+        count += popcount(frontier);
     return count;
 }
-
-// Set (not count) of empty squares a king can slide to (union over 4 diagonals).
-Bitboard king_reach(Bitboard kings, Bitboard empty) noexcept {
+template<Bitboard (*Shift)(Bitboard) noexcept>
+Bitboard slide_set(Bitboard kings, Bitboard empty) noexcept {
     Bitboard reach = 0;
-    for (const ShiftFn shift : ALL_SHIFTS) {
-        Bitboard frontier = shift(kings) & empty;
-        while (frontier) { reach |= frontier; frontier = shift(frontier) & empty; }
-    }
+    for (Bitboard frontier = Shift(kings) & empty; frontier; frontier = Shift(frontier) & empty)
+        reach |= frontier;
     return reach;
 }
+int king_slide_mobility(Bitboard kings, Bitboard empty) noexcept {
+    if (!kings) return 0;
+    return slide_count<shift_nw>(kings,empty) + slide_count<shift_ne>(kings,empty)
+         + slide_count<shift_sw>(kings,empty) + slide_count<shift_se>(kings,empty);
+}
+Bitboard king_reach(Bitboard kings, Bitboard empty) noexcept {
+    if (!kings) return 0;
+    return slide_set<shift_nw>(kings,empty) | slide_set<shift_ne>(kings,empty)
+         | slide_set<shift_sw>(kings,empty) | slide_set<shift_se>(kings,empty);
+}
 
 // Squares attacked by `men` = squares x where an enemy man could capture a king
 // on x : a man sits diagonally adjacent on one side (x+d) and the square beyond
```
