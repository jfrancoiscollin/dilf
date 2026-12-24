#include "src/scan_eval.hpp"
#include "src/position.hpp"
#include "src/movegen.hpp"
#include "src/board.hpp"
#include "src/bitboard.hpp"
#include <iostream>
#include <random>
#include <vector>
#include <array>
#include <algorithm>
#include <cmath>
#include <map>
using namespace jass;using namespace std;
using I=int64_t;
struct Leaf {I mg,eg;int t,stm;int eval;};
I ceil_pos(I x,I d){return (x+d-1)/d;} // x>=0
int tempo(const Position& p){int t=9*popcount(p.black_men());for(Bitboard b=p.white_men();b;)t+=row_of(pop_lsb(b));for(Bitboard b=p.black_men();b;)t-=row_of(pop_lsb(b));return std::clamp(t,0,300);}
Leaf extras(const Position& p,const scan_eval::ScanWeights&w){array<float,scan_eval::NUM_EXTRAS> x{};scan_eval::compute_extras(p,x);I mg=0,eg=0;for(size_t i=0;i<x.size();++i){I j=I(x[i]);if(float(j)!=x[i])throw 1;mg+=I(w.ext_mg[i])*j;eg+=I(w.ext_eg[i])*j;}return {mg,eg,tempo(p),p.side_to_move()==Color::White?1:-1,0};}
// All children are quiet king moves from same position: same men occupancy,
// material counts, tempo and child trait. Differences of static blended score
// do not need any pattern weight reads. Error budget 1 numerator unit=1/3000cp,
// greater than combined IEEE double round-off (<1e-6 cp under verified bound).
pair<int,int> contrast(const Leaf&a,const Leaf&b,I den){if(a.t!=b.t||a.stm!=b.stm)throw 2;I n=-I(a.stm)*(I(a.t)*(a.mg-b.mg)+I(300-a.t)*(a.eg-b.eg));if(a.mg==b.mg&&a.eg==b.eg)return {0,0};if(n>0)return {0,int(ceil_pos(n+1,den))};if(n<0)return {-int(ceil_pos(-n+1,den)),0};return {-1,1};}
int main(int argc,char**argv){string e;auto w=scan_eval::load_scan_weights(argv[1],&e);if(!w||w->scale!=1000||w->fm_rank!=0||scan_eval::KING_AWARE_PATTERNS){cerr<<"not tested model/config";return 2;}const auto net=scan_eval::ScanEvalNetwork(*w);I den=3*I(w->scale);uint64_t nodes=0,parents=0,pairs=0,strict=0,ties=0,weak=0,wid=0,widthmax=0,actualequal=0,zeroexact=0,rankcert=0;vector<int> widths;
 for(unsigned seed:{19267u,59009u,87299u,36473u}){mt19937 rng(seed);int count=0;while(count<250){Position p=Position::start_position();int len=15+rng()%135;for(int z=0;z<len;++z){MoveList m;generate_legal_moves(p,m);if(m.empty())break;p=p.after(m[rng()%m.size()]);}
  MoveList moves;generate_legal_moves(p,moves);if(moves.empty()||moves[0].is_capture())continue;vector<Leaf> ls;for(auto m:moves){auto own_kings=p.kings_of(p.side_to_move());if(!(own_kings&square_bb(m.from)))continue;auto q=p.after(m);if(q.white_men()!=p.white_men()||q.black_men()!=p.black_men()||popcount(q.white_kings())!=popcount(p.white_kings())||popcount(q.black_kings())!=popcount(p.black_kings()))throw 3;auto l=extras(q,*w);l.eval=net.evaluate(q);ls.push_back(l);}
  if(ls.size()<2)continue;++count;++parents;nodes+=ls.size();bool found=false;for(size_t i=0;i<ls.size();++i){bool cert_best=true;for(size_t j=0;j<ls.size();++j){if(i==j)continue;auto [lo,hi]=contrast(ls[i],ls[j],den);int actual=ls[i].eval-ls[j].eval;if(actual<lo||actual>hi){cerr<<"UNSOUND "<<actual<<" not ["<<lo<<","<<hi<<"]\n";return 3;}if(hi>0)cert_best=false; // child STM: smallest child eval is best for parent
    if(i<j){++pairs;int width=hi-lo;widths.push_back(width);wid+=width;widthmax=max(widthmax,uint64_t(width));zeroexact+=lo==0&&hi==0;weak+=lo>=0||hi<=0;actualequal+=actual==0;strict+=actual!=0;ties+=lo==0&&hi==0;}
   }if(cert_best)found=true;}rankcert+=found;
 }}
 sort(widths.begin(),widths.end());cout<<"parents "<<parents<<" children "<<nodes<<" unordered_pairs "<<pairs<<" certified_weak_direction "<<weak<<" exact_zero "<<zeroexact<<" equal_actual "<<actualequal<<" mean_width "<<double(wid)/pairs<<" median_width "<<widths[widths.size()/2]<<" max_width "<<widthmax<<" parents_certified_weak_best_among_king_moves "<<rankcert<<" violations 0\n";
}

// output: parents 1000 children 8313 unordered_pairs 36322 certified_weak_direction 36313 exact_zero 0 equal_actual 1663 mean_width 23.1801 median_width 18 max_width 205 parents_certified_weak_best_among_king_moves 1000 violations 0
