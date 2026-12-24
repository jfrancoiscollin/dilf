# Parallel-prefix and cumulative test artifacts

The prefix patch applies to the direct-specialized experimental scan_eval.cpp, not independently to unmodified RC1. Reference [chapter 16](16-direct-diagonal-rc1.md) and [chapter 17](17-parallel-prefix-king-rays.md). No weights included.

## king_prefix_rc1/PLAN.md

```
# Parallel-prefix king rays, relative to direct-specialized candidate (not promoted)
For direction S, E is empty, K subset of occupied squares (K∩E=∅). Every source and destination on a fixed diagonal line has a unique distance. If two distinct source kings can reach the same square in SAME direction, nearer source would lie on farther source's ray and block it: contradiction. Thus frontiers F_i=S(F_{i-1})∩E (F0=K) are pairwise disjoint per direction and sum popcount(F_i) = popcount(union F_i) even for multiple kings (do NOT union across directions for mobility). Set reach still unions all directions as before.
Let P_d be targets with last d squares empty along ray; P_1=E; P_2d=P_d∩S^d(P_d). Let G initially K. After d=1,2,4,8 updates G |= S^d(G)∩P_d, G exactly sources + reachable up to 2d−1 by induction; max legal ray length9 <15 so G∩E gives full reach. Even jumps use precomputed source-valid board mask, offset 5DR*D+DC*D/2, preserving square parity without wrap; compare to repeated one-square shift exhaustively. Exact integer cardinality. This is additive mathematical optimization relative to direct-specialized candidate, unlike prior K2 first blocker lookup.
Test exhaustive jump parity and randomized occupancy with independent ray oracle, then full engine compare exact static/search receipts on new seeds discovery 38231,69857,81673,45989; holdout 87121,26459,58787,93463. No integration; if performance fails retain mathematical proof. Compute on cores2/3 only. CURRICULUM same. Report both lot/core, no synthetic gain advertised as engine improvement.
```

## king_prefix_rc1/geometry_test.cpp

```cpp
#include "scan_eval_prefix.cpp"
#include <random>
#include <iostream>
using namespace jass;using namespace jass::scan_eval;
int sq_at(int r,int c){if(r<0||r>=10||c<0||c>=10||(r+c)%2==0)return 0;return r*5+c/2+1;}
Bitboard oracle_dir(Bitboard kings,Bitboard empty,int dr,int dc,int &total){Bitboard out=0;total=0;while(kings){Square s=pop_lsb(kings);int r=row_of(s),c=col_of(s);for(int d=1;d<=9;++d){int q=sq_at(r+d*dr,c+d*dc);if(!q||!(empty&square_bb(static_cast<Square>(q))))break;out|=square_bb(static_cast<Square>(q));++total;}}return out;}
template<int DR,int DC,int D> void check_jump(){for(int s=1;s<=50;++s){int q=sq_at(row_of(static_cast<Square>(s))+DR*D,col_of(static_cast<Square>(s))+DC*D);Bitboard want=q?square_bb(static_cast<Square>(q)):0; if(jump<DR,DC,D>(square_bb(static_cast<Square>(s)))!=want)throw 1;}}
template<int DR,int DC> void check_jumps(){check_jump<DR,DC,2>();check_jump<DR,DC,4>();check_jump<DR,DC,8>();}
void check(Bitboard kings,Bitboard empty){if(kings&empty)throw 2;int c[4];Bitboard a[4]={oracle_dir(kings,empty,-1,-1,c[0]),oracle_dir(kings,empty,-1,1,c[1]),oracle_dir(kings,empty,1,-1,c[2]),oracle_dir(kings,empty,1,1,c[3])};Bitboard b[4]={prefix_reach<jass::scan_eval::shift_nw,-1,-1>(kings,empty),prefix_reach<jass::scan_eval::shift_ne,-1,1>(kings,empty),prefix_reach<jass::scan_eval::shift_sw,1,-1>(kings,empty),prefix_reach<jass::scan_eval::shift_se,1,1>(kings,empty)};int sum=0;Bitboard r=0;for(int d=0;d<4;++d){if(a[d]!=b[d]||popcount(a[d])!=c[d])throw 3;sum+=c[d];r|=a[d];}if(king_slide_mobility(kings,empty)!=sum||king_reach(kings,empty)!=r)throw 4;}
int main(){check_jumps<-1,-1>();check_jumps<-1,1>();check_jumps<1,-1>();check_jumps<1,1>();int n=0;for(int a=1;a<=50;++a)for(int b=1;b<=50;++b){auto k=square_bb(static_cast<Square>(a)),other=square_bb(static_cast<Square>(b));check(k,FULL_BB&~(k|other));check(k|other,FULL_BB&~(k|other));n+=2;}std::mt19937_64 rng(20261224);for(int i=0;i<40000;++i){Bitboard k=0,occ=0;int prob=1+i%90;for(int s=1;s<=50;++s)if(rng()%100<static_cast<unsigned>(prob)){auto bit=square_bb(static_cast<Square>(s));occ|=bit;if(rng()%3==0)k|=bit;}check(k,FULL_BB&~occ);++n;}std::cout<<"600 jump tests, "<<n<<" board tests exact; 4 directional sets/counts plus aggregate each.\n";}
```

## king_prefix_rc1/geometry.log

```
600 jump tests, 45000 board tests exact; 4 directional sets/counts plus aggregate each.
```

## king_prefix_rc1/probe.cpp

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
 for(unsigned seed:(hold?std::array<unsigned,4>{87121u,26459u,58787u,93463u}:std::array<unsigned,4>{38231u,69857u,81673u,45989u})){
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

## king_prefix_rc1/run_compare.py

```python
import subprocess,statistics as st,json,itertools,sys,pathlib
arms=['ref','prefix'];hold=int(sys.argv[1]) if len(sys.argv)>1 else 0;orders=list(itertools.permutations(range(2)));rows=[]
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

## king_prefix_rc1/discovery.log

```
PARITY: 2 0 STATIC 11501 32 16 4395602522170637740 oneSide=1169 singleCamp=1213 bothKingCamp=87 READY 375551 171949
PARITY: 3 0 STATIC 11501 32 16 4395602522170637740 oneSide=1169 singleCamp=1213 bothKingCamp=87 READY 375551 171949
core 0 prefix n 96 total 0.9667435462868723 median 1.0184118591737068 wins 46
core 2 prefix n 48 total 1.049545438365429 median 1.0720647058765909 wins 20
core 3 prefix n 48 total 0.8739980479278372 median 0.9834798590462299 wins 26
```

## king_prefix_rc1/holdout.log

```
PARITY: 2 1 STATIC 10290 32 16 1183800563605706578 oneSide=1024 singleCamp=1035 bothKingCamp=56 READY 335264 155447
PARITY: 3 1 STATIC 10290 32 16 1183800563605706578 oneSide=1024 singleCamp=1035 bothKingCamp=56 READY 335264 155447
core 0 prefix n 96 total 0.9018988392011498 median 0.9445626942409211 wins 54
core 2 prefix n 48 total 0.9414887521215617 median 0.9459282448470692 wins 28
core 3 prefix n 48 total 0.8625564254198306 median 0.9317414880641026 wins 26
```

## king_cumulative_confirm_rc1/PLAN.md

```
# Independent cumulative confirmation after RC1
Compare three exact arms RC1 (production source), direct specialization only and prefix (on top of direct candidate). Distinct fresh roots 13291,71437,38459,92717: 48 roots, 24 kingless/24 with kings, h10 cap32000. Secondary holdout available but do not assume before result. 6 permutations ×12 groups ×2 cores, exactly same saved CURRICULUM and receipt. Primary metric total CPU and per-core median; report incremental prefix vs direct as well as cumulative vs RC1, do not add percentages from earlier tests. Check depth-completion histogram. Candidate can be retained for later if robust across lots; no production modification. Bounded same CPU on cores2/3 only, tournament 4/5 untouched.
```

## king_cumulative_confirm_rc1/probe.cpp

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
 for(unsigned seed:(hold?std::array<unsigned,4>{58193u,70697u,18301u,84389u}:std::array<unsigned,4>{13291u,71437u,38459u,92717u})){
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

## king_cumulative_confirm_rc1/run_compare.py

```python
import subprocess,statistics as st,json,itertools,sys,pathlib
arms=['ref','direct','prefix'];hold=int(sys.argv[1]) if len(sys.argv)>1 else 0;orders=list(itertools.permutations(range(3)));rows=[]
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

## king_cumulative_confirm_rc1/confirmation.log

```
PARITY: 2 0 STATIC 19655 48 24 4280220035444166467 oneSide=2129 singleCamp=2052 bothKingCamp=34 READY 922813 425345
PARITY: 3 0 STATIC 19655 48 24 4280220035444166467 oneSide=2129 singleCamp=2052 bothKingCamp=34 READY 922813 425345
core 0 direct n 144 total 0.8987536841394104 median 0.942308271161101 wins 79
core 0 prefix n 144 total 1.0545142847491407 median 0.9609468865099047 wins 82
core 2 direct n 72 total 0.8554123718872615 median 0.9535473554184328 wins 38
core 2 prefix n 72 total 1.1846765822874452 median 0.9858945267493677 wins 40
core 3 direct n 72 total 0.9422445013830857 median 0.942308271161101 wins 41
core 3 prefix n 72 total 0.923902994963502 median 0.9387142057881495 wins 42
```

## prefix.patch

```diff
--- a/src/scan_eval.cpp
+++ b/src/scan_eval.cpp
@@ -89,32 +89,48 @@
     return (((even & NOT_COL_LAST) << 6) | (odd << 5)) & FULL_BB;
 }
 
-// Fixed directional operations: the function pointer is a template parameter,
-// never loaded or indirectly called inside the frontier loop. Integer sums
-// and bitwise union preserve the exact previous directional multiplicities.
-template<Bitboard (*Shift)(Bitboard) noexcept>
-int slide_count(Bitboard kings, Bitboard empty) noexcept {
-    int count = 0;
-    for (Bitboard frontier = Shift(kings) & empty; frontier; frontier = Shift(frontier) & empty)
-        count += popcount(frontier);
-    return count;
-}
-template<Bitboard (*Shift)(Bitboard) noexcept>
-Bitboard slide_set(Bitboard kings, Bitboard empty) noexcept {
-    Bitboard reach = 0;
-    for (Bitboard frontier = Shift(kings) & empty; frontier; frontier = Shift(frontier) & empty)
-        reach |= frontier;
-    return reach;
-}
-int king_slide_mobility(Bitboard kings, Bitboard empty) noexcept {
-    if (!kings) return 0;
-    return slide_count<shift_nw>(kings,empty) + slide_count<shift_ne>(kings,empty)
-         + slide_count<shift_sw>(kings,empty) + slide_count<shift_se>(kings,empty);
-}
-Bitboard king_reach(Bitboard kings, Bitboard empty) noexcept {
-    if (!kings) return 0;
-    return slide_set<shift_nw>(kings,empty) | slide_set<shift_ne>(kings,empty)
-         | slide_set<shift_sw>(kings,empty) | slide_set<shift_se>(kings,empty);
+// Four directional parallel-prefix sweeps. For even stride D the source
+// parity is unchanged; offset is D*5*DR + D/2*DC in the 50-bit layout.
+template<int DR, int DC, int D>
+constexpr Bitboard jump_mask() noexcept {
+    Bitboard mask=0;
+    for(int s=1;s<=50;++s){
+        const int r=row_of(static_cast<Square>(s))+DR*D;
+        const int c=col_of(static_cast<Square>(s))+DC*D;
+        if(r>=0&&r<10&&c>=0&&c<10)mask|=Bitboard{1}<<(s-1);
+    }
+    return mask;
+}
+template<int DR,int DC,int D>
+inline Bitboard jump(Bitboard b) noexcept {
+    static_assert(D==2||D==4||D==8);
+    constexpr int offset=D*5*DR+(D/2)*DC;
+    b &= jump_mask<DR,DC,D>();
+    if constexpr(offset<0)return b>>(-offset);
+    else return b<<offset;
+}
+template<Bitboard(*Shift)(Bitboard) noexcept,int DR,int DC>
+inline Bitboard prefix_reach(Bitboard kings,Bitboard empty) noexcept {
+    Bitboard g=kings|(Shift(kings)&empty);
+    Bitboard p=empty&Shift(empty);
+    g|=jump<DR,DC,2>(g)&p;
+    p&=jump<DR,DC,2>(p);
+    g|=jump<DR,DC,4>(g)&p;
+    p&=jump<DR,DC,4>(p);
+    g|=jump<DR,DC,8>(g)&p;
+    return g&empty;
+}
+int king_slide_mobility(Bitboard kings,Bitboard empty) noexcept {
+    if(!kings)return 0;
+    return popcount(prefix_reach<shift_nw,-1,-1>(kings,empty))
+         + popcount(prefix_reach<shift_ne,-1,1>(kings,empty))
+         + popcount(prefix_reach<shift_sw,1,-1>(kings,empty))
+         + popcount(prefix_reach<shift_se,1,1>(kings,empty));
+}
+Bitboard king_reach(Bitboard kings,Bitboard empty) noexcept {
+    if(!kings)return 0;
+    return prefix_reach<shift_nw,-1,-1>(kings,empty)|prefix_reach<shift_ne,-1,1>(kings,empty)
+         | prefix_reach<shift_sw,1,-1>(kings,empty)|prefix_reach<shift_se,1,1>(kings,empty);
 }
 
 // Squares attacked by `men` = squares x where an enemy man could capture a king
```
