#include "src/tt.hpp"
#include "src/scan_eval.hpp"
#include "src/search.hpp"
#include "src/movegen.hpp"
#include <iostream>
#include <fstream>
#include <random>
#include <algorithm>
#include <sstream>
using namespace jass;using namespace std;
void outmove(Move m){cout<<int(m.from)<<'-'<<int(m.to);}
Move decode(const Position&p,const string&s){int fr,to;char sep;istringstream x(s);x>>fr>>sep>>to;MoveList ml;generate_legal_moves(p,ml);vector<Move> matches;for(auto m:ml)if(m.from==fr&&m.to==to)matches.push_back(m);if(matches.size()!=1)throw 7;return matches[0];}
int main(int argc,char**argv){string e;auto w=scan_eval::load_scan_weights(argv[1],&e);if(!w)return 2;auto net=make_unique<scan_eval::ScanEvalNetwork>(move(*w));ifstream f(argv[2]);int N;f>>N;
 for(int k=0;k<N;++k){unsigned seed;int id,ow,op,nm,pivot;string lab,fen,action,best;f>>pivot>>lab>>id>>ow>>seed>>op>>nm>>fen>>action>>best;mt19937 rng(seed);Position p=Position::start_position();vector<ZobristHash> h;
 for(int i=0;i<op;++i){MoveList ml;generate_legal_moves(p,ml);if(ml.empty())throw 5;h.push_back(p.hash());p=p.after(ml[rng()%ml.size()]);}
 for(int i=0;i<nm;++i){int fr,to,ncap,prom;uint64_t capv;f>>fr>>to>>ncap>>prom>>capv;Move m; m.from=Square(fr);m.to=Square(to);m.num_captures=ncap;m.promotes=prom;m.captured=capv;MoveList ml;generate_legal_moves(p,ml);if(find(ml.begin(),ml.end(),m)==ml.end())throw 6;h.push_back(p.hash());p=p.after(m);}
 auto want=Position::from_fen(fen);if(!want||want->hash()!=p.hash())throw 8;Move mv=decode(p,action),alt=decode(p,best);
 for(int budget:{50000,200000,800000}){SearchLimits lim;lim.tt_mb=4;lim.threads=1;lim.max_depth=64;lim.node_limit_mode=NodeLimitMode::Exact;lim.max_nodes=budget;lim.nnue=net.get();
 for(int t=0;t<3;++t){if(t==2&&mv==alt)continue;Position q=p;auto hist=h;if(t){hist.push_back(p.hash());q=p.after(t==1?mv:alt);}TranspositionTable tt;tt.resize_mb(lim.tt_mb);auto r=search(q,lim,tt,hist);
 cout<<pivot<<" "<<lab<<" "<<id<<" "<<ow<<" "<<budget<<" "<<t<<" "<<r.score<<" "<<r.completed_depth<<" "<<r.nodes<<" "<<int(r.stop_reason)<<" ";outmove(r.best_move);for(auto m:r.pv){cout<<" ";outmove(m);}cout<<endl;}
 }
 }
}
