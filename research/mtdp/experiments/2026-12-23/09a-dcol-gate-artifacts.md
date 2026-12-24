# D_COL/GATE — artefacts expérimentaux du 24 décembre

Ces fichiers sont reproduits pour rendre la recherche vérifiable. Les binaires et les poids ne sont pas inclus. Le témoin est ALL+D_K (source épinglée et patch cumulé dans l'archive). Les reçus des bras D_K et D_COL sont strictement identiques par cœur. Le pilote exécuté est le mode h8/cap8 000 ; les modes h6 existent dans le code mais ne sont pas des résultats mesurés. GATE est un prototype non compilé, non testé, et n'est pas intégré au moteur.

## dcol/distance.hpp

```cpp
#pragma once
#include "src/board.hpp"
#include "src/bitboard.hpp"
#include <array>
namespace jass::distance {
constexpr int delta(int a,int b){return a>b?a-b:b-a;}
struct Tables {
 std::array<std::array<Bitboard,10>,51> balls{};
 std::array<std::array<uint8_t,51>,51> dist{};
 constexpr Tables(){
  for(int s=1;s<=50;s++)for(int t=1;t<=50;t++){
   int r=delta(row_of(s),row_of(t)),c=delta(col_of(s),col_of(t)),d=r>c?r:c;
   dist[s][t]=d;
   for(int k=d;k<10;k++)balls[s][k]|=square_bb(t);
  }
 }
};
inline constexpr Tables tab{};
inline int ref(Square s,Bitboard b){int best=9;while(b){Square t=pop_lsb(b);int r=delta(row_of(s),row_of(t)),c=delta(col_of(s),col_of(t));int d=r>c?r:c;if(d<best)best=d;}return best;}
inline int linear(Square s,Bitboard b){for(int d=0;d<9;d++)if(tab.balls[s][d]&b)return d;return 9;}
inline int binary(Square s,Bitboard b){int lo=0,hi=9;while(lo<hi){int d=(lo+hi)/2;if(tab.balls[s][d]&b)hi=d;else lo=d+1;}return lo;}
inline int hybrid(Square s,Bitboard b){if(!b)return 9; if(!(b&(b-1)))return tab.dist[s][pop_lsb(b)];if(tab.balls[s][1]&b)return (tab.balls[s][0]&b)?0:1; if(tab.balls[s][2]&b)return 2;int lo=3,hi=9;while(lo<hi){int d=(lo+hi)/2;if(tab.balls[s][d]&b)hi=d;else lo=d+1;}return lo;}
}
namespace jass::distance {
inline int total_ref(Bitboard kings,Bitboard targets){int sum=0;while(kings){sum+=9-hybrid(pop_lsb(kings),targets);}return sum;}
inline int collective(Bitboard kings,Bitboard targets){
 if(!targets||!kings)return 0;
 int sum=0;
 for(int d=0;d<9&&kings;++d){
  Bitboard hit=kings&targets;
  sum+=(9-d)*popcount(hit); kings^=hit;
  if(kings)targets|=reach_all_dirs(targets);
 }
 return sum;
}
inline int adaptive(Bitboard kings,Bitboard targets){return popcount(kings)>=3&&popcount(targets)>=2?collective(kings,targets):total_ref(kings,targets);}
}
```

## dcol/bench_collective.cpp

```cpp
#include "distance.hpp"
#include "src/position.hpp"
#include "src/movegen.hpp"
#include <iostream>
#include <random>
#include <vector>
#include <ctime>
#include <map>
using namespace jass; using namespace std;
struct Sample{Bitboard k,b;};
int main(){
 mt19937 rng(573819);
 // exact distance balls
 for(int s=1;s<=50;s++){Bitboard b=square_bb(s);for(int d=0;d<10;d++){if(b!=distance::tab.balls[s][d])return 1;b|=reach_all_dirs(b);}}
 for(int kind=0;kind<2;kind++){
 vector<Sample> a;Position p=Position::start_position();int j=0;
 while(a.size()<20000){
 if(kind==0){
 for(auto c:{Color::White,Color::Black}){
 Bitboard k=c==Color::White?p.white_kings():p.black_kings(), b=c==Color::White?p.blacks():p.whites();if(k)a.push_back({k,b});}
 MoveList ml;generate_legal_moves(p,ml);if(ml.empty()||++j>=220){p=Position::start_position();j=0;}else p=p.after(ml[rng()%ml.size()]);
 }else{Bitboard k=0,b=0;int nk=1+rng()%8,nt=rng()%21;while(popcount(k)<nk)k|=square_bb(1+rng()%50);while(popcount(b)<nt)b|=square_bb(1+rng()%50)&~k;a.push_back({k,b});}
 }
 map<int,vector<Sample>> groups;
 for(auto [k,b]:a){int r=0;for(Bitboard m=k;m;)r+=9-distance::ref(pop_lsb(m),b);if(r!=distance::collective(k,b)||r!=distance::adaptive(k,b)||r!=distance::total_ref(k,b))return 2;groups[0].push_back({k,b});if(popcount(b)>=2)groups[popcount(k)].push_back({k,b});}
 using Fn=int(*)(Bitboard,Bitboard); Fn f[]={distance::total_ref,distance::collective,distance::adaptive};
 cout<<"CHECK "<<kind<<" "<<a.size()<<endl;
 for(auto& [n,arr]:groups){
 if(arr.size()<50)continue;
 cout<<"GROUP "<<kind<<" "<<n<<" "<<arr.size()<<endl;
 for(int rep=0;rep<6;rep++){
 double t[3];uint64_t check[3];for(int idx=0;idx<3;idx++){int z=(rep+idx)%3;auto st=clock();uint64_t sum=0;for(int r=0;r<40;r++)for(auto [k,b]:arr)sum+=f[z](k,b);t[z]=1000.0*(clock()-st)/CLOCKS_PER_SEC;check[z]=sum;}
 for(auto x:check)if(x!=check[0])return 3;
 cout<<"TIME "<<kind<<" "<<n<<" "<<rep;for(auto x:t)cout<<' '<<x;cout<<endl;}
 }
 }
}
```

## dcol/probe_packed.cpp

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
 int mode=argc>2?atoi(argv[2]):0;
 unsetenv("MTDP_PACK16");unsetenv("JASS_DENSE_REMAP");string err;
 auto rw=scan_eval::load_scan_weights(argv[1],&err);if(!rw||rw->pat.size()!=0||rw->mtdp_pat16.size()!=4251528){cerr<<err;return 2;}
 auto ref=make_unique<scan_eval::ScanEvalNetwork>(move(*rw));
 vector<Sample> samples;unordered_set<ZobristHash> seen;int tested=0,kings=0;
 for(unsigned seed:{29311u,60817u,81673u,95723u}){
  mt19937 rng(seed);int n=0;
  while(n<(mode?2:4)){Position p=Position::start_position();vector<ZobristHash> hist;int len=30+int(rng()%170);bool fail=false;
   for(int j=0;j<len;j++){
    array<float,scan_eval::NUM_EXTRAS> x;scan_eval::compute_extras(p,x);
    mix(p.hash());mix(static_cast<uint64_t>(ref->evaluate(p)));
    for(float a:x){uint32_t u;memcpy(&u,&a,4);mix(u);}
    tested++;MoveList ml;generate_legal_moves(p,ml);if(ml.empty()){fail=true;break;}hist.push_back(p.hash());p=p.after(ml[rng()%ml.size()]);}
   if(fail||!p.whites()||!p.blacks()||seen.contains(p.hash()))continue;MoveList ml;generate_legal_moves(p,ml);if(ml.size()<2)continue;bool hasKing=p.white_kings()||p.black_kings();if(n%4==0&&hasKing)continue;if(n%4==1&&!hasKing)continue;if(n%4>=2&&!hasKing)continue;seen.insert(p.hash());samples.push_back({p,hist});n++;if(p.white_kings()||p.black_kings())kings++;}
 }
 cout<<"STATIC "<<tested<<" "<<samples.size()<<" "<<kings<<" "<<digest<<endl;
 SearchLimits lim;lim.tt_mb=4;lim.threads=1;lim.max_depth=8;lim.node_limit_mode=NodeLimitMode::Exact;lim.max_nodes=mode?2000:8000;lim.nnue=ref.get();if(mode){lim.max_depth=6;lim.params.qs_forcing_depth=mode==2?1:0;lim.params.qs_promo_depth=2;}
 auto one=[&](Sample const&s){TranspositionTable tt;tt.resize_mb(lim.tt_mb);return search(s.p,lim,tt,s.hist);};
 vector<string> expected;
 uint64_t nodes=0,evals=0;
 for(auto&s:samples){auto r=one(s);auto z=receipt(r);expected.push_back(z);cout<<"ROOT "<<s.p.hash()<<" "<<z<<'\n';nodes+=r.nodes;evals+=r.eval_calls;}
 cout<<"READY "<<nodes<<" "<<evals<<endl;
 if(mode)return 0;
 for(int g;cin>>g;){if(g<0||g>=4)return 0;auto st=chrono::steady_clock::now();auto cst=clock();vector<SearchResult> results;results.reserve(4);for(int idx=g*4;idx<(g+1)*4;idx++)results.push_back(one(samples[idx]));
 double cp=1000.0*(clock()-cst)/CLOCKS_PER_SEC;
 double wall=chrono::duration<double,milli>(chrono::steady_clock::now()-st).count();
 for(int j=0;j<4;j++)if(receipt(results[j])!=expected[g*4+j]){cerr<<"timing differs";return 6;}
 cout<<"TIME "<<g<<" "<<setprecision(10)<<cp<<" "<<wall<<endl;
 }
}
```

## dcol/run_compare.py

```python
import subprocess,statistics as st,json
from pathlib import Path
rows=[]
for core in [4,5]:
 ps=[subprocess.Popen(['taskset','-c',str(core),'./probe_'+arm,'../curriculum.pjtw.raw'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1) for arm in ['dk','col']]
 try:
  receipts=[]
  for arm,p in zip(['dk','col'],ps):
   r=[]
   while True:
    l=p.stdout.readline()
    if not l:raise RuntimeError('exit '+str(p.poll()))
    r.append(l)
    if l.startswith('READY '):break
   receipts.append(r);Path(f'receipts_{arm}_{core}.txt').write_text(''.join(r))
  assert receipts[0]==receipts[1]
  print('PARITY',core,receipts[0][0].strip(),receipts[0][-1].strip(),flush=True)
  for rep in range(4):
   for g in range(4):
    ts=[None,None]
    for i in [(core+rep+g)%2,1-(core+rep+g)%2]:
     p=ps[i];p.stdin.write(f'{g}\n');p.stdin.flush()
     l=p.stdout.readline().split();assert l[:2]==['TIME',str(g)],l
     ts[i]=list(map(float,l[2:]))
    rows.append(dict(core=core,rep=rep,g=g,times=ts));print(rows[-1],flush=True)
  Path('times.json').write_text(json.dumps(rows,indent=2))
 finally:
  for p in ps:
   try:p.stdin.write('-1\n');p.stdin.flush();p.wait(timeout=5)
   except Exception:p.kill()
for c in [0,4,5]:
 r=[x for x in rows if not c or x['core']==c];tot=sum(x['times'][1][0] for x in r)/sum(x['times'][0][0] for x in r);rat=[x['times'][1][0]/x['times'][0][0] for x in r]
 print(c,'total',tot,'median',st.median(rat),'wins',sum(x<1 for x in rat),len(rat),flush=True)
```

## dcol/bench_4.log

```text
CHECK 0 20000
GROUP 0 0 20000
TIME 0 0 0 10.979 26.489 12.413
TIME 0 0 1 11.744 27.913 13.78
TIME 0 0 2 13.848 25.313 14.067
TIME 0 0 3 14.504 21.429 9.606
TIME 0 0 4 10.978 25.512 15.408
TIME 0 0 5 8.305 21.45 14.807
GROUP 0 1 15427
TIME 0 1 0 8.829 19.939 11.832
TIME 0 1 1 9.519 17.827 11.048
TIME 0 1 2 9.142 14.904 9.217
TIME 0 1 3 12.716 17.11 10.77
TIME 0 1 4 9.264 17.656 10.701
TIME 0 1 5 10.942 12.095 10.684
GROUP 0 2 506
TIME 0 2 0 0.265 0.37 0.499
TIME 0 2 1 0.191 0.325 0.185
TIME 0 2 2 0.437 0.281 0.364
TIME 0 2 3 0.32 0.297 0.185
TIME 0 2 4 0.191 0.441 0.235
TIME 0 2 5 0.169 1.117 0.261
CHECK 1 20000
GROUP 1 0 20000
TIME 1 0 0 63.896 27.432 29.323
TIME 1 0 1 61.093 25.186 25.325
TIME 1 0 2 60.3 26.099 26.827
TIME 1 0 3 62.964 27.158 27.683
TIME 1 0 4 90.092 24.638 42.004
TIME 1 0 5 61.587 26.693 34.942
GROUP 1 1 2305
TIME 1 1 0 0.93 0.742 1.891
TIME 1 1 1 0.552 0.662 0.66
TIME 1 1 2 1.652 0.924 0.658
TIME 1 1 3 0.408 0.636 1.692
TIME 1 1 4 0.919 0.76 0.73
TIME 1 1 5 0.438 0.829 2.047
GROUP 1 2 2236
TIME 1 2 0 1.587 0.921 0.989
TIME 1 2 1 1.17 0.861 0.704
TIME 1 2 2 1.999 1.535 1.184
TIME 1 2 3 0.76 0.953 1.839
TIME 1 2 4 1.318 0.954 0.719
TIME 1 2 5 1.961 1.935 2.525
GROUP 1 3 2248
TIME 1 3 0 3.58 1 1.168
TIME 1 3 1 3.035 0.871 1.565
TIME 1 3 2 1.358 0.849 0.895
TIME 1 3 3 2.34 1.381 1.041
TIME 1 3 4 1.735 1.567 2.908
TIME 1 3 5 2.1 2.551 1.006
GROUP 1 4 2275
TIME 1 4 0 3.771 1.487 1.307
TIME 1 4 1 3.749 2.51 1.191
TIME 1 4 2 3.991 1.127 2.03
TIME 1 4 3 4.654 1.045 2.091
TIME 1 4 4 3.678 1.206 1.129
TIME 1 4 5 2.878 0.933 0.973
GROUP 1 5 2231
TIME 1 5 0 6.236 0.949 1.138
TIME 1 5 1 3.7 1.018 1.109
TIME 1 5 2 5.942 1.35 1.452
TIME 1 5 3 4.06 3.064 2.2
TIME 1 5 4 5.371 1.011 1.413
TIME 1 5 5 5.249 0.993 1.166
GROUP 1 6 2178
TIME 1 6 0 6.895 1.078 1.048
TIME 1 6 1 8.231 0.922 1.749
TIME 1 6 2 6.293 2.205 1.853
TIME 1 6 3 6.993 1.378 1.513
TIME 1 6 4 4.471 3.318 1.167
TIME 1 6 5 4.397 1.277 0.969
GROUP 1 7 2300
TIME 1 7 0 8.028 1.081 1.061
TIME 1 7 1 8.194 1.892 1.132
TIME 1 7 2 10.073 1.492 1.51
TIME 1 7 3 7.737 2.021 2.178
TIME 1 7 4 8.323 1.908 2.015
TIME 1 7 5 9.903 3.313 1.359
GROUP 1 8 2335
TIME 1 8 0 11.672 2.133 1.857
TIME 1 8 1 10.737 1.591 2.029
TIME 1 8 2 10.287 1.642 1.566
TIME 1 8 3 12.496 1.648 2.348
TIME 1 8 4 10.232 1.722 1.837
TIME 1 8 5 10.007 1.102 1.24
```

## dcol/bench_5.log

```text
CHECK 0 20000
GROUP 0 0 20000
TIME 0 0 0 12.447 25.961 14.115
TIME 0 0 1 11.897 27.224 18.8
TIME 0 0 2 13.104 29.306 23.893
TIME 0 0 3 14.84 27.665 13.42
TIME 0 0 4 15.761 26.356 13.87
TIME 0 0 5 13.68 24.211 15.332
GROUP 0 1 15427
TIME 0 1 0 10.554 16.279 11.775
TIME 0 1 1 9.027 18.35 12.164
TIME 0 1 2 9.889 16.325 11.836
TIME 0 1 3 9.393 13.782 12.015
TIME 0 1 4 10.119 16.837 10.435
TIME 0 1 5 9.683 15.981 8.894
GROUP 0 2 506
TIME 0 2 0 0.214 0.83 0.228
TIME 0 2 1 0.204 0.448 0.182
TIME 0 2 2 0.195 0.296 0.253
TIME 0 2 3 0.175 0.636 0.186
TIME 0 2 4 0.17 0.309 0.353
TIME 0 2 5 0.173 2.642 0.181
CHECK 1 20000
GROUP 1 0 20000
TIME 1 0 0 65.47 27.729 28.401
TIME 1 0 1 57.429 31.03 28.888
TIME 1 0 2 62.084 31.115 27.706
TIME 1 0 3 56.664 28.024 25.812
TIME 1 0 4 62.007 24.875 29.387
TIME 1 0 5 58.862 25.729 30.448
GROUP 1 1 2305
TIME 1 1 0 0.513 0.897 0.636
TIME 1 1 1 0.665 0.884 0.85
TIME 1 1 2 0.503 1.473 0.614
TIME 1 1 3 0.72 0.633 0.638
TIME 1 1 4 0.679 0.616 0.648
TIME 1 1 5 0.577 0.723 0.794
GROUP 1 2 2236
TIME 1 2 0 1.214 1.392 0.93
TIME 1 2 1 0.686 3.047 0.782
TIME 1 2 2 0.804 0.773 0.818
TIME 1 2 3 0.549 0.928 0.816
TIME 1 2 4 1.621 0.83 0.731
TIME 1 2 5 1.618 0.971 0.814
GROUP 1 3 2248
TIME 1 3 0 4.066 1.177 1.146
TIME 1 3 1 2.449 1.221 1.322
TIME 1 3 2 2.335 3.82 1.887
TIME 1 3 3 4.08 1.142 1.032
TIME 1 3 4 3.171 0.958 1.118
TIME 1 3 5 1.678 1.213 1.976
GROUP 1 4 2275
TIME 1 4 0 3.691 1.06 2.506
TIME 1 4 1 2.975 0.959 1.802
TIME 1 4 2 5.476 0.955 1.453
TIME 1 4 3 2.973 1.351 2.423
TIME 1 4 4 4.788 1.133 1.008
TIME 1 4 5 3.662 1.106 1.612
GROUP 1 5 2231
TIME 1 5 0 5.423 1.453 2.835
TIME 1 5 1 5.589 1.777 1.177
TIME 1 5 2 6.253 1.038 1.631
TIME 1 5 3 3.219 1.453 1.994
TIME 1 5 4 6.165 1.168 1.404
TIME 1 5 5 5.026 2.729 2.964
GROUP 1 6 2178
TIME 1 6 0 6.413 1.061 2.291
TIME 1 6 1 7.458 0.999 0.986
TIME 1 6 2 6.091 0.951 1.733
TIME 1 6 3 5.291 1.009 1.139
TIME 1 6 4 7.475 2.513 1.019
TIME 1 6 5 5.115 1.207 2.145
GROUP 1 7 2300
TIME 1 7 0 7.768 1.121 1.33
TIME 1 7 1 7.89 1.021 2.419
TIME 1 7 2 7.509 1.776 1.074
TIME 1 7 3 10.214 1.598 2.098
TIME 1 7 4 8.812 1.792 1.391
TIME 1 7 5 5.397 2.096 3.309
GROUP 1 8 2335
TIME 1 8 0 11.721 1.553 1.202
TIME 1 8 1 9.805 1.224 1.143
TIME 1 8 2 9.626 2.85 1.94
TIME 1 8 3 8.821 2.414 1.261
TIME 1 8 4 11.718 1.839 3.128
TIME 1 8 5 11.957 2.317 1.571
```

## dcol/receipts_col_4.txt

```text
STATIC 17656 16 12 7135723225065957993
ROOT 18319676207067167208 -86 7 7 8 1 1 8000 3995 4233 4233 3566 0 962 3766 1019 49,43,0,0,0 49,43,0,0,0 15,20,0,0,0 43,38,0,0,0 11,16,0,0,0 41,37,0,0,0 1,7,0,0,0 46,41,0,0,0
ROOT 5500950403527025158 -29996 8 8 8 0 0 449 88 93 93 338 195 134 356 69 10,15,0,0,0 10,15,0,0,0 25,20,0,0,0 15,24,1,0,524288 30,19,1,0,8388608
ROOT 4222082339361049908 -718 6 6 7 1 1 8000 3694 4310 4310 3525 0 822 3690 1035 47,42,0,0,0 47,42,0,0,0 10,14,0,0,0 46,41,0,0,0 50,17,0,0,0 45,40,0,0,0 13,19,0,0,0
ROOT 16615796705085432892 -1331 8 8 8 0 0 2447 1178 1075 1075 1251 8 389 1372 343 42,37,0,0,0 42,37,0,0,0 41,32,1,0,68719476736 50,44,0,0,0 2,8,0,0,0 44,40,0,0,0 12,17,0,0,0 40,35,0,0,0 17,39,0,0,0
ROOT 3754480440568166075 -657 8 8 8 0 0 5524 2763 2342 2342 2932 0 1090 3182 832 49,43,0,0,0 49,43,0,0,0 38,49,1,1,4398046511104 50,44,0,0,0 49,40,1,0,8796093022208 35,44,1,0,549755813888 20,24,0,0,0 44,39,0,0,0 32,38,0,0,0
ROOT 4129343289645080976 464 8 8 8 0 0 5276 2521 2749 2749 2305 0 726 2527 679 34,29,0,0,0 34,29,0,0,0 12,18,0,0,0 4,11,2,0,196608 6,17,1,0,1024 40,34,0,0,0 1,7,0,0,0 43,38,0,0,0 7,11,0,0,0
ROOT 6393838765685656787 -15 8 8 8 0 0 4245 2040 2271 2271 1841 58 577 1956 477 11,7,0,0,0 11,7,0,0,0 30,34,0,0,0 7,2,0,1,0 10,4,0,0,0 17,11,0,0,0 34,39,0,0,0 2,30,0,0,0 39,44,0,0,0
ROOT 2242928289670715280 -118 8 8 8 0 0 3120 1516 1293 1293 1569 0 478 1827 446 40,34,0,0,0 40,34,0,0,0 10,14,0,0,0 42,37,0,0,0 47,40,2,0,146028888064 45,34,1,0,549755813888 11,17,0,0,0 49,43,0,0,0 6,11,0,0,0
ROOT 15205576177417127223 -842 8 8 8 0 0 6458 2961 3456 3456 2795 0 817 3002 873 14,20,0,0,0 14,20,0,0,0 32,27,0,0,0 20,24,0,0,0 29,20,1,0,8388608 15,24,1,0,524288 40,34,0,0,0 24,29,0,0,0 28,22,0,0,0
ROOT 17577653550540881574 184 7 7 8 1 1 8000 4040 3707 3707 4022 0 1221 4293 1188 42,38,0,0,0 42,38,0,0,0 21,26,0,0,0 39,33,0,0,0 9,13,0,0,0 44,39,0,0,0 4,9,0,0,0 46,41,0,0,0
ROOT 13008661017724675408 878 7 7 8 1 1 8000 4083 3526 3526 4235 4 1069 4474 1194 2,8,0,0,0 2,8,0,0,0 42,37,0,0,0 16,49,0,0,0 37,31,0,0,0 10,15,0,0,0 39,34,0,0,0 49,35,0,0,0
ROOT 9561426861320242350 -5 8 8 8 0 0 3822 2022 1959 1959 1680 0 580 1863 456 19,13,0,0,0 19,13,0,0,0 26,31,0,0,0 13,8,0,0,0 31,22,0,0,0 8,2,0,1,0 22,50,1,1,8796093022208 2,16,0,0,0 21,26,0,0,0
ROOT 3354397731684377815 507 6 6 7 1 1 8000 3438 4977 4977 2833 0 673 3023 798 14,19,0,0,0 14,19,0,0,0 38,32,0,0,0 1,7,0,0,0 45,40,0,0,0 23,29,0,0,0 50,45,0,0,0
ROOT 5112965499569034129 -29996 8 8 8 0 0 505 120 126 126 362 160 167 379 94 33,29,0,0,0 33,29,0,0,0 19,23,0,0,0 29,24,0,0,0 20,29,1,0,8388608
ROOT 12336437941554966480 -159 8 8 8 0 0 2000 931 721 721 1181 123 430 1279 339 19,24,0,0,0 19,24,0,0,0 7,2,0,0,0 24,29,0,0,0 2,24,0,0,0 29,34,0,0,0 24,15,1,0,524288 34,40,0,0,0 15,33,0,0,0
ROOT 15276487919822447053 -835 8 8 8 0 0 7512 3602 4199 4199 3061 181 886 3313 915 33,28,0,0,0 33,28,0,0,0 8,13,0,0,0 36,31,0,0,0 10,15,0,0,0 31,26,0,0,0 12,18,0,0,0 26,21,0,0,0 16,27,1,0,1048576
READY 81358 38992
```

## dcol/receipts_col_5.txt

```text
STATIC 17656 16 12 7135723225065957993
ROOT 18319676207067167208 -86 7 7 8 1 1 8000 3995 4233 4233 3566 0 962 3766 1019 49,43,0,0,0 49,43,0,0,0 15,20,0,0,0 43,38,0,0,0 11,16,0,0,0 41,37,0,0,0 1,7,0,0,0 46,41,0,0,0
ROOT 5500950403527025158 -29996 8 8 8 0 0 449 88 93 93 338 195 134 356 69 10,15,0,0,0 10,15,0,0,0 25,20,0,0,0 15,24,1,0,524288 30,19,1,0,8388608
ROOT 4222082339361049908 -718 6 6 7 1 1 8000 3694 4310 4310 3525 0 822 3690 1035 47,42,0,0,0 47,42,0,0,0 10,14,0,0,0 46,41,0,0,0 50,17,0,0,0 45,40,0,0,0 13,19,0,0,0
ROOT 16615796705085432892 -1331 8 8 8 0 0 2447 1178 1075 1075 1251 8 389 1372 343 42,37,0,0,0 42,37,0,0,0 41,32,1,0,68719476736 50,44,0,0,0 2,8,0,0,0 44,40,0,0,0 12,17,0,0,0 40,35,0,0,0 17,39,0,0,0
ROOT 3754480440568166075 -657 8 8 8 0 0 5524 2763 2342 2342 2932 0 1090 3182 832 49,43,0,0,0 49,43,0,0,0 38,49,1,1,4398046511104 50,44,0,0,0 49,40,1,0,8796093022208 35,44,1,0,549755813888 20,24,0,0,0 44,39,0,0,0 32,38,0,0,0
ROOT 4129343289645080976 464 8 8 8 0 0 5276 2521 2749 2749 2305 0 726 2527 679 34,29,0,0,0 34,29,0,0,0 12,18,0,0,0 4,11,2,0,196608 6,17,1,0,1024 40,34,0,0,0 1,7,0,0,0 43,38,0,0,0 7,11,0,0,0
ROOT 6393838765685656787 -15 8 8 8 0 0 4245 2040 2271 2271 1841 58 577 1956 477 11,7,0,0,0 11,7,0,0,0 30,34,0,0,0 7,2,0,1,0 10,4,0,0,0 17,11,0,0,0 34,39,0,0,0 2,30,0,0,0 39,44,0,0,0
ROOT 2242928289670715280 -118 8 8 8 0 0 3120 1516 1293 1293 1569 0 478 1827 446 40,34,0,0,0 40,34,0,0,0 10,14,0,0,0 42,37,0,0,0 47,40,2,0,146028888064 45,34,1,0,549755813888 11,17,0,0,0 49,43,0,0,0 6,11,0,0,0
ROOT 15205576177417127223 -842 8 8 8 0 0 6458 2961 3456 3456 2795 0 817 3002 873 14,20,0,0,0 14,20,0,0,0 32,27,0,0,0 20,24,0,0,0 29,20,1,0,8388608 15,24,1,0,524288 40,34,0,0,0 24,29,0,0,0 28,22,0,0,0
ROOT 17577653550540881574 184 7 7 8 1 1 8000 4040 3707 3707 4022 0 1221 4293 1188 42,38,0,0,0 42,38,0,0,0 21,26,0,0,0 39,33,0,0,0 9,13,0,0,0 44,39,0,0,0 4,9,0,0,0 46,41,0,0,0
ROOT 13008661017724675408 878 7 7 8 1 1 8000 4083 3526 3526 4235 4 1069 4474 1194 2,8,0,0,0 2,8,0,0,0 42,37,0,0,0 16,49,0,0,0 37,31,0,0,0 10,15,0,0,0 39,34,0,0,0 49,35,0,0,0
ROOT 9561426861320242350 -5 8 8 8 0 0 3822 2022 1959 1959 1680 0 580 1863 456 19,13,0,0,0 19,13,0,0,0 26,31,0,0,0 13,8,0,0,0 31,22,0,0,0 8,2,0,1,0 22,50,1,1,8796093022208 2,16,0,0,0 21,26,0,0,0
ROOT 3354397731684377815 507 6 6 7 1 1 8000 3438 4977 4977 2833 0 673 3023 798 14,19,0,0,0 14,19,0,0,0 38,32,0,0,0 1,7,0,0,0 45,40,0,0,0 23,29,0,0,0 50,45,0,0,0
ROOT 5112965499569034129 -29996 8 8 8 0 0 505 120 126 126 362 160 167 379 94 33,29,0,0,0 33,29,0,0,0 19,23,0,0,0 29,24,0,0,0 20,29,1,0,8388608
ROOT 12336437941554966480 -159 8 8 8 0 0 2000 931 721 721 1181 123 430 1279 339 19,24,0,0,0 19,24,0,0,0 7,2,0,0,0 24,29,0,0,0 2,24,0,0,0 29,34,0,0,0 24,15,1,0,524288 34,40,0,0,0 15,33,0,0,0
ROOT 15276487919822447053 -835 8 8 8 0 0 7512 3602 4199 4199 3061 181 886 3313 915 33,28,0,0,0 33,28,0,0,0 8,13,0,0,0 36,31,0,0,0 10,15,0,0,0 31,26,0,0,0 12,18,0,0,0 26,21,0,0,0 16,27,1,0,1048576
READY 81358 38992
```

## dcol/run_compare.log

```text
PARITY 4 STATIC 17656 16 12 7135723225065957993 READY 81358 38992
{'core': 4, 'rep': 0, 'g': 0, 'times': [[33.754, 33.78195], [29.26, 29.266976]]}
{'core': 4, 'rep': 0, 'g': 1, 'times': [[32.859, 32.862285], [37.62, 37.623832]]}
{'core': 4, 'rep': 0, 'g': 2, 'times': [[25.775, 25.779629], [34.99, 34.994162]]}
{'core': 4, 'rep': 0, 'g': 3, 'times': [[24.701, 24.703432], [16.801, 16.805048]]}
{'core': 4, 'rep': 1, 'g': 0, 'times': [[28.325, 28.3285], [26.0, 26.003164]]}
{'core': 4, 'rep': 1, 'g': 1, 'times': [[19.675, 19.677932], [25.788, 25.791475]]}
{'core': 4, 'rep': 1, 'g': 2, 'times': [[24.233, 24.237703], [22.693, 22.694734]]}
{'core': 4, 'rep': 1, 'g': 3, 'times': [[16.494, 16.496068], [22.466, 22.468731]]}
{'core': 4, 'rep': 2, 'g': 0, 'times': [[26.973, 26.975934], [24.69, 24.693013]]}
{'core': 4, 'rep': 2, 'g': 1, 'times': [[18.896, 18.989357], [20.316, 20.318342]]}
{'core': 4, 'rep': 2, 'g': 2, 'times': [[22.245, 22.247943], [25.65, 25.652113]]}
{'core': 4, 'rep': 2, 'g': 3, 'times': [[22.753, 22.755269], [17.488, 17.507512]]}
{'core': 4, 'rep': 3, 'g': 0, 'times': [[39.469, 39.472291], [39.877, 39.879796]]}
{'core': 4, 'rep': 3, 'g': 1, 'times': [[23.809, 23.811442], [28.451, 28.453999]]}
{'core': 4, 'rep': 3, 'g': 2, 'times': [[25.06, 25.062014], [26.938, 26.940527]]}
{'core': 4, 'rep': 3, 'g': 3, 'times': [[12.784, 12.786043], [20.489, 20.491879]]}
PARITY 5 STATIC 17656 16 12 7135723225065957993 READY 81358 38992
{'core': 5, 'rep': 0, 'g': 0, 'times': [[22.589, 22.596818], [20.61, 20.657893]]}
{'core': 5, 'rep': 0, 'g': 1, 'times': [[15.535, 15.537565], [36.505, 36.509515]]}
{'core': 5, 'rep': 0, 'g': 2, 'times': [[32.334, 32.354312], [24.287, 24.289297]]}
{'core': 5, 'rep': 0, 'g': 3, 'times': [[15.443, 15.445398], [21.93, 21.966879]]}
{'core': 5, 'rep': 1, 'g': 0, 'times': [[21.896, 21.911031], [26.855, 26.856663]]}
{'core': 5, 'rep': 1, 'g': 1, 'times': [[35.328, 35.331858], [24.224, 24.225861]]}
{'core': 5, 'rep': 1, 'g': 2, 'times': [[29.154, 29.160042], [32.79, 32.793559]]}
{'core': 5, 'rep': 1, 'g': 3, 'times': [[28.456, 28.458959], [22.752, 22.755491]]}
{'core': 5, 'rep': 2, 'g': 0, 'times': [[25.69, 25.693675], [26.373, 26.375797]]}
{'core': 5, 'rep': 2, 'g': 1, 'times': [[18.575, 18.578655], [30.484, 30.568648]]}
{'core': 5, 'rep': 2, 'g': 2, 'times': [[28.091, 28.09447], [25.12, 25.126199]]}
{'core': 5, 'rep': 2, 'g': 3, 'times': [[17.291, 17.295429], [28.277, 28.34684]]}
{'core': 5, 'rep': 3, 'g': 0, 'times': [[22.435, 22.438869], [25.192, 25.194863]]}
{'core': 5, 'rep': 3, 'g': 1, 'times': [[28.142, 28.146451], [21.826, 21.831034]]}
{'core': 5, 'rep': 3, 'g': 2, 'times': [[24.383, 24.38588], [27.871, 27.894512]]}
{'core': 5, 'rep': 3, 'g': 3, 'times': [[22.789, 22.791873], [15.867, 15.870652]]}
0 total 1.0566763705950613 median 1.075044161582059 wins 13 32
4 total 1.0545795050338733 median 1.075044161582059 wins 6 16
5 total 1.0588254996380089 median 1.0747372822121917 wins 7 16
```

## dcol/times.json

```json
[
  {
    "core": 4,
    "rep": 0,
    "g": 0,
    "times": [
      [
        33.754,
        33.78195
      ],
      [
        29.26,
        29.266976
      ]
    ]
  },
  {
    "core": 4,
    "rep": 0,
    "g": 1,
    "times": [
      [
        32.859,
        32.862285
      ],
      [
        37.62,
        37.623832
      ]
    ]
  },
  {
    "core": 4,
    "rep": 0,
    "g": 2,
    "times": [
      [
        25.775,
        25.779629
      ],
      [
        34.99,
        34.994162
      ]
    ]
  },
  {
    "core": 4,
    "rep": 0,
    "g": 3,
    "times": [
      [
        24.701,
        24.703432
      ],
      [
        16.801,
        16.805048
      ]
    ]
  },
  {
    "core": 4,
    "rep": 1,
    "g": 0,
    "times": [
      [
        28.325,
        28.3285
      ],
      [
        26.0,
        26.003164
      ]
    ]
  },
  {
    "core": 4,
    "rep": 1,
    "g": 1,
    "times": [
      [
        19.675,
        19.677932
      ],
      [
        25.788,
        25.791475
      ]
    ]
  },
  {
    "core": 4,
    "rep": 1,
    "g": 2,
    "times": [
      [
        24.233,
        24.237703
      ],
      [
        22.693,
        22.694734
      ]
    ]
  },
  {
    "core": 4,
    "rep": 1,
    "g": 3,
    "times": [
      [
        16.494,
        16.496068
      ],
      [
        22.466,
        22.468731
      ]
    ]
  },
  {
    "core": 4,
    "rep": 2,
    "g": 0,
    "times": [
      [
        26.973,
        26.975934
      ],
      [
        24.69,
        24.693013
      ]
    ]
  },
  {
    "core": 4,
    "rep": 2,
    "g": 1,
    "times": [
      [
        18.896,
        18.989357
      ],
      [
        20.316,
        20.318342
      ]
    ]
  },
  {
    "core": 4,
    "rep": 2,
    "g": 2,
    "times": [
      [
        22.245,
        22.247943
      ],
      [
        25.65,
        25.652113
      ]
    ]
  },
  {
    "core": 4,
    "rep": 2,
    "g": 3,
    "times": [
      [
        22.753,
        22.755269
      ],
      [
        17.488,
        17.507512
      ]
    ]
  },
  {
    "core": 4,
    "rep": 3,
    "g": 0,
    "times": [
      [
        39.469,
        39.472291
      ],
      [
        39.877,
        39.879796
      ]
    ]
  },
  {
    "core": 4,
    "rep": 3,
    "g": 1,
    "times": [
      [
        23.809,
        23.811442
      ],
      [
        28.451,
        28.453999
      ]
    ]
  },
  {
    "core": 4,
    "rep": 3,
    "g": 2,
    "times": [
      [
        25.06,
        25.062014
      ],
      [
        26.938,
        26.940527
      ]
    ]
  },
  {
    "core": 4,
    "rep": 3,
    "g": 3,
    "times": [
      [
        12.784,
        12.786043
      ],
      [
        20.489,
        20.491879
      ]
    ]
  },
  {
    "core": 5,
    "rep": 0,
    "g": 0,
    "times": [
      [
        22.589,
        22.596818
      ],
      [
        20.61,
        20.657893
      ]
    ]
  },
  {
    "core": 5,
    "rep": 0,
    "g": 1,
    "times": [
      [
        15.535,
        15.537565
      ],
      [
        36.505,
        36.509515
      ]
    ]
  },
  {
    "core": 5,
    "rep": 0,
    "g": 2,
    "times": [
      [
        32.334,
        32.354312
      ],
      [
        24.287,
        24.289297
      ]
    ]
  },
  {
    "core": 5,
    "rep": 0,
    "g": 3,
    "times": [
      [
        15.443,
        15.445398
      ],
      [
        21.93,
        21.966879
      ]
    ]
  },
  {
    "core": 5,
    "rep": 1,
    "g": 0,
    "times": [
      [
        21.896,
        21.911031
      ],
      [
        26.855,
        26.856663
      ]
    ]
  },
  {
    "core": 5,
    "rep": 1,
    "g": 1,
    "times": [
      [
        35.328,
        35.331858
      ],
      [
        24.224,
        24.225861
      ]
    ]
  },
  {
    "core": 5,
    "rep": 1,
    "g": 2,
    "times": [
      [
        29.154,
        29.160042
      ],
      [
        32.79,
        32.793559
      ]
    ]
  },
  {
    "core": 5,
    "rep": 1,
    "g": 3,
    "times": [
      [
        28.456,
        28.458959
      ],
      [
        22.752,
        22.755491
      ]
    ]
  },
  {
    "core": 5,
    "rep": 2,
    "g": 0,
    "times": [
      [
        25.69,
        25.693675
      ],
      [
        26.373,
        26.375797
      ]
    ]
  },
  {
    "core": 5,
    "rep": 2,
    "g": 1,
    "times": [
      [
        18.575,
        18.578655
      ],
      [
        30.484,
        30.568648
      ]
    ]
  },
  {
    "core": 5,
    "rep": 2,
    "g": 2,
    "times": [
      [
        28.091,
        28.09447
      ],
      [
        25.12,
        25.126199
      ]
    ]
  },
  {
    "core": 5,
    "rep": 2,
    "g": 3,
    "times": [
      [
        17.291,
        17.295429
      ],
      [
        28.277,
        28.34684
      ]
    ]
  },
  {
    "core": 5,
    "rep": 3,
    "g": 0,
    "times": [
      [
        22.435,
        22.438869
      ],
      [
        25.192,
        25.194863
      ]
    ]
  },
  {
    "core": 5,
    "rep": 3,
    "g": 1,
    "times": [
      [
        28.142,
        28.146451
      ],
      [
        21.826,
        21.831034
      ]
    ]
  },
  {
    "core": 5,
    "rep": 3,
    "g": 2,
    "times": [
      [
        24.383,
        24.38588
      ],
      [
        27.871,
        27.894512
      ]
    ]
  },
  {
    "core": 5,
    "rep": 3,
    "g": 3,
    "times": [
      [
        22.789,
        22.791873
      ],
      [
        15.867,
        15.870652
      ]
    ]
  }
]
```

## dcol/scan_eval.diff

```diff
--- scan_eval_d_packed.cpp
+++ scan_eval_dcol.cpp
@@ -352,20 +352,21 @@
             const float c = static_cast<float>(col_of(s));
             return (4.5f - std::fabs(r - 4.5f)) + (4.5f - std::fabs(c - 4.5f));
         };
-        auto min_dist = [](Square ks, Bitboard targets) -> int { return distance::hybrid(ks, targets); };
         const Bitboard whites = pos.white_men() | pos.white_kings();
         const Bitboard blacks = pos.black_men() | pos.black_kings();
         float bk_c = 0, wk_c = 0, bk_p = 0, wk_p = 0;
         for (Bitboard b = pos.black_kings(); b; ) {
             const Square s = pop_lsb(b);
             bk_c += central(s);
-            if (whites) bk_p += static_cast<float>(9 - min_dist(s, whites));
+
         }
         for (Bitboard b = pos.white_kings(); b; ) {
             const Square s = pop_lsb(b);
             wk_c += central(s);
-            if (blacks) wk_p += static_cast<float>(9 - min_dist(s, blacks));
+
         }
+        bk_p = static_cast<float>(distance::adaptive(pos.black_kings(), whites));
+        wk_p = static_cast<float>(distance::adaptive(pos.white_kings(), blacks));
         out[EXTRA_BK_CENTRAL] = bk_c;  out[EXTRA_WK_CENTRAL] = wk_c;
         out[EXTRA_BK_PROX]    = bk_p;  out[EXTRA_WK_PROX]    = wk_p;
     }
```

## gate/PLAN.md

```text
# D_COL rare-gated variant
Previous adaptive test replaced the fused centrality/proximity loop with a central loop plus a second per-king traversal for every side. The overhead was not just gate selectivity.
Candidate: original fused D_K loop remains for usual cases; use the existing material count required by JASS_SCAN_PARITY, and bit test targets & (targets-1). Only >=3 friendly kings and >=2 enemy pieces use collective. No changes to feature values or weights; exact integer sum converted to float once (max 180, exactly representable).
Compare thresholds 3, 4 and 5 only as preregistered exploratory alternatives; choose on separate discovery set, lock before holdout. Measure true count of eligible positions in natural legal corpus, by material, and on actual search leaves; compare all against ALL+D_K. Report overall CPU and rare eligible stratum, full fixed-node receipts (scores/moves/PV/nodes/evals), independent holdout. Break-even p * mean_saving_eligible > (1-p)*mean_extra_cost_ineligible, costs including dispatch. If no reliably positive overall gain, retain proof, reject integration. Avoid benchmarking during the 200ms tournament on cores 4/5. No production modification.
```

## gate/gate.patch

```diff
--- king_distance/scan_eval_d_packed.cpp	2026-12-23 23:34:18.390107965 +0100
+++ king_distance_collective_gate/scan_eval_gate.cpp	2026-12-24 08:49:10.849760941 +0100
@@ -323,6 +323,11 @@
                     std::array<float, NUM_EXTRAS>& out) noexcept {
     out.fill(0.0f);
 
+#ifdef JASS_SCAN_PARITY
+    // Reuse the material count already required by the parity feature below.
+    const int nbk2 = popcount(pos.black_kings()), nwk2 = popcount(pos.white_kings());
+#endif
+
     for (Bitboard b = pos.black_kings(); b; ) {
         const int bit = square_to_bit(pop_lsb(b));
         out[static_cast<std::size_t>(EXTRA_BK_PST_BASE + bit)] = 1.0f;
@@ -352,20 +357,27 @@
             const float c = static_cast<float>(col_of(s));
             return (4.5f - std::fabs(r - 4.5f)) + (4.5f - std::fabs(c - 4.5f));
         };
-        auto min_dist = [](Square ks, Bitboard targets) -> int { return distance::hybrid(ks, targets); };
         const Bitboard whites = pos.white_men() | pos.white_kings();
         const Bitboard blacks = pos.black_men() | pos.black_kings();
+#ifndef JASS_SCAN_PARITY
+        const int nbk2 = popcount(pos.black_kings()), nwk2 = popcount(pos.white_kings());
+#endif
         float bk_c = 0, wk_c = 0, bk_p = 0, wk_p = 0;
-        for (Bitboard b = pos.black_kings(); b; ) {
-            const Square s = pop_lsb(b);
-            bk_c += central(s);
-            if (whites) bk_p += static_cast<float>(9 - min_dist(s, whites));
-        }
-        for (Bitboard b = pos.white_kings(); b; ) {
-            const Square s = pop_lsb(b);
-            wk_c += central(s);
-            if (blacks) wk_p += static_cast<float>(9 - min_dist(s, blacks));
-        }
+        // Rare branch only. Preserve original fused per-king loop in all other states.
+        auto accumulate = [&](Bitboard kings, Bitboard targets, int n, float& c, float& p) {
+            if (n >= 3 && (targets & (targets-1))) {
+                p = static_cast<float>(distance::collective(kings, targets));
+                for (Bitboard b = kings; b;) c += central(pop_lsb(b));
+            } else {
+                for (Bitboard b = kings; b;) {
+                    const Square s = pop_lsb(b);
+                    c += central(s);
+                    if (targets) p += static_cast<float>(9 - distance::hybrid(s, targets));
+                }
+            }
+        };
+        accumulate(pos.black_kings(), whites, nbk2, bk_c, bk_p);
+        accumulate(pos.white_kings(), blacks, nwk2, wk_c, wk_p);
         out[EXTRA_BK_CENTRAL] = bk_c;  out[EXTRA_WK_CENTRAL] = wk_c;
         out[EXTRA_BK_PROX]    = bk_p;  out[EXTRA_WK_PROX]    = wk_p;
     }
@@ -422,7 +434,6 @@
     };
     out[EXTRA_BK_SKEWABS] = skew_abs(pos.black_men());
     out[EXTRA_WK_SKEWABS] = skew_abs(pos.white_men());
-    const int nbk2 = popcount(pos.black_kings()), nwk2 = popcount(pos.white_kings());
     out[EXTRA_BK_HASKING] = static_cast<float>(nbk2 >= 1 ? 1 : 0);
     out[EXTRA_WK_HASKING] = static_cast<float>(nwk2 >= 1 ? 1 : 0);
     out[EXTRA_BK_EXTRAK]  = static_cast<float>(nbk2 > 1 ? nbk2 - 1 : 0);
```

