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
struct Anchor{I mg=0,eg=0;int t=0,score=0;};
struct Metrics {uint64_t nodes=0,static_leaves=0,terminal=0,reads=0,anchor_hits=0,lo_cert=0,hi_cert=0,exact_cert=0,cutoffs=0;bool cap=false;};
struct Runner {const scan_eval::ScanWeights&w;const scan_eval::ScanEvalNetwork&net;Color root;bool cert=false;size_t cap=5000;Metrics m;struct Entry{Key key{};Anchor val{};bool valid=false;};array<Entry,64> cache{};
 optional<int> term(const Position&p,const MoveList&ml,const vector<Rep>&h){if(ml.empty())return p.side_to_move()==root?-30000:30000;if(p.halfmove_clock()>=FIFTY_MOVE_PLIES||std::count(h.begin(),h.end(),rep(p))>=1)return 0;return nullopt;}
 Anchor extra(const Position&p){Anchor x;array<float,scan_eval::NUM_EXTRAS> ext{};scan_eval::compute_extras(p,ext);
 for(Bitboard b=p.black_kings();b;){size_t j=square_to_bit(pop_lsb(b));x.mg+=w.ext_mg[j];x.eg+=w.ext_eg[j];}for(Bitboard b=p.white_kings();b;){size_t j=50+square_to_bit(pop_lsb(b));x.mg+=w.ext_mg[j];x.eg+=w.ext_eg[j];}for(size_t j=100;j<ext.size();++j){I y=I(ext[j]);x.mg+=I(w.ext_mg[j])*y;x.eg+=I(w.ext_eg[j])*y;}x.t=tempo(p);return x;}
 int abs_score(const Position&p,optional<Anchor> ex){++m.reads;int v=ex?net.evaluate_with_precomputed_extras(p,ex->mg,ex->eg):net.evaluate(p);return p.side_to_move()==root?v:-v;}
 int leaf(const Position&p,int a,int b){++m.static_leaves;if(!cert)return clamp(abs_score(p,nullopt),a,b);const auto k=key(p);auto x=extra(p);auto& slot=cache[((k.first*0x9e3779b97f4a7c15ULL)^(k.second*0xc2b2ae3d27d4eb4fULL))>>58];
  if(slot.valid&&slot.key==k){++m.anchor_hits;const auto& y=slot.val;if(x.t!=y.t)throw 2;I z=(root==Color::White?-1:1)*(I(x.t)*(x.mg-y.mg)+I(300-x.t)*(x.eg-y.eg));
    if((x.t==0||x.mg==y.mg)&&(x.t==300||x.eg==y.eg)){++m.exact_cert;return clamp(y.score,a,b);}I lo=0,hi=0;const I D=3*I(w.scale);if(z>0)hi=(z+1+D-1)/D;else if(z<0)lo=-((-z+1+D-1)/D);else{lo=-1;hi=1;}
    if(y.score+hi<=a){++m.lo_cert;return a;}if(y.score+lo>=b){++m.hi_cert;return b;}
  }
  x.score=abs_score(p,x);slot={k,x,true};return clamp(x.score,a,b);
 }
 int ab(const Position&p,int depth,int a,int b,vector<Rep>&h){if(m.nodes>=cap){m.cap=true;return 0;}++m.nodes;MoveList ml;generate_legal_moves(p,ml);auto t=term(p,ml,h);if(t){++m.terminal;return clamp(*t,a,b);}if(!depth)return leaf(p,a,b);bool mx=p.side_to_move()==root;h.push_back(rep(p));for(auto mv:ml){int v=ab(p.after(mv),depth-1,a,b,h);if(m.cap)break;if(mx)a=max(a,v);else b=min(b,v);if(a>=b){++m.cutoffs;break;}}
 h.pop_back();return mx?a:b;
 }
 pair<int,int> run(const Position&p,int depth,vector<Rep>&h){++m.nodes;MoveList ml;generate_legal_moves(p,ml);auto t=term(p,ml,h);if(t)return {*t,-1};int a=-32000,b=32000,best=-1;h.push_back(rep(p));int i=0;for(auto mv:ml){int v=ab(p.after(mv),depth-1,a,b,h);if(m.cap)break;if(v>a){a=v;best=i;}++i;}h.pop_back();return {a,best};}
};
constexpr int IBOUND=32000;
struct BoundResult{int lo=-IBOUND,hi=IBOUND;int8_t c0=0,c1=50;bool exact()const{return lo==hi;}bool answers(int a,int b)const{return exact()||hi<=a||lo>=b;}};
using TKey=tuple<Rep,int,int,int>; // exact board/trait, halfmove, depth, history intern id
struct Tagged {
 const scan_eval::ScanWeights&w;const scan_eval::ScanEvalNetwork&net;Color root;size_t cap=20000;bool capped=false;
 uint64_t nodes=0,reads=0,cert=0,exact_cert=0,tt_exact=0,tt_lower=0,tt_upper=0,stores_exact=0,stores_lower=0,stores_upper=0,stores_both=0,cutoffs=0;
 struct Entry{Key key{};Anchor val{};bool valid=false;};array<Entry,64> cache{};
 map<pair<int,Rep>,int> intern;map<vector<Rep>,int> canon;vector<const vector<Rep>*> by_id{nullptr};struct TTBucket{array<BoundResult,8> r{};array<int8_t,8> origin{};int used=0,next=0;};map<TKey,TTBucket> tt;bool clock_cert=false;uint64_t cross_hits=0,clock_width=0,clock_stores=0;int next_id=1,canon_next=1;
 int intern_count(vector<Rep> k){if(k.empty())return 0;auto [it,ins]=canon.emplace(move(k),canon_next);if(ins){++canon_next;by_id.push_back(&it->first);}return it->second;}
 int advance(int id,const Rep&r){vector<Rep> k=id?*by_id[id]:vector<Rep>{};auto it=lower_bound(k.begin(),k.end(),r);if(it!=k.end()&&*it==r)return id;k.insert(it,r);return intern_count(move(k));}
 uint64_t projection_queries=0,projection_dropped=0,projection_entries=0;
 int project(int id,const Position&p,int depth){if(!id)return 0;const auto& k=*by_id[id];vector<Rep> keep;bool drop=false;++projection_queries;
 for(size_t i=0;i<k.size();){size_t j=i+1;while(j<k.size()&&k[j]==k[i])++j;const auto& [wm,bm,wk,bk,c]=k[i];int dw=popcount(wk&~p.white_kings()),db=popcount(bk&~p.black_kings());int t;
 if(c==p.side_to_move())t=2*max(dw,db);else{int m=p.side_to_move()==Color::White?dw:db;int o=p.side_to_move()==Color::White?db:dw;t=2*max({0,o,m-1})+1;}
 int kcount=int(j-i), earliest=t;++projection_entries;
 if(earliest>depth){drop=true;++projection_dropped;}else for(size_t z=i;z<j;++z)keep.push_back(k[z]);i=j;
 }
 return drop?intern_count(move(keep)):id;
 }
 int count_id(int id,const Rep&r){if(!id)return 0;const auto& k=*by_id[id];auto p=equal_range(k.begin(),k.end(),r);return int(p.second-p.first);}
 bool reversible(const Position&p,const Move&m){return !m.num_captures&&!m.promotes&&bool((p.white_kings()|p.black_kings())&square_bb(m.from));}
 int canonical(const Position&p,const vector<Rep>&h){
  vector<Rep> k;for(auto it=h.rbegin();it!=h.rend();++it){const auto&[wm,bm,wk,bk,c]=*it;
   if(wm!=p.white_men()||bm!=p.black_men()||popcount(wk)!=popcount(p.white_kings())||popcount(bk)!=popcount(p.black_kings()))break;
   k.push_back(*it);
  }
  sort(k.begin(),k.end());size_t out=0;for(size_t i=0;i<k.size();){size_t j=i+1;while(j<k.size()&&k[j]==k[i])++j;const Rep r=k[i];k[out++]=r;i=j;}k.resize(out);
  return intern_count(move(k));
 }
 int push_id(int parent,const Rep&r){auto k=make_pair(parent,r);auto [it,ins]=intern.emplace(k,next_id);if(ins)++next_id;return it->second;}
 int history_id(const vector<Rep>&h){int id=0;for(auto&r:h)id=push_id(id,r);return id;}
 Anchor extra(const Position&p){Anchor x;array<float,scan_eval::NUM_EXTRAS> ext{};scan_eval::compute_extras(p,ext);
 for(Bitboard b=p.black_kings();b;){size_t j=square_to_bit(pop_lsb(b));x.mg+=w.ext_mg[j];x.eg+=w.ext_eg[j];}for(Bitboard b=p.white_kings();b;){size_t j=50+square_to_bit(pop_lsb(b));x.mg+=w.ext_mg[j];x.eg+=w.ext_eg[j];}for(size_t j=100;j<ext.size();++j){I y=I(ext[j]);x.mg+=I(w.ext_mg[j])*y;x.eg+=I(w.ext_eg[j])*y;}x.t=tempo(p);return x;}
 BoundResult leaf(const Position&p,int a,int b){const auto k=key(p);auto x=extra(p);auto&slot=cache[((k.first*0x9e3779b97f4a7c15ULL)^(k.second*0xc2b2ae3d27d4eb4fULL))>>58];
  if(slot.valid&&slot.key==k){const auto& y=slot.val;if(x.t!=y.t)throw 2;I z=(root==Color::White?-1:1)*(I(x.t)*(x.mg-y.mg)+I(300-x.t)*(x.eg-y.eg));
    if((x.t==0||x.mg==y.mg)&&(x.t==300||x.eg==y.eg)){++exact_cert;return {y.score,y.score};}I lo=0,hi=0;const I D=3*I(w.scale);if(z>0)hi=(z+D)/D;else if(z<0)lo=-((-z+D)/D);else{lo=-1;hi=1;}
    BoundResult r{int(y.score+lo),int(y.score+hi)};if(r.answers(a,b)){++cert;return r;}
  }
  ++reads;int v=net.evaluate_with_precomputed_extras(p,x.mg,x.eg);x.score=p.side_to_move()==root?v:-v;slot={k,x,true};return {x.score,x.score};
 }

 void put(const TKey&k,const BoundResult&r,int c){if(r.lo>r.hi||r.c0>c||r.c1<c)throw 31;auto&b=tt[k];int i=b.next;b.r[i]=r;b.origin[i]=int8_t(c);b.next=(i+1)%8;b.used=min(8,b.used+1);++clock_stores;clock_width+=int(r.c1)-int(r.c0)+1;}
 BoundResult lift_clock(BoundResult r,bool rev){if(rev){r.c0=int8_t(max(0,int(r.c0)-1));r.c1=int8_t(min(49,int(r.c1)-1));}else{if(r.c0>0||r.c1<0)throw 32;r.c0=0;r.c1=49;}return r;}
 BoundResult ab(const Position&p,int depth,int a,int b,vector<Rep>&h,int hid){if(nodes>=cap){capped=true;return {};}++nodes;int c=p.halfmove_clock();if(c<0||c>50)throw 33;TKey k{rep(p),clock_cert?0:c,depth,project(hid,p,depth)};
  auto it=tt.find(k);if(it!=tt.end()){auto&v=it->second;for(int j=0;j<v.used;++j){int i=(v.next+7-j)%8;auto r=v.r[i];if(r.c0<=c&&c<=r.c1&&r.answers(a,b)){if(v.origin[i]!=c)++cross_hits;if(r.exact())++tt_exact;else if(r.lo>=b)++tt_lower;else ++tt_upper;return r;}}}
  MoveList ml;generate_legal_moves(p,ml);optional<int> t;bool only_clock=false;
  if(ml.empty())t=p.side_to_move()==root?-30000:30000;else if(count_id(hid,rep(p))>=1)t=0;else if(c>=FIFTY_MOVE_PLIES){t=0;only_clock=true;}
  if(t){BoundResult r{*t,*t};if(only_clock)r.c0=50;put(k,r,c);return r;}
  if(!depth){auto r=leaf(p,a,b);r.c1=49;if(!r.answers(a,b))throw 5;put(k,r,c);return r;}
  bool mx=p.side_to_move()==root;int a0=a,b0=b;BoundResult agg=mx?BoundResult{-IBOUND,-IBOUND}:BoundResult{IBOUND,IBOUND};agg.c1=49;
  int reversible_id=-1;for(auto mv:ml){int childid=0;bool rev=reversible(p,mv);if(rev){if(reversible_id<0)reversible_id=advance(hid,rep(p));childid=reversible_id;}
   auto r=lift_clock(ab(p.after(mv),depth-1,a,b,h,childid),rev);if(capped)break;if(!r.answers(a,b)||r.c0>c||r.c1<c)throw 34;
   if(mx){agg.lo=max(agg.lo,r.lo);agg.hi=max(agg.hi,r.hi);a=max(a,agg.lo);if(a>=b){agg=r;agg.hi=IBOUND;++cutoffs;break;}}
   else{agg.lo=min(agg.lo,r.lo);agg.hi=min(agg.hi,r.hi);b=min(b,agg.hi);if(a>=b){agg=r;agg.lo=-IBOUND;++cutoffs;break;}}
   agg.c0=max(agg.c0,r.c0);agg.c1=min(agg.c1,r.c1);
  }if(capped)return {};if(!agg.answers(a0,b0)||agg.c0>c||agg.c1<c)throw 35;put(k,agg,c);return agg;
 }
 pair<int,int> root_choice(const Position&p,int depth,vector<Rep>&h,int hid){MoveList ml;generate_legal_moves(p,ml);if(ml.empty()||p.halfmove_clock()>=FIFTY_MOVE_PLIES||count_id(hid,rep(p))>=1)return {0,-1};int reversible_id=-1;int a=-IBOUND,b=IBOUND,best=-1,i=0;for(auto mv:ml){int childid=0;if(reversible(p,mv)){if(reversible_id<0)reversible_id=advance(hid,rep(p));childid=reversible_id;}auto x=ab(p.after(mv),depth-1,a,b,h,childid);if(capped)break;if(x.exact()&&x.lo>a){a=x.lo;best=i;}else if(!x.exact()&&x.hi>a)throw 8;++i;}return {a,best};}
};
struct Tally{};
int main(int argc,char**argv){string e;auto w=scan_eval::load_scan_weights(argv[1],&e);if(!w||w->scale!=1000||w->fm_rank!=0||scan_eval::KING_AWARE_PATTERNS)return 2;const auto net=scan_eval::ScanEvalNetwork(*w);ifstream f(argv[2]);int N;f>>N;int depth=atoi(argv[3]);
 for(int a=0;a<N;++a){unsigned seed;int op,nm,id,ow;string expected;int expected_clock;f>>seed>>op>>nm>>id>>ow>>expected>>expected_clock;mt19937 rng(seed);Position p=Position::start_position();vector<Rep>h;for(int z=0;z<op;++z){MoveList ml;generate_legal_moves(p,ml);if(ml.empty())throw 5;h.push_back(rep(p));p=p.after(ml[rng()%ml.size()]);}for(int j=0;j<nm;++j){int from,to,ncap,prom;uint64_t capv;f>>from>>to>>ncap>>prom>>capv;Move m; m.from=Square(from);m.to=Square(to);m.num_captures=ncap;m.promotes=prom;m.captured=capv;MoveList ml;generate_legal_moves(p,ml);if(find(ml.begin(),ml.end(),m)==ml.end())throw 6;h.push_back(rep(p));p=p.after(m);}auto want=Position::from_fen(expected);if(!want||rep(p)!=rep(*want)||p.halfmove_clock()!=expected_clock)throw 9;

  if(count(h.begin(),h.end(),rep(p))>=1||p.halfmove_clock()>=FIFTY_MOVE_PLIES){cout<<"TERMINAL_ROOT "<<id<<" "<<ow<<endl;continue;}
  vector<pair<int,int>> oracle;
  bool refcap=false;for(int d=1;d<=depth;++d){Runner ref{*w,net,p.side_to_move(),false};ref.cap=40000;auto rv=ref.run(p,d,h);if(ref.m.cap||rv.second<0){refcap=true;break;}oracle.push_back(rv);}
  if(refcap){cout<<"CAP_REF "<<id<<" "<<ow<<endl;continue;}
  Tagged tag{*w,net,p.side_to_move()};tag.clock_cert=atoi(argv[4]);int hid=tag.canonical(p,h);int prev=0,queries=0,retries=0,first_high=0,first_low=0;bool ok=true;
  auto t0=clock();tag.cap=150000;
  for(int d=1;d<=depth;++d){int lw=32,uw=32;int a=d==1?-IBOUND:max(-IBOUND,prev-lw),b=d==1?IBOUND:min(IBOUND,prev+uw); bool first=true;
    for(;;){auto r=tag.ab(p,d,a,b,h,hid);++queries;if(tag.capped){ok=false;break;}int v=oracle[d-1].first;
      if(r.lo>v||r.hi<v||!r.answers(a,b)){cerr<<"bad interval "<<id<<" depth "<<d<<endl;return 10;}
      if(r.exact()){if(r.lo!=v)return 11;prev=r.lo;break;}
      if(r.hi<=a){if(first)++first_low;lw=min(2*lw,2*IBOUND);a=max(-IBOUND,prev-lw);}
      else if(r.lo>=b){if(first)++first_high;uw=min(2*uw,2*IBOUND);b=min(IBOUND,prev+uw);}
      else return 12;
      if(++retries>200)return 13;first=false;
    }if(!ok)break;
  }
  pair<int,int> tv{};if(ok){tv=tag.root_choice(p,depth,h,hid);ok=!tag.capped;}
  double seconds=double(clock()-t0)/CLOCKS_PER_SEC;
  if(!ok){cout<<"CAP_TAG "<<id<<" "<<ow<<endl;continue;}if(tv!=oracle.back()||tv.first!=prev){cerr<<"root mismatch "<<id<<endl;return 14;}
  cout<<"OK "<<id<<" "<<ow<<" "<<tv.first<<" "<<tv.second<<" "<<queries<<" "<<retries<<" "<<first_high<<" "<<first_low<<" "<<tag.nodes<<" "<<tag.reads<<" "<<seconds<<" "<<tag.cross_hits<<" "<<tag.clock_width<<" "<<tag.clock_stores<<endl;
 }
}
