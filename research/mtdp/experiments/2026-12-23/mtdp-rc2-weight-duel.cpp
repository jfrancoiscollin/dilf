#include "engine.hpp"
#include "movegen.hpp"
#include "scan_eval.hpp"
#include "bitbase.hpp"
#include <iostream>
#include <fstream>
#include <algorithm>
#include <chrono>
#include <stdexcept>
using namespace jass;using namespace std;
struct Result {char outcome;int plies;const char* reason;uint64_t nodes;};
Result play(const Position& start,const INetwork* a,const INetwork* b,bool aw){
 Engine w(16),z(16);w.use_book(false);z.use_book(false);
 w.new_game();z.new_game();w.set_position(start);z.set_position(start);
 uint64_t nodes=0;
 for(int ply=0;ply<300;++ply){
  Position p=w.position();if(z.position().to_fen()!=p.to_fen()||z.position().halfmove_clock()!=p.halfmove_clock())throw runtime_error("sync");
  bool white=p.side_to_move()==Color::White;
  MoveList ml;generate_legal_moves(p,ml);
  if(ml.empty())return {white==aw?'L':'W',ply,"no_legal",nodes};
  if(p.halfmove_clock()>=FIFTY_MOVE_PLIES)return {'D',ply,"25_move",nodes};
  if(count(w.hash_history().begin(),w.hash_history().end(),p.hash())>=2)return {'D',ply,"threefold",nodes};
  SearchLimits l;l.max_depth=12;l.max_nodes=80000;l.node_limit_mode=NodeLimitMode::Exact;l.threads=1;l.nnue=(white==aw?a:b);l.tt_mb=16;
  auto r=(white?w:z).search(l);nodes+=r.nodes;
  if(r.nodes>80000||find(ml.begin(),ml.end(),r.best_move)==ml.end())throw runtime_error("illegal or budget");
  if(!w.apply_move(r.best_move)||!z.apply_move(r.best_move))throw runtime_error("apply");
 }
 return {'D',300,"ply_cap",nodes};
}
int main(int argc,char**argv){
 if(argc!=5)return 2;
 string e;auto a=load_eval_network(argv[1],&e);if(!a){cerr<<e;return 3;}
 auto b=load_eval_network(argv[2],&e);if(!b){cerr<<e;return 4;}
 warm_kings_endgame_bitbases();
 ifstream in(argv[3]);int id;string fen;
 while(in>>id>>fen){
  auto p=Position::from_fen(fen);if(!p)return 5;
  for(bool aw:{true,false}){
   auto t=chrono::steady_clock::now();auto r=play(*p,a.get(),b.get(),aw);
   cout<<id<<" "<<(aw?"W":"B")<<" "<<r.outcome<<" "<<r.plies<<" "<<r.reason<<" "<<r.nodes<<" "<<chrono::duration<double>(chrono::steady_clock::now()-t).count()<<endl;
  }
 }
 return 0;
}
