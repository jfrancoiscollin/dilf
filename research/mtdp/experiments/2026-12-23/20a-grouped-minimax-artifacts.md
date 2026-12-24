# Grouped minimax reproducibility artifacts

See [chapter 20](20-grouped-minimax-contrast.md). Source test harnesses and totals, exact legal histories reconstructed from logged openings and recorded moves. No weight file or raw private data included.

## homogeneous_minimax_rc1/PLAN.md

```
# Homogeneous leaf minimax certificate on actual tournament roots
For all legal root and subsequent actions (not a selected subset), finite depth h=1,2,3; exact root history reconstructed from opening seed and all legal moves, expected replay FEN. Reject if a terminal/no-move, D25 or D3 (exact board+trait repeats twice before current) occurs anywhere including horizon; no hidden earlier terminal. Reject if cap5000 incomplete or any leaf with different pattern occupancy, king counts, phase or trait; no dynamic score-based filtering. At an accepted tree, each leaf evaluation in root POV equals monotone transformation of common motif contribution + extras-only integer numerator, with binary64 rounding guard proven chapter19 for fixed checkpoint. Strict order of distinct integer numerators cannot invert, preserving weak order after rounding, drawish scaling and clipping. Min/max commute with any monotone transformation. If unique best surrogate root action, certified weakly optimal actual action (even if actual ties). If tied, certify only when all leaves with optimal surrogate numerator have same relevant MG/EG sums (T=0 or300 ignore unused bank), so actual equal; otherwise abstain. No pattern table reads for certificate; actual absolute evals run separately on all accepted leaves for validation, not used in choice. Report true coverage per h, both cohorts, failures by reason; no claimed speed without cost accounting and incomplete/no-cert fallback. Source samples 200 from each tournament, at least one king and <=12 pieces, no scores, one sample per game, deterministic seed; not whole search distribution. No production modification.
```

## homogeneous_minimax_rc1/make_roots.py

```python
import json,pathlib,random
root=pathlib.Path('..');rng=random.Random(20261224)
for name in ['elo_400','elo_confirm_400']:
 p=root/name;pool=json.loads((p/'openings.json').read_text()); candidates=[]
 for f in p.glob('games_*.jsonl'):
  for line in f.open():
   g=json.loads(line);op=pool[g['id']];b={};parts=op['state'].split()[-1].split(':');trait=parts[0]
   for side in parts[1:]:
    for v in side[1:].split(','):
     if v:b[int(v[1:] if v.startswith('K') else v)]=(side[0],v.startswith('K'))
   for i,m in enumerate(g['moves']):
    if len(b)<=12 and any(k for c,k in b.values()):
     fen=trait+':'+':'.join(c+','.join(('K' if k else '')+str(s) for s,(x,k) in sorted(b.items()) if x==c) for c in ('W','B'));candidates.append((g,op,i,fen))
    f0,t,nc,prom,mask=map(int,m[1].split());c,k=b.pop(f0);caps=[sq for sq in range(1,51) if mask>>(sq-1)&1];assert len(caps)==nc and all(b[sq][0]!=c for sq in caps)
    for sq in caps:del b[sq]
    b[t]=(c,k or bool(prom));trait='B' if trait=='W' else 'W'
   assert len(b)>0 or not b
 # fixed sample, no scores used. One position per game to avoid over-weighting a long game.
 rng.shuffle(candidates);out=[];seen=set()
 for g,op,i,fen in candidates:
  key=(g['id'],g['opt_white']);
  if key in seen:continue
  seen.add(key);out.append((g,op,i,fen))
  if len(out)==200:break
 with open(f'roots_{name}.txt','w') as f:
  f.write(str(len(out))+'\n')
  for g,op,i,fen in out:
   f.write(f"{op['seed']} {op['plies']} {i} {g['id']} {int(g['opt_white'])} {fen}\n")
   for m in g['moves'][:i]:f.write(m[1]+'\n')
 print(name,'eligible pre-move positions',len(candidates),'sample',len(out))
```

## homogeneous_minimax_rc1/homogeneous.cpp

```cpp
#include "src/search.hpp"
#include "src/scan_eval.hpp"
#include "src/position.hpp"
#include "src/movegen.hpp"
#include "src/board.hpp"
#include "src/bitboard.hpp"
#include <iostream>
#include <fstream>
#include <random>
#include <vector>
#include <array>
#include <algorithm>
#include <map>
#include <tuple>
#include <optional>
using namespace jass;using namespace std;using I=int64_t;
using Rep=tuple<Bitboard,Bitboard,Bitboard,Bitboard,Color>;
Rep rep(const Position&p){return {p.white_men(),p.black_men(),p.white_kings(),p.black_kings(),p.side_to_move()};}
int tempo(const Position& p){int t=9*popcount(p.black_men());for(Bitboard b=p.white_men();b;)t+=row_of(pop_lsb(b));for(Bitboard b=p.black_men();b;)t-=row_of(pop_lsb(b));return std::clamp(t,0,300);}
using Key=tuple<Bitboard,Bitboard,int,int,int,Color>;
Key key(const Position&p){return {scan_eval::pat_black(p),scan_eval::pat_white(p),popcount(p.white_kings()),popcount(p.black_kings()),tempo(p),p.side_to_move()};}
struct Node{vector<size_t>children;Position p;I raw=0;I mg=0,eg=0;int actual=0;bool maxnode=false;};
struct HTree {vector<Node> n;optional<Key> common;string reason;int leaf=0;int hcap=5000;Color root;const scan_eval::ScanWeights&w;const scan_eval::ScanEvalNetwork&net;
 size_t build(const Position&p,int depth,vector<Rep>&history){if(!reason.empty())return 0;if(n.size()>=size_t(hcap)){reason="cap";return 0;}MoveList ml;generate_legal_moves(p,ml);
  if(ml.empty()||p.halfmove_clock()>=FIFTY_MOVE_PLIES||std::count(history.begin(),history.end(),rep(p))>=2){reason="terminal_or_draw";return 0;}
  size_t i=n.size();n.push_back(Node{{},p,0,0,0,0,p.side_to_move()==root});
  if(depth==0){++leaf;auto k=key(p);if(!common)common=k;else if(*common!=k){reason="heterogeneous";return i;}
    std::array<float,scan_eval::NUM_EXTRAS> x{};scan_eval::compute_extras(p,x);I mg=0,eg=0;for(size_t j=0;j<x.size();++j){I y=I(x[j]);if(float(y)!=x[j])throw 1;mg+=I(w.ext_mg[j])*y;eg+=I(w.ext_eg[j])*y;}int T=tempo(p);I raw=(root==Color::White?-1:1)*(I(T)*mg+I(300-T)*eg);n[i].raw=raw;n[i].mg=mg;n[i].eg=eg;return i;}
  history.push_back(rep(p));for(auto m:ml){auto ch=build(p.after(m),depth-1,history);if(!reason.empty())break;n[i].children.push_back(ch);}history.pop_back();return i;
 }
 I raw_mm(size_t i){Node&x=n[i];if(x.children.empty())return x.raw;I best=x.maxnode?INT64_MIN:INT64_MAX;for(auto j:x.children){I v=raw_mm(j);best=x.maxnode?max(best,v):min(best,v);}return x.raw=best;}
 int ref_mm(size_t i){Node&x=n[i];if(x.children.empty()){int e=net.evaluate(x.p);return x.actual=(x.p.side_to_move()==root?e:-e);}int best=x.maxnode?INT32_MIN:INT32_MAX;for(auto j:x.children){int v=ref_mm(j);best=x.maxnode?max(best,v):min(best,v);}return x.actual=best;}
 pair<bool,size_t> choose(){I best=raw_mm(0);vector<size_t> candidates;for(auto j:n[0].children)if(n[j].raw==best)candidates.push_back(j);if(candidates.size()==1)return {true,candidates[0]};optional<pair<I,I>> mg_eg;int t=get<4>(*common);for(auto& x:n)if(x.children.empty()&&x.raw==best){pair<I,I> sig={t==0?0:x.mg,t==300?0:x.eg};if(!mg_eg)mg_eg=sig;else if(*mg_eg!=sig)return {false,candidates[0]};}return {true,candidates[0]};}
};
struct Stats{int parents=0,terminal_or_draw=0,heterogeneous=0,cap=0,accepted=0,strict=0,tie_cert=0,ambiguous=0,violations=0,forced=0,nontrivial_cert=0;uint64_t nodes=0,leaves=0,oracle_calls_cert=0,nontrivial_leaves=0;};
int main(int argc,char**argv){string e;auto w=scan_eval::load_scan_weights(argv[1],&e);if(!w||w->scale!=1000||w->fm_rank!=0||scan_eval::KING_AWARE_PATTERNS)return 2;const auto net=scan_eval::ScanEvalNetwork(*w);ifstream f(argv[2]);int N;f>>N;Stats stats[3];
 for(int a=0;a<N;++a){unsigned seed;int op,nm,id,ow;string expected;f>>seed>>op>>nm>>id>>ow>>expected;mt19937 rng(seed);Position p=Position::start_position();vector<Rep>h;for(int z=0;z<op;++z){MoveList ml;generate_legal_moves(p,ml);if(ml.empty())throw 5;h.push_back(rep(p));p=p.after(ml[rng()%ml.size()]);}
  for(int j=0;j<nm;++j){int from,to,ncap,prom;uint64_t cap;f>>from>>to>>ncap>>prom>>cap;Move m; m.from=Square(from);m.to=Square(to);m.num_captures=ncap;m.promotes=prom;m.captured=cap;MoveList ml;generate_legal_moves(p,ml);if(find(ml.begin(),ml.end(),m)==ml.end())throw 6;h.push_back(rep(p));p=p.after(m);}
  auto want=Position::from_fen(expected);if(!want||rep(p)!=rep(*want)){cerr<<"root mismatch "<<id<<" "<<p.to_fen()<<" expected "<<expected<<endl;throw 7;}
  for(int depth=1;depth<=3;++depth){auto&s=stats[depth-1];++s.parents;HTree tr{{},nullopt,"",0,5000,p.side_to_move(),*w,net};tr.build(p,depth,h);s.nodes+=tr.n.size();if(!tr.reason.empty()){if(tr.reason=="cap")++s.cap;else if(tr.reason=="heterogeneous")++s.heterogeneous;else ++s.terminal_or_draw;continue;}++s.accepted;s.leaves+=tr.leaf;bool forced=tr.n[0].children.size()==1;s.forced+=forced;auto [ok,j]=tr.choose();if(!ok)++s.ambiguous;else{I b=tr.n[0].raw;int same=0;for(auto k:tr.n[0].children)same+=tr.n[k].raw==b;if(same==1)++s.strict;else ++s.tie_cert;s.oracle_calls_cert+=tr.leaf;if(!forced){++s.nontrivial_cert;s.nontrivial_leaves+=tr.leaf;}}
   int ref=tr.ref_mm(0);if(ok&&tr.n[j].actual!=ref){++s.violations;cerr<<"unsound sample "<<id<<" depth "<<depth<<" expected "<<ref<<" got "<<tr.n[j].actual<<'\n';return 9;}
  }
 }
 for(int d=1;d<=3;++d){auto&s=stats[d-1];cout<<"depth="<<d<<" parents="<<s.parents<<" accepted="<<s.accepted<<" terminal_or_draw="<<s.terminal_or_draw<<" heterogeneous="<<s.heterogeneous<<" cap="<<s.cap<<" strict="<<s.strict<<" tie_cert="<<s.tie_cert<<" ambiguous="<<s.ambiguous<<" visited_nodes="<<s.nodes<<" full_leaf_oracle_calls_accepted="<<s.leaves<<" no_pattern_read_certified_leaves="<<s.oracle_calls_cert<<" forced="<<s.forced<<" nontrivial_cert="<<s.nontrivial_cert<<" nontrivial_leaves="<<s.nontrivial_leaves<<" violations="<<s.violations<<'\n';}
}
```

## homogeneous_minimax_rc1/roots.log

```
elo_400 eligible pre-move positions 22027 sample 200
elo_confirm_400 eligible pre-move positions 17189 sample 200
```

## homogeneous_minimax_rc1/results_elo_400.log

```
depth=1 parents=200 accepted=67 terminal_or_draw=2 heterogeneous=131 cap=0 strict=67 tie_cert=0 ambiguous=0 visited_nodes=1077 full_leaf_oracle_calls_accepted=611 no_pattern_read_certified_leaves=611 forced=13 nontrivial_cert=54 nontrivial_leaves=598 violations=0
depth=2 parents=200 accepted=7 terminal_or_draw=41 heterogeneous=152 cap=0 strict=7 tie_cert=0 ambiguous=0 visited_nodes=1568 full_leaf_oracle_calls_accepted=13 no_pattern_read_certified_leaves=13 forced=7 nontrivial_cert=0 nontrivial_leaves=0 violations=0
depth=3 parents=200 accepted=1 terminal_or_draw=62 heterogeneous=137 cap=0 strict=1 tie_cert=0 ambiguous=0 visited_nodes=2131 full_leaf_oracle_calls_accepted=5 no_pattern_read_certified_leaves=5 forced=1 nontrivial_cert=0 nontrivial_leaves=0 violations=0
```

## homogeneous_minimax_rc1/results_elo_confirm_400.log

```
depth=1 parents=200 accepted=67 terminal_or_draw=7 heterogeneous=126 cap=0 strict=67 tie_cert=0 ambiguous=0 visited_nodes=1056 full_leaf_oracle_calls_accepted=599 no_pattern_read_certified_leaves=599 forced=14 nontrivial_cert=53 nontrivial_leaves=585 violations=0
depth=2 parents=200 accepted=6 terminal_or_draw=32 heterogeneous=162 cap=0 strict=6 tie_cert=0 ambiguous=0 visited_nodes=1484 full_leaf_oracle_calls_accepted=53 no_pattern_read_certified_leaves=53 forced=4 nontrivial_cert=2 nontrivial_leaves=49 violations=0
depth=3 parents=200 accepted=0 terminal_or_draw=54 heterogeneous=146 cap=0 strict=0 tie_cert=0 ambiguous=0 visited_nodes=2128 full_leaf_oracle_calls_accepted=0 no_pattern_read_certified_leaves=0 forced=0 nontrivial_cert=0 nontrivial_leaves=0 violations=0
```

## grouped_minimax_rc1/PLAN.md

```
# Local group reduction: heterogeneous finite minimax
For arbitrary complete finite tree of alternating min/max and valid terminal guards, each subtree has a minimax leaf representative. At an internal node, compare representatives from all legal children. Partition nonterminal leaf representatives by exact (pattern occupancy, king counts, phase, trait). In one group, order by raw extras numerator using chapter19 proof; weak monotone order preserved through rounding/scaling/clipping, equal numerator with identical relevant bank sums gives exact equality, otherwise fallback actual score. Reduce each group to one extreme; then compare group champions and terminal exact scores using full leaf evaluator only on demand (cached scalar per leaf). Induction: each child representative is actual minimax extreme; per-group extreme exact/weak; cross-group absolute compare exact; so reducing all children preserves minimax value. At root pick legal child that supplied chosen leaf. Actual oracle independently fully evaluates all nonterminal leaves, compare chosen root action value to oracle optimum. Terminal no move ±30000, D25 or structurally exact D3 =0, fixed convention (not official complete FMJD adjudication, no mate-distance/tables); cap5000 abstains for entire incomplete root. No score-driven selection or omitted legal move. Actual root samples same as homogeneous test (200 each, game history and root FEN verified); report per h1/2/3 full/lazy absolute evaluations, forced-root separate, failures. This is a count reduction on full finite minimax trees, not a measured runtime speed or selective-engine decision proof. Construction includes extras extraction and groups; later benchmark cost and combine with actual engine only after robust verification.
```

## grouped_minimax_rc1/grouped.cpp

```cpp
#include "src/search.hpp"
#include "src/scan_eval.hpp"
#include "src/position.hpp"
#include "src/movegen.hpp"
#include "src/board.hpp"
#include "src/bitboard.hpp"
#include <iostream>
#include <fstream>
#include <random>
#include <vector>
#include <array>
#include <algorithm>
#include <map>
#include <tuple>
#include <optional>
using namespace jass;using namespace std;using I=int64_t;
using Rep=tuple<Bitboard,Bitboard,Bitboard,Bitboard,Color>;
Rep rep(const Position&p){return {p.white_men(),p.black_men(),p.white_kings(),p.black_kings(),p.side_to_move()};}
int tempo(const Position& p){int t=9*popcount(p.black_men());for(Bitboard b=p.white_men();b;)t+=row_of(pop_lsb(b));for(Bitboard b=p.black_men();b;)t-=row_of(pop_lsb(b));return std::clamp(t,0,300);}
using Key=tuple<Bitboard,Bitboard,int,int,int,Color>;
Key key(const Position&p){return {scan_eval::pat_black(p),scan_eval::pat_white(p),popcount(p.white_kings()),popcount(p.black_kings()),tempo(p),p.side_to_move()};}
struct Node {vector<size_t>children;Position p;Key k{};I raw=0,mg=0,eg=0;int cached=0;bool terminal=false,known=false,maxnode=false;};
struct Tree {vector<Node> n;Color root;const scan_eval::ScanWeights&w;const scan_eval::ScanEvalNetwork&net;bool overflow=false;uint64_t leaves=0,terminal=0,lazy_reads=0,full_reads=0,weak_compare=0,tie_fallback=0,cross_compare=0;size_t cap=5000;
 size_t build(const Position&p,int depth,vector<Rep>&h){if(overflow)return 0;if(n.size()>=cap){overflow=true;return 0;}size_t i=n.size();n.push_back(Node{{},p});auto&x=n[i];x.maxnode=p.side_to_move()==root;MoveList ml;generate_legal_moves(p,ml);
  if(ml.empty()||p.halfmove_clock()>=FIFTY_MOVE_PLIES||std::count(h.begin(),h.end(),rep(p))>=2){x.terminal=x.known=true;x.cached=ml.empty()?(x.maxnode?-30000:30000):0;++terminal;return i;}
  if(depth==0){++leaves;x.k=key(p);std::array<float,scan_eval::NUM_EXTRAS> ext{};scan_eval::compute_extras(p,ext);for(size_t j=0;j<ext.size();++j){I y=I(ext[j]);if(float(y)!=ext[j])throw 1;x.mg+=I(w.ext_mg[j])*y;x.eg+=I(w.ext_eg[j])*y;}int T=tempo(p);x.raw=(root==Color::White?-1:1)*(I(T)*x.mg+I(300-T)*x.eg);return i;}
  h.push_back(rep(p));for(auto m:ml){auto ch=build(p.after(m),depth-1,h);if(overflow)break;n[i].children.push_back(ch);}h.pop_back();return i;
 }
 int actual(size_t i){auto&x=n[i];if(!x.known){int e=net.evaluate(x.p);x.cached=(x.p.side_to_move()==root?e:-e);x.known=true;++lazy_reads;}return x.cached;}
 bool better_known(size_t a,size_t b,bool maxnode){int x=actual(a),y=actual(b);return maxnode?x>y:x<y;}
 bool better_same(size_t a,size_t b,bool maxnode){auto&x=n[a];auto&y=n[b];if(x.raw!=y.raw){++weak_compare;return maxnode?x.raw>y.raw:x.raw<y.raw;}int T=get<4>(x.k);if((T==0||x.mg==y.mg)&&(T==300||x.eg==y.eg)){++weak_compare;return false;}++tie_fallback;return better_known(a,b,maxnode);}
 size_t reduce(const vector<size_t>& win,bool maxnode){map<Key,size_t> groups;optional<size_t> t;
  for(auto j:win){auto&x=n[j];if(x.terminal){if(!t||better_known(j,*t,maxnode))t=j;continue;}auto it=groups.find(x.k);if(it==groups.end())groups.emplace(x.k,j);else if(better_same(j,it->second,maxnode))it->second=j;}
  optional<size_t> best=t;for(auto [k,j]:groups){if(!best)best=j;else{++cross_compare;if(better_known(j,*best,maxnode))best=j;}}if(!best)throw 2;return *best;
 }
 size_t grouped(size_t i){auto&x=n[i];if(x.children.empty())return i;vector<size_t> win;for(auto j:x.children)win.push_back(grouped(j));return reduce(win,x.maxnode);}
 pair<size_t,size_t> choose(){if(n[0].children.empty())return {0,0};vector<size_t> win;for(auto j:n[0].children)win.push_back(grouped(j));size_t leaf=reduce(win,n[0].maxnode);auto q=find(win.begin(),win.end(),leaf);if(q==win.end())throw 3;return {n[0].children[q-win.begin()],leaf};}
 int ref_mm(size_t i){auto&x=n[i];if(x.children.empty()){if(x.terminal)return x.cached;++full_reads;int e=net.evaluate(x.p);return x.p.side_to_move()==root?e:-e;}int best=x.maxnode?INT32_MIN:INT32_MAX;for(auto j:x.children){int v=ref_mm(j);best=x.maxnode?max(best,v):min(best,v);}return best;}
};
struct Stats{int parents=0,capped=0,forced=0,rootterminal=0,no_read=0,nontrivial_no_read=0,violations=0;uint64_t nodes=0,leaves=0,terminal=0,lazy=0,full=0,weak=0,tif=0,cross=0,nt_full=0,nt_lazy=0;};
int main(int argc,char**argv){string e;auto w=scan_eval::load_scan_weights(argv[1],&e);if(!w||w->scale!=1000||w->fm_rank!=0||scan_eval::KING_AWARE_PATTERNS)return 2;const auto net=scan_eval::ScanEvalNetwork(*w);ifstream f(argv[2]);int N;f>>N;Stats stats[3];
 for(int a=0;a<N;++a){unsigned seed;int op,nm,id,ow;string expected;f>>seed>>op>>nm>>id>>ow>>expected;mt19937 rng(seed);Position p=Position::start_position();vector<Rep>h;for(int z=0;z<op;++z){MoveList ml;generate_legal_moves(p,ml);if(ml.empty())throw 5;h.push_back(rep(p));p=p.after(ml[rng()%ml.size()]);}
  for(int j=0;j<nm;++j){int from,to,ncap,prom;uint64_t cap;f>>from>>to>>ncap>>prom>>cap;Move m; m.from=Square(from);m.to=Square(to);m.num_captures=ncap;m.promotes=prom;m.captured=cap;MoveList ml;generate_legal_moves(p,ml);if(find(ml.begin(),ml.end(),m)==ml.end())throw 6;h.push_back(rep(p));p=p.after(m);}
  auto want=Position::from_fen(expected);if(!want||rep(p)!=rep(*want))throw 7;
  for(int depth=1;depth<=3;++depth){auto&s=stats[depth-1];++s.parents;Tree tr{{},p.side_to_move(),*w,net};tr.build(p,depth,h);if(tr.overflow){++s.capped;continue;}s.nodes+=tr.n.size();s.leaves+=tr.leaves;s.terminal+=tr.terminal;if(tr.n[0].children.empty()){++s.rootterminal;continue;}bool forced=tr.n[0].children.size()==1;s.forced+=forced;auto [selected,leaf]=tr.choose();s.no_read+=tr.lazy_reads==0;s.nontrivial_no_read+=!forced&&tr.lazy_reads==0;s.lazy+=tr.lazy_reads;s.weak+=tr.weak_compare;s.tif+=tr.tie_fallback;s.cross+=tr.cross_compare;
   // Absolute oracle deliberately separate from lazy cache; compare full
   // minimax best score to chosen legal root action's true minimax score.
   int best=tr.ref_mm(0);auto full=tr.full_reads;int chosen=tr.ref_mm(selected);if(best!=chosen){++s.violations;cerr<<"unsound sample "<<id<<" depth "<<depth<<" expected "<<best<<" got "<<chosen<<'\n';return 9;}s.full+=full;if(!forced){s.nt_lazy+=tr.lazy_reads;s.nt_full+=full;}
  }
 }
 for(int d=1;d<=3;++d){auto&s=stats[d-1];cout<<"depth="<<d<<" parents="<<s.parents<<" capped="<<s.capped<<" rootterminal="<<s.rootterminal<<" forced="<<s.forced<<" nodes="<<s.nodes<<" static_leaves="<<s.leaves<<" terminal="<<s.terminal<<" full_reads="<<s.full<<" lazy_reads="<<s.lazy<<" nt_full="<<s.nt_full<<" nt_lazy="<<s.nt_lazy<<" no_reads="<<s.no_read<<" nt_no_reads="<<s.nontrivial_no_read<<" weak="<<s.weak<<" tie_fallback="<<s.tif<<" cross="<<s.cross<<" violations="<<s.violations<<'\n';}
}
```

## grouped_minimax_rc1/stream_bench.cpp

```cpp
#include "src/search.hpp"
#include "src/scan_eval.hpp"
#include "src/position.hpp"
#include "src/movegen.hpp"
#include "src/board.hpp"
#include "src/bitboard.hpp"
#include <iostream>
#include <fstream>
#include <random>
#include <vector>
#include <array>
#include <algorithm>
#include <map>
#include <tuple>
#include <optional>
using namespace jass;using namespace std;using I=int64_t;
using Rep=tuple<Bitboard,Bitboard,Bitboard,Bitboard,Color>;
Rep rep(const Position&p){return {p.white_men(),p.black_men(),p.white_kings(),p.black_kings(),p.side_to_move()};}
int tempo(const Position& p){int t=9*popcount(p.black_men());for(Bitboard b=p.white_men();b;)t+=row_of(pop_lsb(b));for(Bitboard b=p.black_men();b;)t-=row_of(pop_lsb(b));return std::clamp(t,0,300);}
using Key=tuple<Bitboard,Bitboard,int,int,int,Color>;
Key key(const Position&p){return {scan_eval::pat_black(p),scan_eval::pat_white(p),popcount(p.white_kings()),popcount(p.black_kings()),tempo(p),p.side_to_move()};}
#include <chrono>
#include <ctime>
struct Leaf {Position p;Key k{};I raw=0,mg=0,eg=0;int score=0;bool terminal=false,known=false;};
struct Metrics {uint64_t nodes=0,static_leaves=0,terminal=0,reads=0,weak=0,cross=0;bool cap=false;};
struct Runner {const scan_eval::ScanWeights&w;const scan_eval::ScanEvalNetwork&net;Color root;size_t cap=5000;Metrics m;
 int eval(Leaf&x){if(!x.known){int v=net.evaluate(x.p);x.score=x.p.side_to_move()==root?v:-v;x.known=true;++m.reads;}return x.score;}
 bool better(Leaf&a,Leaf&b,bool maxnode){if(!a.terminal&&!b.terminal&&a.k==b.k){if(a.raw!=b.raw){++m.weak;return maxnode?a.raw>b.raw:a.raw<b.raw;}int t=get<4>(a.k);if((t==0||a.mg==b.mg)&&(t==300||a.eg==b.eg)){++m.weak;return false;}}
   ++m.cross;int x=eval(a),y=eval(b);return maxnode?x>y:x<y;}
 std::optional<int> terminal(const Position&p,const MoveList&ml,const vector<Rep>&h){if(ml.empty())return p.side_to_move()==root?-30000:30000;if(p.halfmove_clock()>=FIFTY_MOVE_PLIES||std::count(h.begin(),h.end(),rep(p))>=2)return 0;return nullopt;}
 int ref(const Position&p,int depth,vector<Rep>&h){if(m.nodes>=cap){m.cap=true;return 0;}++m.nodes;MoveList ml;generate_legal_moves(p,ml);auto t=terminal(p,ml,h);if(t){++m.terminal;return *t;}if(!depth){++m.static_leaves;++m.reads;int v=net.evaluate(p);return p.side_to_move()==root?v:-v;}bool mx=p.side_to_move()==root;int best=mx?INT32_MIN:INT32_MAX;h.push_back(rep(p));for(auto mv:ml){int v=ref(p.after(mv),depth-1,h);if(m.cap)break;best=mx?max(best,v):min(best,v);}h.pop_back();return best;}
 Leaf group(const Position&p,int depth,vector<Rep>&h){if(m.nodes>=cap){m.cap=true;return Leaf{p};}++m.nodes;MoveList ml;generate_legal_moves(p,ml);auto t=terminal(p,ml,h);if(t){++m.terminal;Leaf l{p};l.score=*t;l.terminal=l.known=true;return l;}if(!depth){++m.static_leaves;Leaf x{p};x.k=key(p);std::array<float,scan_eval::NUM_EXTRAS> ext{};scan_eval::compute_extras(p,ext);for(size_t j=0;j<ext.size();++j){I y=I(ext[j]);x.mg+=I(w.ext_mg[j])*y;x.eg+=I(w.ext_eg[j])*y;}int T=tempo(p);x.raw=(root==Color::White?-1:1)*(I(T)*x.mg+I(300-T)*x.eg);return x;}
  bool mx=p.side_to_move()==root;vector<Leaf> groups;groups.reserve(ml.size());optional<Leaf> terms;h.push_back(rep(p));for(auto mv:ml){Leaf x=group(p.after(mv),depth-1,h);if(m.cap)break;
   if(x.terminal){if(!terms||better(x,*terms,mx))terms=move(x);continue;}
   auto it=find_if(groups.begin(),groups.end(),[&](const Leaf& l){return l.k==x.k;});if(it==groups.end())groups.push_back(move(x));else if(better(x,*it,mx))*it=move(x);
  }h.pop_back();if(m.cap)return Leaf{p};optional<Leaf> best=move(terms);for(auto& x:groups){if(!best||better(x,*best,mx))best=move(x);}if(!best)throw 2;return move(*best);
 }
};
struct TRow {double refcpu=0,groupcpu=0,refwall=0,groupwall=0;uint64_t nodes=0,full=0,lazy=0;int completed=0,capped=0;};
int main(int argc,char**argv){string e;auto w=scan_eval::load_scan_weights(argv[1],&e);if(!w||w->scale!=1000||w->fm_rank!=0||scan_eval::KING_AWARE_PATTERNS)return 2;const auto net=scan_eval::ScanEvalNetwork(*w);ifstream f(argv[2]);int N;f>>N;int depth=argc>3?atoi(argv[3]):3;TRow tr;double times[2]{};uint64_t verified=0;int repeats=4;
 for(int a=0;a<N;++a){unsigned seed;int op,nm,id,ow;string expected;f>>seed>>op>>nm>>id>>ow>>expected;mt19937 rng(seed);Position p=Position::start_position();vector<Rep>h;for(int z=0;z<op;++z){MoveList ml;generate_legal_moves(p,ml);if(ml.empty())throw 5;h.push_back(rep(p));p=p.after(ml[rng()%ml.size()]);}for(int j=0;j<nm;++j){int from,to,ncap,prom;uint64_t capv;f>>from>>to>>ncap>>prom>>capv;Move m; m.from=Square(from);m.to=Square(to);m.num_captures=ncap;m.promotes=prom;m.captured=capv;MoveList ml;generate_legal_moves(p,ml);if(find(ml.begin(),ml.end(),m)==ml.end())throw 6;h.push_back(rep(p));p=p.after(m);}auto want=Position::from_fen(expected);if(!want||rep(p)!=rep(*want))throw 7;
  for(int repi=0;repi<repeats;++repi){int refscore=0,groupscore=0;Metrics stats[2];double cpu[2],wall[2];for(int it=0;it<2;++it){int arm=(it+repi+a)%2;Runner rr{*w,net,p.side_to_move()};auto st=chrono::steady_clock::now();auto t=clock();if(arm==0)refscore=rr.ref(p,depth,h);else {auto l=rr.group(p,depth,h);if(!rr.m.cap)groupscore=rr.eval(l);}cpu[arm]=1000.0*(clock()-t)/CLOCKS_PER_SEC;wall[arm]=chrono::duration<double,milli>(chrono::steady_clock::now()-st).count();stats[arm]=rr.m;}
   if(stats[0].cap!=stats[1].cap||stats[0].nodes!=stats[1].nodes||stats[0].static_leaves!=stats[1].static_leaves||stats[0].terminal!=stats[1].terminal){cerr<<"topology mismatch";return 8;}
   if(stats[0].cap){if(repi==0)++tr.capped;}else{if(refscore!=groupscore){cerr<<"score mismatch "<<id<<" "<<refscore<<" "<<groupscore;return 9;}++verified;if(repi==0){++tr.completed;tr.nodes+=stats[0].nodes;tr.full+=stats[0].reads;tr.lazy+=stats[1].reads;}}
   tr.refcpu+=cpu[0];tr.groupcpu+=cpu[1];tr.refwall+=wall[0];tr.groupwall+=wall[1];
   cout<<"ROW "<<a<<" "<<repi<<" "<<stats[0].cap<<" "<<stats[0].nodes<<" "<<stats[0].reads<<" "<<stats[1].reads<<" "<<cpu[0]<<" "<<cpu[1]<<" "<<wall[0]<<" "<<wall[1]<<'\n';
  }
 }
 cout<<"TOTAL depth="<<depth<<" completed="<<tr.completed<<" cap="<<tr.capped<<" unique_nodes="<<tr.nodes<<" full="<<tr.full<<" lazy="<<tr.lazy<<" refcpu="<<tr.refcpu<<" groupcpu="<<tr.groupcpu<<" ratio="<<tr.groupcpu/tr.refcpu<<" wall_ratio="<<tr.groupwall/tr.refwall<<" verified="<<verified<<" repeats="<<repeats<<endl;
}
```

## grouped_minimax_rc1/results_elo_400.log

```
depth=1 parents=200 capped=0 rootterminal=0 forced=13 nodes=2516 static_leaves=2281 terminal=35 full_reads=2281 lazy_reads=503 nt_full=2268 nt_lazy=503 no_reads=69 nt_no_reads=56 weak=1711 tie_fallback=0 cross=374 violations=0
depth=2 parents=200 capped=0 rootterminal=0 forced=13 nodes=24836 static_leaves=22046 terminal=309 full_reads=22046 lazy_reads=3850 nt_full=21995 nt_lazy=3830 no_reads=13 nt_no_reads=4 weak=18838 tie_fallback=0 cross=3071 violations=0
depth=3 parents=200 capped=5 rootterminal=0 forced=13 nodes=249526 static_leaves=222868 terminal=3879 full_reads=222868 lazy_reads=39634 nt_full=222515 nt_lazy=39550 no_reads=8 nt_no_reads=4 weak=191827 tie_fallback=4 cross=31588 violations=0
```

## grouped_minimax_rc1/results_elo_confirm_400.log

```
depth=1 parents=200 capped=0 rootterminal=0 forced=16 nodes=2282 static_leaves=2056 terminal=26 full_reads=2056 lazy_reads=556 nt_full=2042 nt_lazy=556 no_reads=73 nt_no_reads=57 weak=1433 tie_fallback=0 cross=430 violations=0
depth=2 parents=200 capped=0 rootterminal=0 forced=16 nodes=21310 static_leaves=18575 terminal=479 full_reads=18575 lazy_reads=4119 nt_full=18519 nt_lazy=4084 no_reads=16 nt_no_reads=8 weak=15006 tie_fallback=0 cross=3435 violations=0
depth=3 parents=200 capped=4 rootterminal=0 forced=16 nodes=204406 static_leaves=180494 terminal=4429 full_reads=180494 lazy_reads=35351 nt_full=180099 nt_lazy=35071 no_reads=11 nt_no_reads=6 weak=151421 tie_fallback=1 cross=29553 violations=0
```

## grouped_minimax_rc1/precomputed/stream_bench.cpp

```cpp
#include "src/search.hpp"
#include "src/scan_eval.hpp"
#include "src/position.hpp"
#include "src/movegen.hpp"
#include "src/board.hpp"
#include "src/bitboard.hpp"
#include <iostream>
#include <fstream>
#include <random>
#include <vector>
#include <array>
#include <algorithm>
#include <map>
#include <tuple>
#include <optional>
using namespace jass;using namespace std;using I=int64_t;
using Rep=tuple<Bitboard,Bitboard,Bitboard,Bitboard,Color>;
Rep rep(const Position&p){return {p.white_men(),p.black_men(),p.white_kings(),p.black_kings(),p.side_to_move()};}
int tempo(const Position& p){int t=9*popcount(p.black_men());for(Bitboard b=p.white_men();b;)t+=row_of(pop_lsb(b));for(Bitboard b=p.black_men();b;)t-=row_of(pop_lsb(b));return std::clamp(t,0,300);}
using Key=tuple<Bitboard,Bitboard,int,int,int,Color>;
Key key(const Position&p){return {scan_eval::pat_black(p),scan_eval::pat_white(p),popcount(p.white_kings()),popcount(p.black_kings()),tempo(p),p.side_to_move()};}
#include <chrono>
#include <ctime>
struct Leaf {Position p;Key k{};I raw=0,mg=0,eg=0;int score=0;bool terminal=false,known=false;};
struct Metrics {uint64_t nodes=0,static_leaves=0,terminal=0,reads=0,weak=0,cross=0;bool cap=false;};
struct Runner {const scan_eval::ScanWeights&w;const scan_eval::ScanEvalNetwork&net;Color root;size_t cap=5000;Metrics m;
 int eval(Leaf&x){if(!x.known){int v=net.evaluate_with_precomputed_extras(x.p,x.mg,x.eg);x.score=x.p.side_to_move()==root?v:-v;x.known=true;++m.reads;}return x.score;}
 bool better(Leaf&a,Leaf&b,bool maxnode){if(!a.terminal&&!b.terminal&&a.k==b.k){if(a.raw!=b.raw){++m.weak;return maxnode?a.raw>b.raw:a.raw<b.raw;}int t=get<4>(a.k);if((t==0||a.mg==b.mg)&&(t==300||a.eg==b.eg)){++m.weak;return false;}}
   ++m.cross;int x=eval(a),y=eval(b);return maxnode?x>y:x<y;}
 std::optional<int> terminal(const Position&p,const MoveList&ml,const vector<Rep>&h){if(ml.empty())return p.side_to_move()==root?-30000:30000;if(p.halfmove_clock()>=FIFTY_MOVE_PLIES||std::count(h.begin(),h.end(),rep(p))>=2)return 0;return nullopt;}
 int ref(const Position&p,int depth,vector<Rep>&h){if(m.nodes>=cap){m.cap=true;return 0;}++m.nodes;MoveList ml;generate_legal_moves(p,ml);auto t=terminal(p,ml,h);if(t){++m.terminal;return *t;}if(!depth){++m.static_leaves;++m.reads;int v=net.evaluate(p);return p.side_to_move()==root?v:-v;}bool mx=p.side_to_move()==root;int best=mx?INT32_MIN:INT32_MAX;h.push_back(rep(p));for(auto mv:ml){int v=ref(p.after(mv),depth-1,h);if(m.cap)break;best=mx?max(best,v):min(best,v);}h.pop_back();return best;}
 template<bool Pairwise> Leaf group(const Position&p,int depth,vector<Rep>&h){if(m.nodes>=cap){m.cap=true;return Leaf{p};}++m.nodes;MoveList ml;generate_legal_moves(p,ml);auto t=terminal(p,ml,h);if(t){++m.terminal;Leaf l{p};l.score=*t;l.terminal=l.known=true;return l;}if(!depth){++m.static_leaves;Leaf x{p};x.k=key(p);std::array<float,scan_eval::NUM_EXTRAS> ext{};scan_eval::compute_extras(p,ext);for(size_t j=0;j<ext.size();++j){I y=I(ext[j]);x.mg+=I(w.ext_mg[j])*y;x.eg+=I(w.ext_eg[j])*y;}int T=tempo(p);x.raw=(root==Color::White?-1:1)*(I(T)*x.mg+I(300-T)*x.eg);return x;}
  bool mx=p.side_to_move()==root;vector<Leaf> groups;optional<Leaf> terms,first,linearbest;h.push_back(rep(p));for(auto mv:ml){Leaf x=group<Pairwise>(p.after(mv),depth-1,h);if(m.cap)break;
   if constexpr(Pairwise){if(!linearbest||better(x,*linearbest,mx))linearbest=move(x);continue;}
   if(x.terminal){if(!terms||better(x,*terms,mx))terms=move(x);continue;}
   if(!first){first=move(x);continue;}
   if(first->k==x.k){if(better(x,*first,mx))first=move(x);continue;}
   auto it=find_if(groups.begin(),groups.end(),[&](const Leaf& l){return l.k==x.k;});if(it==groups.end())groups.push_back(move(x));else if(better(x,*it,mx))*it=move(x);
  }h.pop_back();if(m.cap)return Leaf{p};if constexpr(Pairwise){if(!linearbest)throw 2;return move(*linearbest);}optional<Leaf> best=move(terms);if(first&&(!best||better(*first,*best,mx)))best=move(first);for(auto& x:groups){if(!best||better(x,*best,mx))best=move(x);}if(!best)throw 2;return move(*best);
 }
};
struct TRow {double cpu[3]{},wall[3]{};uint64_t nodes=0,reads[3]{};int completed=0,capped=0;};
int main(int argc,char**argv){string e;auto w=scan_eval::load_scan_weights(argv[1],&e);if(!w||w->scale!=1000||w->fm_rank!=0||scan_eval::KING_AWARE_PATTERNS)return 2;const auto net=scan_eval::ScanEvalNetwork(*w);ifstream f(argv[2]);int N;f>>N;int depth=argc>3?atoi(argv[3]):3;TRow tr;double times[2]{};uint64_t verified=0;int repeats=6;const int orders[6][3]={{0,1,2},{1,2,0},{2,0,1},{0,2,1},{2,1,0},{1,0,2}};
 for(int a=0;a<N;++a){unsigned seed;int op,nm,id,ow;string expected;f>>seed>>op>>nm>>id>>ow>>expected;mt19937 rng(seed);Position p=Position::start_position();vector<Rep>h;for(int z=0;z<op;++z){MoveList ml;generate_legal_moves(p,ml);if(ml.empty())throw 5;h.push_back(rep(p));p=p.after(ml[rng()%ml.size()]);}for(int j=0;j<nm;++j){int from,to,ncap,prom;uint64_t capv;f>>from>>to>>ncap>>prom>>capv;Move m; m.from=Square(from);m.to=Square(to);m.num_captures=ncap;m.promotes=prom;m.captured=capv;MoveList ml;generate_legal_moves(p,ml);if(find(ml.begin(),ml.end(),m)==ml.end())throw 6;h.push_back(rep(p));p=p.after(m);}auto want=Position::from_fen(expected);if(!want||rep(p)!=rep(*want))throw 7;
  for(int repi=0;repi<repeats;++repi){int val[3]{};Metrics stats[3];double cpu[3],wall[3];for(int it=0;it<3;++it){int arm=orders[(repi+a)%6][it];Runner rr{*w,net,p.side_to_move()};auto st=chrono::steady_clock::now();auto t=clock();if(arm==0)val[arm]=rr.ref(p,depth,h);else {auto l=arm==1?rr.group<false>(p,depth,h):rr.group<true>(p,depth,h);if(!rr.m.cap)val[arm]=rr.eval(l);}cpu[arm]=1000.0*(clock()-t)/CLOCKS_PER_SEC;wall[arm]=chrono::duration<double,milli>(chrono::steady_clock::now()-st).count();stats[arm]=rr.m;}
   for(int arm=1;arm<3;++arm){if(stats[0].cap!=stats[arm].cap||stats[0].nodes!=stats[arm].nodes||stats[0].static_leaves!=stats[arm].static_leaves||stats[0].terminal!=stats[arm].terminal){cerr<<"topology mismatch";return 8;}}
   if(stats[0].cap){if(repi==0)++tr.capped;}else{if(val[0]!=val[1]||val[0]!=val[2]){cerr<<"score mismatch "<<id<<" "<<val[0]<<" "<<val[1]<<" "<<val[2];return 9;}++verified;if(repi==0){++tr.completed;tr.nodes+=stats[0].nodes;for(int arm=0;arm<3;++arm)tr.reads[arm]+=stats[arm].reads;}}
   for(int arm=0;arm<3;++arm){tr.cpu[arm]+=cpu[arm];tr.wall[arm]+=wall[arm];}
   cout<<"ROW "<<a<<" "<<repi<<" "<<stats[0].cap<<" "<<stats[0].nodes;for(int arm=0;arm<3;++arm)cout<<" "<<stats[arm].reads;for(int arm=0;arm<3;++arm)cout<<" "<<cpu[arm];cout<<'\n';
  }
 }
 cout<<"TOTAL depth="<<depth<<" completed="<<tr.completed<<" cap="<<tr.capped<<" unique_nodes="<<tr.nodes<<" full="<<tr.reads[0]<<" group="<<tr.reads[1]<<" pairwise="<<tr.reads[2]<<" refcpu="<<tr.cpu[0]<<" groupcpu="<<tr.cpu[1]<<" paircpu="<<tr.cpu[2]<<" group_ratio="<<tr.cpu[1]/tr.cpu[0]<<" pair_ratio="<<tr.cpu[2]/tr.cpu[0]<<" verified="<<verified<<" repeats="<<repeats<<endl;
}
```

## grouped_minimax_rc1/precomputed/stream_sparse.cpp

```cpp
#include "src/search.hpp"
#include "src/scan_eval.hpp"
#include "src/position.hpp"
#include "src/movegen.hpp"
#include "src/board.hpp"
#include "src/bitboard.hpp"
#include <iostream>
#include <fstream>
#include <random>
#include <vector>
#include <array>
#include <algorithm>
#include <map>
#include <tuple>
#include <optional>
using namespace jass;using namespace std;using I=int64_t;
using Rep=tuple<Bitboard,Bitboard,Bitboard,Bitboard,Color>;
Rep rep(const Position&p){return {p.white_men(),p.black_men(),p.white_kings(),p.black_kings(),p.side_to_move()};}
constexpr auto row_masks=[](){array<Bitboard,4> a{};for(int s=1;s<=50;++s)for(int j=0;j<4;++j)if(row_of(Square(s))&(1<<j))a[j]|=square_bb(Square(s));return a;}();
int sumrow(Bitboard b){return popcount(b&row_masks[0])+2*popcount(b&row_masks[1])+4*popcount(b&row_masks[2])+8*popcount(b&row_masks[3]);}
int tempo(const Position& p){return std::clamp(9*popcount(p.black_men())+sumrow(p.white_men())-sumrow(p.black_men()),0,300);}
using Key=pair<Bitboard,Bitboard>;
// 50 occupied bits + 5 king-count bits per color; trait is one bit.
// Occupancy fixes tempo in this tested configuration, so the two-word key
// is injective for the previous tuple. Static leaves at a fixed depth same trait.
Key key(const Position&p){return {scan_eval::pat_black(p)|(Bitboard(popcount(p.black_kings()))<<50),scan_eval::pat_white(p)|(Bitboard(popcount(p.white_kings()))<<50)|(Bitboard(p.side_to_move()==Color::White)<<55)};}
#include <chrono>
#include <ctime>
struct Leaf {Position p;Key k{};I raw=0,mg=0,eg=0;int T=0,score=0;bool terminal=false,known=false;};
struct Metrics {uint64_t nodes=0,static_leaves=0,terminal=0,reads=0,weak=0,cross=0;bool cap=false;};
struct Runner {const scan_eval::ScanWeights&w;const scan_eval::ScanEvalNetwork&net;Color root;size_t cap=5000;Metrics m;
 int eval(Leaf&x){if(!x.known){int v=net.evaluate_with_precomputed_extras(x.p,x.mg,x.eg);x.score=x.p.side_to_move()==root?v:-v;x.known=true;++m.reads;}return x.score;}
 bool better(Leaf&a,Leaf&b,bool maxnode){if(!a.terminal&&!b.terminal&&a.k==b.k){if(a.raw!=b.raw){++m.weak;return maxnode?a.raw>b.raw:a.raw<b.raw;}int t=a.T;if((t==0||a.mg==b.mg)&&(t==300||a.eg==b.eg)){++m.weak;return false;}}
   ++m.cross;int x=eval(a),y=eval(b);return maxnode?x>y:x<y;}
 std::optional<int> terminal(const Position&p,const MoveList&ml,const vector<Rep>&h){if(ml.empty())return p.side_to_move()==root?-30000:30000;if(p.halfmove_clock()>=FIFTY_MOVE_PLIES||std::count(h.begin(),h.end(),rep(p))>=2)return 0;return nullopt;}
 int ref(const Position&p,int depth,vector<Rep>&h){if(m.nodes>=cap){m.cap=true;return 0;}++m.nodes;MoveList ml;generate_legal_moves(p,ml);auto t=terminal(p,ml,h);if(t){++m.terminal;return *t;}if(!depth){++m.static_leaves;++m.reads;int v=net.evaluate(p);return p.side_to_move()==root?v:-v;}bool mx=p.side_to_move()==root;int best=mx?INT32_MIN:INT32_MAX;h.push_back(rep(p));for(auto mv:ml){int v=ref(p.after(mv),depth-1,h);if(m.cap)break;best=mx?max(best,v):min(best,v);}h.pop_back();return best;}
 template<bool Pairwise> Leaf group(const Position&p,int depth,vector<Rep>&h){if(m.nodes>=cap){m.cap=true;return Leaf{p};}++m.nodes;MoveList ml;generate_legal_moves(p,ml);auto t=terminal(p,ml,h);if(t){++m.terminal;Leaf l{p};l.score=*t;l.terminal=l.known=true;return l;}if(!depth){++m.static_leaves;Leaf x{p};x.k=key(p);std::array<float,scan_eval::NUM_EXTRAS> ext{};scan_eval::compute_extras(p,ext);// Sparse king-PST contributions identical to the native evaluator;
    // only actual kings contribute to the first 100 extras.
    for(Bitboard b=p.black_kings();b;){size_t j=square_to_bit(pop_lsb(b));x.mg+=w.ext_mg[j];x.eg+=w.ext_eg[j];}
    for(Bitboard b=p.white_kings();b;){size_t j=50+square_to_bit(pop_lsb(b));x.mg+=w.ext_mg[j];x.eg+=w.ext_eg[j];}
    for(size_t j=100;j<ext.size();++j){I y=I(ext[j]);x.mg+=I(w.ext_mg[j])*y;x.eg+=I(w.ext_eg[j])*y;}
    x.T=tempo(p);x.raw=(root==Color::White?-1:1)*(I(x.T)*x.mg+I(300-x.T)*x.eg);return x;}
  bool mx=p.side_to_move()==root;vector<Leaf> groups;optional<Leaf> terms,first,linearbest;h.push_back(rep(p));for(auto mv:ml){Leaf x=group<Pairwise>(p.after(mv),depth-1,h);if(m.cap)break;
   if constexpr(Pairwise){if(!linearbest||better(x,*linearbest,mx))linearbest=move(x);continue;}
   if(x.terminal){if(!terms||better(x,*terms,mx))terms=move(x);continue;}
   if(!first){first=move(x);continue;}
   if(first->k==x.k){if(better(x,*first,mx))first=move(x);continue;}
   auto it=find_if(groups.begin(),groups.end(),[&](const Leaf& l){return l.k==x.k;});if(it==groups.end())groups.push_back(move(x));else if(better(x,*it,mx))*it=move(x);
  }h.pop_back();if(m.cap)return Leaf{p};if constexpr(Pairwise){if(!linearbest)throw 2;return move(*linearbest);}optional<Leaf> best=move(terms);if(first&&(!best||better(*first,*best,mx)))best=move(first);for(auto& x:groups){if(!best||better(x,*best,mx))best=move(x);}if(!best)throw 2;return move(*best);
 }
};
struct TRow {double cpu[3]{},wall[3]{};uint64_t nodes=0,reads[3]{};int completed=0,capped=0;};
int main(int argc,char**argv){string e;auto w=scan_eval::load_scan_weights(argv[1],&e);if(!w||w->scale!=1000||w->fm_rank!=0||scan_eval::KING_AWARE_PATTERNS)return 2;const auto net=scan_eval::ScanEvalNetwork(*w);ifstream f(argv[2]);int N;f>>N;int depth=argc>3?atoi(argv[3]):3;TRow tr;double times[2]{};uint64_t verified=0;int repeats=6;const int orders[6][3]={{0,1,2},{1,2,0},{2,0,1},{0,2,1},{2,1,0},{1,0,2}};
 for(int a=0;a<N;++a){unsigned seed;int op,nm,id,ow;string expected;f>>seed>>op>>nm>>id>>ow>>expected;mt19937 rng(seed);Position p=Position::start_position();vector<Rep>h;for(int z=0;z<op;++z){MoveList ml;generate_legal_moves(p,ml);if(ml.empty())throw 5;h.push_back(rep(p));p=p.after(ml[rng()%ml.size()]);}for(int j=0;j<nm;++j){int from,to,ncap,prom;uint64_t capv;f>>from>>to>>ncap>>prom>>capv;Move m; m.from=Square(from);m.to=Square(to);m.num_captures=ncap;m.promotes=prom;m.captured=capv;MoveList ml;generate_legal_moves(p,ml);if(find(ml.begin(),ml.end(),m)==ml.end())throw 6;h.push_back(rep(p));p=p.after(m);}auto want=Position::from_fen(expected);if(!want||rep(p)!=rep(*want))throw 7;
  for(int repi=0;repi<repeats;++repi){int val[3]{};Metrics stats[3];double cpu[3],wall[3];for(int it=0;it<3;++it){int arm=orders[(repi+a)%6][it];Runner rr{*w,net,p.side_to_move()};auto st=chrono::steady_clock::now();auto t=clock();if(arm==0)val[arm]=rr.ref(p,depth,h);else {auto l=arm==1?rr.group<false>(p,depth,h):rr.group<true>(p,depth,h);if(!rr.m.cap)val[arm]=rr.eval(l);}cpu[arm]=1000.0*(clock()-t)/CLOCKS_PER_SEC;wall[arm]=chrono::duration<double,milli>(chrono::steady_clock::now()-st).count();stats[arm]=rr.m;}
   for(int arm=1;arm<3;++arm){if(stats[0].cap!=stats[arm].cap||stats[0].nodes!=stats[arm].nodes||stats[0].static_leaves!=stats[arm].static_leaves||stats[0].terminal!=stats[arm].terminal){cerr<<"topology mismatch";return 8;}}
   if(stats[0].cap){if(repi==0)++tr.capped;}else{if(val[0]!=val[1]||val[0]!=val[2]){cerr<<"score mismatch "<<id<<" "<<val[0]<<" "<<val[1]<<" "<<val[2];return 9;}++verified;if(repi==0){++tr.completed;tr.nodes+=stats[0].nodes;for(int arm=0;arm<3;++arm)tr.reads[arm]+=stats[arm].reads;}}
   for(int arm=0;arm<3;++arm){tr.cpu[arm]+=cpu[arm];tr.wall[arm]+=wall[arm];}
   cout<<"ROW "<<a<<" "<<repi<<" "<<stats[0].cap<<" "<<stats[0].nodes;for(int arm=0;arm<3;++arm)cout<<" "<<stats[arm].reads;for(int arm=0;arm<3;++arm)cout<<" "<<cpu[arm];cout<<'\n';
  }
 }
 cout<<"TOTAL depth="<<depth<<" completed="<<tr.completed<<" cap="<<tr.capped<<" unique_nodes="<<tr.nodes<<" full="<<tr.reads[0]<<" group="<<tr.reads[1]<<" pairwise="<<tr.reads[2]<<" refcpu="<<tr.cpu[0]<<" groupcpu="<<tr.cpu[1]<<" paircpu="<<tr.cpu[2]<<" group_ratio="<<tr.cpu[1]/tr.cpu[0]<<" pair_ratio="<<tr.cpu[2]/tr.cpu[0]<<" verified="<<verified<<" repeats="<<repeats<<endl;
}
```

## grouped_minimax_rc1/holdout/make_holdout.py

```python
import json,pathlib,random
root=pathlib.Path('../..');rng=random.Random(28122026)
for name in ['elo_400','elo_confirm_400']:
 p=root/name;pool=json.loads((p/'openings.json').read_text()); old=(root/'homogeneous_minimax_rc1'/f'roots_{name}.txt').read_text().splitlines();i=1;seen=set();
 while i<len(old):
  sd,op,nm,oid,ow,fen=old[i].split();seen.add(int(oid));i+=1+int(nm)
 candidates={'end':[],'mid':[]}
 for f in p.glob('games_*.jsonl'):
  for line in f.open():
   g=json.loads(line);op=pool[g['id']];b={};parts=op['state'].split()[-1].split(':');trait=parts[0]
   if g['id'] in seen:continue
   for side in parts[1:]:
    for v in side[1:].split(','):
     if v:b[int(v[1:] if v.startswith('K') else v)]=(side[0],v.startswith('K'))
   for i,m in enumerate(g['moves']):
    if len(b)<=24 and (len(b)>12 or any(k for c,k in b.values())):
     fen=trait+':'+':'.join(c+','.join(('K' if k else '')+str(s) for s,(x,k) in sorted(b.items()) if x==c) for c in ('W','B'));candidates['end' if len(b)<=12 else 'mid'].append((g,op,i,fen))
    f0,t,nc,prom,mask=map(int,m[1].split());c,k=b.pop(f0);caps=[sq for sq in range(1,51) if mask>>(sq-1)&1];assert len(caps)==nc and all(b[sq][0]!=c for sq in caps)
    for sq in caps:del b[sq]
    b[t]=(c,k or bool(prom));trait='B' if trait=='W' else 'W'
   assert len(b)>0 or not b
 # Independent games from initial sample and between phases. No scores used.
 for phase in ('end','mid'):
  rng.shuffle(candidates[phase]);out=[]
  for g,op,i,fen in candidates[phase]:
   key=g['id']
   if key in seen:continue
   seen.add(key);out.append((g,op,i,fen))
   if len(out)==25:break
  with open(f'roots_{name}_{phase}.txt','w') as f:
   f.write(str(len(out))+'\n')
   for g,op,i,fen in out:
    f.write(f"{op['seed']} {op['plies']} {i} {g['id']} {int(g['opt_white'])} {fen}\n")
    for m in g['moves'][:i]:f.write(m[1]+'\n')
  print(name,phase,'eligible',len(candidates[phase]),'sample',len(out))
```

## grouped_minimax_rc1/holdout/roots.log

```
elo_400 end eligible 2429 sample 25
elo_400 mid eligible 4346 sample 25
elo_confirm_400 end eligible 1465 sample 25
elo_confirm_400 mid eligible 3044 sample 14
```

## grouped_minimax_rc1/timing_2_elo_400.log

```
TOTAL depth=3 completed=195 cap=5 unique_nodes=249526 full=222868 lazy=39635 refcpu=650.043 groupcpu=815.118 ratio=1.25394 wall_ratio=1.25188 verified=780 repeats=4
```

## grouped_minimax_rc1/timing_2_elo_confirm_400.log

```
TOTAL depth=3 completed=196 cap=4 unique_nodes=204406 full=180494 lazy=35351 refcpu=569.756 groupcpu=651.01 ratio=1.14261 wall_ratio=1.13956 verified=784 repeats=4
```

## grouped_minimax_rc1/timing_3_elo_confirm_400.log

```
TOTAL depth=3 completed=196 cap=4 unique_nodes=204406 full=180494 lazy=35351 refcpu=721.672 groupcpu=785.932 ratio=1.08904 wall_ratio=1.08666 verified=784 repeats=4
```

## grouped_minimax_rc1/timing_3_elo_400.log

```
TOTAL depth=3 completed=195 cap=5 unique_nodes=249526 full=222868 lazy=39635 refcpu=782.45 groupcpu=978.247 ratio=1.25024 wall_ratio=1.24476 verified=780 repeats=4
```

## grouped_minimax_rc1/precomputed/timing_2_elo_400.log

```
TOTAL depth=3 completed=195 cap=5 unique_nodes=249526 full=222868 group=39635 pairwise=93850 refcpu=1571.46 groupcpu=1662.6 paircpu=1717.29 group_ratio=1.058 pair_ratio=1.0928 verified=1170 repeats=6
```

## grouped_minimax_rc1/precomputed/timing_2_elo_confirm_400.log

```
TOTAL depth=3 completed=196 cap=4 unique_nodes=204406 full=180494 group=35351 pairwise=82813 refcpu=1062.71 groupcpu=1138.98 paircpu=1144.66 group_ratio=1.07177 pair_ratio=1.07711 verified=1176 repeats=6
```

## grouped_minimax_rc1/precomputed/timing_3_elo_confirm_400.log

```
TOTAL depth=3 completed=196 cap=4 unique_nodes=204406 full=180494 group=35351 pairwise=82813 refcpu=793.964 groupcpu=934.034 paircpu=954.085 group_ratio=1.17642 pair_ratio=1.20167 verified=1176 repeats=6
```

## grouped_minimax_rc1/precomputed/timing_3_elo_400.log

```
TOTAL depth=3 completed=195 cap=5 unique_nodes=249526 full=222868 group=39635 pairwise=93850 refcpu=1444.73 groupcpu=1632.6 paircpu=1674.74 group_ratio=1.13004 pair_ratio=1.15921 verified=1170 repeats=6
```

## grouped_minimax_rc1/precomputed/sparse_2_elo_confirm_400.log

```
TOTAL depth=3 completed=196 cap=4 unique_nodes=204406 full=180494 group=35351 pairwise=82813 refcpu=981.759 groupcpu=879.901 paircpu=931.633 group_ratio=0.896249 pair_ratio=0.948943 verified=1176 repeats=6
```

## grouped_minimax_rc1/precomputed/sparse_3_elo_confirm_400.log

```
TOTAL depth=3 completed=196 cap=4 unique_nodes=204406 full=180494 group=35351 pairwise=82813 refcpu=1340.63 groupcpu=1153.31 paircpu=1233.88 group_ratio=0.86028 pair_ratio=0.920379 verified=1176 repeats=6
```

## grouped_minimax_rc1/precomputed/sparse_3_elo_400.log

```
TOTAL depth=3 completed=195 cap=5 unique_nodes=249526 full=222868 group=39635 pairwise=93850 refcpu=1406.42 groupcpu=1255.18 paircpu=1265.78 group_ratio=0.892469 pair_ratio=0.900003 verified=1170 repeats=6
```

## grouped_minimax_rc1/precomputed/sparse_2_elo_400.log

```
TOTAL depth=3 completed=195 cap=5 unique_nodes=249526 full=222868 group=39635 pairwise=93850 refcpu=1371.71 groupcpu=1207.32 paircpu=1297.95 group_ratio=0.880156 pair_ratio=0.946229 verified=1170 repeats=6
```

## grouped_minimax_rc1/holdout/h4_3_elo_400_mid.log

```
TOTAL depth=4 completed=19 cap=6 unique_nodes=32918 full=27199 group=26922 pairwise=27102 refcpu=330.722 groupcpu=454.414 paircpu=384.174 group_ratio=1.37401 pair_ratio=1.16162 verified=114 repeats=6
```

## grouped_minimax_rc1/holdout/h3_3_elo_confirm_400_mid.log

```
TOTAL depth=3 completed=14 cap=0 unique_nodes=4617 full=3912 group=3912 pairwise=3912 refcpu=11.547 groupcpu=13.04 paircpu=16.985 group_ratio=1.1293 pair_ratio=1.47094 verified=84 repeats=6
```

## grouped_minimax_rc1/holdout/h3_3_elo_400_end.log

```
TOTAL depth=3 completed=24 cap=1 unique_nodes=17831 full=15958 group=3952 pairwise=6925 refcpu=130.857 groupcpu=123.849 paircpu=127.86 group_ratio=0.946445 pair_ratio=0.977097 verified=144 repeats=6
```

## grouped_minimax_rc1/holdout/h3_2_elo_400_end.log

```
TOTAL depth=3 completed=24 cap=1 unique_nodes=17831 full=15958 group=3952 pairwise=6925 refcpu=470.922 groupcpu=373.923 paircpu=434.878 group_ratio=0.794023 pair_ratio=0.923461 verified=144 repeats=6
```

## grouped_minimax_rc1/holdout/h3_2_elo_confirm_400_end.log

```
TOTAL depth=3 completed=25 cap=0 unique_nodes=13179 full=11354 group=4923 pairwise=9076 refcpu=77.363 groupcpu=72.318 paircpu=68.332 group_ratio=0.934788 pair_ratio=0.883265 verified=150 repeats=6
```

## grouped_minimax_rc1/holdout/h3_2_elo_400_mid.log

```
TOTAL depth=3 completed=25 cap=0 unique_nodes=11106 full=9475 group=9369 pairwise=9449 refcpu=35.329 groupcpu=42.858 paircpu=41.601 group_ratio=1.21311 pair_ratio=1.17753 verified=150 repeats=6
```

## grouped_minimax_rc1/holdout/h3_3_elo_400_mid.log

```
TOTAL depth=3 completed=25 cap=0 unique_nodes=11106 full=9475 group=9369 pairwise=9449 refcpu=42.057 groupcpu=78.917 paircpu=67.978 group_ratio=1.87643 pair_ratio=1.61633 verified=150 repeats=6
```

## grouped_minimax_rc1/holdout/h3_3_elo_confirm_400_end.log

```
TOTAL depth=3 completed=25 cap=0 unique_nodes=13179 full=11354 group=4923 pairwise=9076 refcpu=66.876 groupcpu=49.752 paircpu=59.154 group_ratio=0.743944 pair_ratio=0.884533 verified=150 repeats=6
```

## grouped_minimax_rc1/holdout/h4_2_elo_400_end.log

```
TOTAL depth=4 completed=15 cap=10 unique_nodes=7325 full=5835 group=3391 pairwise=5215 refcpu=435.116 groupcpu=406.655 paircpu=438.785 group_ratio=0.93459 pair_ratio=1.00843 verified=90 repeats=6
```

## grouped_minimax_rc1/holdout/h4_2_elo_confirm_400_mid.log

```
TOTAL depth=4 completed=12 cap=2 unique_nodes=16899 full=13932 group=13869 pairwise=13925 refcpu=51.611 groupcpu=68.24 paircpu=108.575 group_ratio=1.3222 pair_ratio=2.10372 verified=72 repeats=6
```

## grouped_minimax_rc1/holdout/h4_3_elo_confirm_400_end.log

```
TOTAL depth=4 completed=19 cap=6 unique_nodes=23611 full=20214 group=8914 pairwise=13838 refcpu=485.283 groupcpu=383.002 paircpu=466.178 group_ratio=0.789234 pair_ratio=0.960631 verified=114 repeats=6
```

## grouped_minimax_rc1/holdout/h4_2_elo_400_mid.log

```
TOTAL depth=4 completed=19 cap=6 unique_nodes=32918 full=27199 group=26922 pairwise=27102 refcpu=165.733 groupcpu=186.91 paircpu=179.436 group_ratio=1.12778 pair_ratio=1.08268 verified=114 repeats=6
```

## grouped_minimax_rc1/holdout/h4_2_elo_confirm_400_end.log

```
TOTAL depth=4 completed=19 cap=6 unique_nodes=23611 full=20214 group=8914 pairwise=13838 refcpu=208.691 groupcpu=180.721 paircpu=215.167 group_ratio=0.865974 pair_ratio=1.03103 verified=114 repeats=6
```

## grouped_minimax_rc1/holdout/h4_3_elo_confirm_400_mid.log

```
TOTAL depth=4 completed=12 cap=2 unique_nodes=16899 full=13932 group=13869 pairwise=13925 refcpu=64.165 groupcpu=97.776 paircpu=96.109 group_ratio=1.52382 pair_ratio=1.49784 verified=72 repeats=6
```

## grouped_minimax_rc1/holdout/h3_2_elo_confirm_400_mid.log

```
TOTAL depth=3 completed=14 cap=0 unique_nodes=4617 full=3912 group=3912 pairwise=3912 refcpu=9.69 groupcpu=11.88 paircpu=16.521 group_ratio=1.22601 pair_ratio=1.70495 verified=84 repeats=6
```

## grouped_minimax_rc1/holdout/h4_3_elo_400_end.log

```
TOTAL depth=4 completed=15 cap=10 unique_nodes=7325 full=5835 group=3391 pairwise=5215 refcpu=286.905 groupcpu=242.607 paircpu=284.523 group_ratio=0.8456 pair_ratio=0.991698 verified=90 repeats=6
```
