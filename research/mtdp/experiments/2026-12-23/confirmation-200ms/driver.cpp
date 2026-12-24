#include "src/scan_eval.hpp"
#include "src/engine.hpp"
#include "src/movegen.hpp"
#include <iostream>
#include <random>
#include <chrono>
#include <algorithm>
#include <cstdlib>
using namespace jass;using namespace std;
void printmove(Move m){cout<<int(m.from)<<' '<<int(m.to)<<' '<<int(m.num_captures)<<' '<<m.promotes<<' '<<m.captured;}
string terminal(const Engine&e, const MoveList& ml){
 const auto& p=e.position();
 if(ml.empty()) return p.side_to_move()==Color::White?"B":"W";
 if(p.halfmove_clock()>=FIFTY_MOVE_PLIES)return "D25";
 if(count(e.hash_history().begin(),e.hash_history().end(),p.hash())>=2)return "D3";
 return "-";
}
void state(const Engine&e){const auto& p=e.position();MoveList ml;generate_legal_moves(p,ml);cout<<"STATE "<<p.hash()<<' '<<(p.side_to_move()==Color::White?"W":"B")<<' '<<terminal(e,ml)<<' '<<ml.size()<<' '<<p.halfmove_clock()<<' '<<p.to_fen()<<endl;}
int main(int argc,char**argv){
 unsetenv("MTDP_PACK16");unsetenv("JASS_DENSE_REMAP");string err;
 auto rw=scan_eval::load_scan_weights(argv[1],&err);
#ifdef PACKED_ARM
 if(!rw||rw->pat.size()!=0||rw->mtdp_pat16.size()!=4251528){cerr<<err;return 2;}
#else
 if(!rw||rw->pat.size()!=4251528){cerr<<err;return 2;}
#endif
 auto net=make_unique<scan_eval::ScanEvalNetwork>(move(*rw));
 Engine e(16);e.use_book(false);e.set_nnue(net.get());
 SearchLimits l;l.max_depth=64;l.threads=1;l.tt_mb=16;l.nnue=net.get();
 cout<<"READY"<<endl;
 for(string cmd;cin>>cmd;){
  if(cmd=="QUIT")return 0;
  if(cmd=="OPEN"){
   unsigned seed;int n;cin>>seed>>n;mt19937 rng(seed);e.new_game();
   for(int i=0;i<n;i++){MoveList ml;generate_legal_moves(e.position(),ml);if(!ml.size()||!e.apply_move(ml[rng()%ml.size()])){cout<<"FAIL OPEN"<<endl;return 3;}}
   state(e);
  }else if(cmd=="MOVE"){
   int f,t,n,p;uint64_t cap;cin>>f>>t>>n>>p>>cap;Move m; m.from=Square(f);m.to=Square(t);m.num_captures=n;m.promotes=p;m.captured=cap;
   if(!e.apply_move(m)){cout<<"FAIL MOVE"<<endl;return 4;}
   state(e);
  }else if(cmd=="SEARCH"){
   cin>>l.movetime_ms; auto st=chrono::steady_clock::now();auto cl=clock();auto r=e.search(l);
   MoveList ml;generate_legal_moves(e.position(),ml);
   if(find(ml.begin(),ml.end(),r.best_move)==ml.end()){cout<<"FAIL SEARCH"<<endl;return 5;}
   auto wall=chrono::duration<double,milli>(chrono::steady_clock::now()-st).count();
   double cpu=1000.0*(clock()-cl)/CLOCKS_PER_SEC;
   cout<<"BEST ";printmove(r.best_move);cout<<' '<<r.nodes<<' '<<r.completed_depth<<' '<<r.score<<' '<<wall<<' '<<cpu<<' '<<int(r.stop_reason)<<endl;
  }else {cout<<"FAIL CMD"<<endl;return 6;}
 }
}
