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
 optional<int> term(const Position&p,const MoveList&ml,const vector<Rep>&h){if(ml.empty())return p.side_to_move()==root?-30000:30000;if(p.halfmove_clock()>=FIFTY_MOVE_PLIES||std::count(h.begin(),h.end(),rep(p))>=2)return 0;return nullopt;}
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
struct BoundResult{int lo=-IBOUND,hi=IBOUND;bool exact()const{return lo==hi;}bool answers(int a,int b)const{return exact()||hi<=a||lo>=b;}};
using TKey=tuple<Rep,int,int,int>; // exact board/trait, halfmove, depth, history intern id
struct Tagged {
 const scan_eval::ScanWeights&w;const scan_eval::ScanEvalNetwork&net;Color root;size_t cap=20000;bool capped=false;
 uint64_t nodes=0,reads=0,cert=0,exact_cert=0,tt_exact=0,tt_lower=0,tt_upper=0,stores_exact=0,stores_lower=0,stores_upper=0,stores_both=0,cutoffs=0;
 struct Entry{Key key{};Anchor val{};bool valid=false;};array<Entry,64> cache{};
 map<pair<int,Rep>,int> intern;map<TKey,BoundResult> tt;int next_id=1;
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
 void put(const TKey&k,BoundResult r){if(r.lo>r.hi)throw 3;auto[it,ins]=tt.emplace(k,r);if(!ins){it->second.lo=max(it->second.lo,r.lo);it->second.hi=min(it->second.hi,r.hi);if(it->second.lo>it->second.hi)throw 4;}auto z=it->second;if(z.exact())++stores_exact;else if(z.lo>-IBOUND&&z.hi<IBOUND)++stores_both;else if(z.lo>-IBOUND)++stores_lower;else if(z.hi<IBOUND)++stores_upper;}
 BoundResult ab(const Position&p,int depth,int a,int b,vector<Rep>&h,int hid){if(nodes>=cap){capped=true;return {};}++nodes;TKey k{rep(p),p.halfmove_clock(),depth,hid};auto it=tt.find(k);if(it!=tt.end()&&it->second.answers(a,b)){auto r=it->second;if(r.exact())++tt_exact;else if(r.lo>=b)++tt_lower;else ++tt_upper;return r;}
  MoveList ml;generate_legal_moves(p,ml);optional<int> t;if(ml.empty())t=p.side_to_move()==root?-30000:30000;else if(p.halfmove_clock()>=FIFTY_MOVE_PLIES||std::count(h.begin(),h.end(),rep(p))>=2)t=0;if(t){BoundResult r{*t,*t};put(k,r);return r;}
  if(!depth){auto r=leaf(p,a,b);if(!r.answers(a,b))throw 5;put(k,r);return r;}
  bool mx=p.side_to_move()==root;int a0=a,b0=b;BoundResult agg=mx?BoundResult{-IBOUND,-IBOUND}:BoundResult{IBOUND,IBOUND};h.push_back(rep(p));int childid=push_id(hid,rep(p));for(auto mv:ml){auto r=ab(p.after(mv),depth-1,a,b,h,childid);if(capped)break;if(!r.answers(a,b))throw 6;
    if(mx){agg.lo=max(agg.lo,r.lo);agg.hi=max(agg.hi,r.hi);a=max(a,agg.lo);if(a>=b){agg.hi=IBOUND;++cutoffs;break;}}
    else{agg.lo=min(agg.lo,r.lo);agg.hi=min(agg.hi,r.hi);b=min(b,agg.hi);if(a>=b){agg.lo=-IBOUND;++cutoffs;break;}}
  }h.pop_back();if(capped)return {};if(!agg.answers(a0,b0)){cerr<<"not window-compatible "<<agg.lo<<","<<agg.hi<<" window "<<a0<<","<<b0<<"\n";throw 7;}put(k,agg);return agg;
 }
 pair<int,int> root_choice(const Position&p,int depth,vector<Rep>&h,int hid){MoveList ml;generate_legal_moves(p,ml);if(ml.empty()||p.halfmove_clock()>=FIFTY_MOVE_PLIES||std::count(h.begin(),h.end(),rep(p))>=2)return {0,-1};h.push_back(rep(p));int childid=push_id(hid,rep(p));int a=-IBOUND,b=IBOUND,best=-1,i=0;for(auto mv:ml){auto x=ab(p.after(mv),depth-1,a,b,h,childid);if(capped)break;if(x.exact()&&x.lo>a){a=x.lo;best=i;}else if(!x.exact()&&x.hi>a)throw 8;++i;}h.pop_back();return {a,best};}
};
struct Tally{int roots=0,ref_cap=0,tag_cap=0,verified=0;uint64_t queries=0,nodes=0,reads=0,cert=0,exact_cert=0,tt_exact=0,tt_lower=0,tt_upper=0,store_exact=0,store_lower=0,store_upper=0,store_both=0;};
int main(int argc,char**argv){string e;auto w=scan_eval::load_scan_weights(argv[1],&e);if(!w||w->scale!=1000||w->fm_rank!=0||scan_eval::KING_AWARE_PATTERNS)return 2;const auto net=scan_eval::ScanEvalNetwork(*w);ifstream f(argv[2]);int N;f>>N;int depth=atoi(argv[3]);Tally s;
 for(int a=0;a<N;++a){++s.roots;unsigned seed;int op,nm,id,ow;string expected;f>>seed>>op>>nm>>id>>ow>>expected;mt19937 rng(seed);Position p=Position::start_position();vector<Rep>h;for(int z=0;z<op;++z){MoveList ml;generate_legal_moves(p,ml);if(ml.empty())throw 5;h.push_back(rep(p));p=p.after(ml[rng()%ml.size()]);}for(int j=0;j<nm;++j){int from,to,ncap,prom;uint64_t capv;f>>from>>to>>ncap>>prom>>capv;Move m; m.from=Square(from);m.to=Square(to);m.num_captures=ncap;m.promotes=prom;m.captured=capv;MoveList ml;generate_legal_moves(p,ml);if(find(ml.begin(),ml.end(),m)==ml.end())throw 6;h.push_back(rep(p));p=p.after(m);}auto want=Position::from_fen(expected);if(!want||rep(p)!=rep(*want))throw 9;
  Runner ref{*w,net,p.side_to_move(),false};ref.cap=20000;auto rv=ref.run(p,depth,h);if(ref.m.cap){++s.ref_cap;continue;}int v=rv.first;if(rv.second<0)continue;Tagged tag{*w,net,p.side_to_move()};int hid=tag.history_id(h);int wins[][2]={{v-20,v-19},{v+19,v+20},{v-1,v},{v,v+1},{-IBOUND,IBOUND},{v-20,v-19},{v+19,v+20}};bool ok=true;
  for(auto&win:wins){tag.capped=false;tag.cap=tag.nodes+20000;auto r=tag.ab(p,depth,win[0],win[1],h,hid);if(tag.capped){ok=false;break;}if(r.lo>v||r.hi<v||!r.answers(win[0],win[1])){cerr<<"bad TT window "<<id<<" true="<<v<<" result="<<r.lo<<","<<r.hi<<"\n";return 10;}++s.queries;}
  if(!ok){++s.tag_cap;continue;}tag.capped=false;tag.cap=tag.nodes+20000;auto tv=tag.root_choice(p,depth,h,hid);if(tag.capped){++s.tag_cap;continue;}if(tv!=rv){cerr<<"root mismatch "<<id<<" ref="<<rv.first<<","<<rv.second<<" tag="<<tv.first<<","<<tv.second<<"\n";return 11;}++s.verified;s.nodes+=tag.nodes;s.reads+=tag.reads;s.cert+=tag.cert;s.exact_cert+=tag.exact_cert;s.tt_exact+=tag.tt_exact;s.tt_lower+=tag.tt_lower;s.tt_upper+=tag.tt_upper;s.store_exact+=tag.stores_exact;s.store_lower+=tag.stores_lower;s.store_upper+=tag.stores_upper;s.store_both+=tag.stores_both;
 }
 cout<<"depth="<<depth<<" roots="<<s.roots<<" ref_cap="<<s.ref_cap<<" tag_cap="<<s.tag_cap<<" verified="<<s.verified<<" window_queries_checked="<<s.queries<<" nodes="<<s.nodes<<" reads="<<s.reads<<" interval_cert="<<s.cert<<" exact_cert="<<s.exact_cert<<" TTexact="<<s.tt_exact<<" TTlower="<<s.tt_lower<<" TTupper="<<s.tt_upper<<" store_exact="<<s.store_exact<<" store_lower="<<s.store_lower<<" store_upper="<<s.store_upper<<" store_double="<<s.store_both<<" violations=0\n";
}
