# 26 — Aspiration without oracle: realistic test of the interval TT

# Iterative deepening / aspiration, no oracle
Compare conservative TT vs narrowed TT for identical depth sequence 1..5 and aspiration policy. Depth1 full window; subsequent [-32,+32] cp around exact previous search score. On nonexact fail-low/high double the half-width on the failed side (both endpoints clipped to +/-32000); if exact, accept regardless of window. At final depth recover first maximizing move with same root_choice. No reference value used for window selection. Independent scalar reference at every depth for validation only, cap 40000 per depth. Cap combined work 150000 per root per arm; record any abstention and exclude from paired complete stats, report counts. Same exact history replay. Independent 32 opening IDs per cohort selected from prior root lists, excluding all opening IDs from 50 discovery and 64 confirmation sets. Seed 24122027; frozen before scores. Count all search nodes incl retries and final root_choice, absolute reads, CPU time as exploratory only. No engine-selective claims or production modification.
--- tagged.cpp
+++ aspiration-conservative.cpp
@@ -75,12 +75,28 @@
  }
  pair<int,int> root_choice(const Position&p,int depth,vector<Rep>&h,int hid){MoveList ml;generate_legal_moves(p,ml);if(ml.empty()||p.halfmove_clock()>=FIFTY_MOVE_PLIES||std::count(h.begin(),h.end(),rep(p))>=2)return {0,-1};h.push_back(rep(p));int childid=push_id(hid,rep(p));int a=-IBOUND,b=IBOUND,best=-1,i=0;for(auto mv:ml){auto x=ab(p.after(mv),depth-1,a,b,h,childid);if(capped)break;if(x.exact()&&x.lo>a){a=x.lo;best=i;}else if(!x.exact()&&x.hi>a)throw 8;++i;}h.pop_back();return {a,best};}
 };
-struct Tally{int roots=0,ref_cap=0,tag_cap=0,verified=0;uint64_t queries=0,nodes=0,reads=0,cert=0,exact_cert=0,tt_exact=0,tt_lower=0,tt_upper=0,store_exact=0,store_lower=0,store_upper=0,store_both=0;};
-int main(int argc,char**argv){string e;auto w=scan_eval::load_scan_weights(argv[1],&e);if(!w||w->scale!=1000||w->fm_rank!=0||scan_eval::KING_AWARE_PATTERNS)return 2;const auto net=scan_eval::ScanEvalNetwork(*w);ifstream f(argv[2]);int N;f>>N;int depth=atoi(argv[3]);Tally s;
- for(int a=0;a<N;++a){++s.roots;unsigned seed;int op,nm,id,ow;string expected;f>>seed>>op>>nm>>id>>ow>>expected;mt19937 rng(seed);Position p=Position::start_position();vector<Rep>h;for(int z=0;z<op;++z){MoveList ml;generate_legal_moves(p,ml);if(ml.empty())throw 5;h.push_back(rep(p));p=p.after(ml[rng()%ml.size()]);}for(int j=0;j<nm;++j){int from,to,ncap,prom;uint64_t capv;f>>from>>to>>ncap>>prom>>capv;Move m; m.from=Square(from);m.to=Square(to);m.num_captures=ncap;m.promotes=prom;m.captured=capv;MoveList ml;generate_legal_moves(p,ml);if(find(ml.begin(),ml.end(),m)==ml.end())throw 6;h.push_back(rep(p));p=p.after(m);}auto want=Position::from_fen(expected);if(!want||rep(p)!=rep(*want))throw 9;
-  Runner ref{*w,net,p.side_to_move(),false};ref.cap=20000;auto rv=ref.run(p,depth,h);if(ref.m.cap){++s.ref_cap;continue;}int v=rv.first;if(rv.second<0)continue;Tagged tag{*w,net,p.side_to_move()};int hid=tag.history_id(h);int wins[][2]={{v-20,v-19},{v+19,v+20},{v-1,v},{v,v+1},{-IBOUND,IBOUND},{v-20,v-19},{v+19,v+20}};bool ok=true;
-  for(auto&win:wins){tag.capped=false;tag.cap=tag.nodes+20000;auto r=tag.ab(p,depth,win[0],win[1],h,hid);if(tag.capped){ok=false;break;}if(r.lo>v||r.hi<v||!r.answers(win[0],win[1])){cerr<<"bad TT window "<<id<<" true="<<v<<" result="<<r.lo<<","<<r.hi<<"\n";return 10;}++s.queries;}
-  if(!ok){++s.tag_cap;continue;}tag.capped=false;tag.cap=tag.nodes+20000;auto tv=tag.root_choice(p,depth,h,hid);if(tag.capped){++s.tag_cap;continue;}if(tv!=rv){cerr<<"root mismatch "<<id<<" ref="<<rv.first<<","<<rv.second<<" tag="<<tv.first<<","<<tv.second<<"\n";return 11;}++s.verified;s.nodes+=tag.nodes;s.reads+=tag.reads;s.cert+=tag.cert;s.exact_cert+=tag.exact_cert;s.tt_exact+=tag.tt_exact;s.tt_lower+=tag.tt_lower;s.tt_upper+=tag.tt_upper;s.store_exact+=tag.stores_exact;s.store_lower+=tag.stores_lower;s.store_upper+=tag.stores_upper;s.store_both+=tag.stores_both;
+struct Tally{};
+int main(int argc,char**argv){string e;auto w=scan_eval::load_scan_weights(argv[1],&e);if(!w||w->scale!=1000||w->fm_rank!=0||scan_eval::KING_AWARE_PATTERNS)return 2;const auto net=scan_eval::ScanEvalNetwork(*w);ifstream f(argv[2]);int N;f>>N;int depth=atoi(argv[3]);
+ for(int a=0;a<N;++a){unsigned seed;int op,nm,id,ow;string expected;f>>seed>>op>>nm>>id>>ow>>expected;mt19937 rng(seed);Position p=Position::start_position();vector<Rep>h;for(int z=0;z<op;++z){MoveList ml;generate_legal_moves(p,ml);if(ml.empty())throw 5;h.push_back(rep(p));p=p.after(ml[rng()%ml.size()]);}for(int j=0;j<nm;++j){int from,to,ncap,prom;uint64_t capv;f>>from>>to>>ncap>>prom>>capv;Move m; m.from=Square(from);m.to=Square(to);m.num_captures=ncap;m.promotes=prom;m.captured=capv;MoveList ml;generate_legal_moves(p,ml);if(find(ml.begin(),ml.end(),m)==ml.end())throw 6;h.push_back(rep(p));p=p.after(m);}auto want=Position::from_fen(expected);if(!want||rep(p)!=rep(*want))throw 9;
+
+  vector<pair<int,int>> oracle;
+  bool refcap=false;for(int d=1;d<=depth;++d){Runner ref{*w,net,p.side_to_move(),false};ref.cap=40000;auto rv=ref.run(p,d,h);if(ref.m.cap||rv.second<0){refcap=true;break;}oracle.push_back(rv);}
+  if(refcap){cout<<"CAP_REF "<<id<<" "<<ow<<endl;continue;}
+  Tagged tag{*w,net,p.side_to_move()};int hid=tag.history_id(h);int prev=0,queries=0,retries=0,first_high=0,first_low=0;bool ok=true;
+  auto t0=clock();tag.cap=150000;
+  for(int d=1;d<=depth;++d){int lw=32,uw=32;int a=d==1?-IBOUND:max(-IBOUND,prev-lw),b=d==1?IBOUND:min(IBOUND,prev+uw); bool first=true;
+    for(;;){auto r=tag.ab(p,d,a,b,h,hid);++queries;if(tag.capped){ok=false;break;}int v=oracle[d-1].first;
+      if(r.lo>v||r.hi<v||!r.answers(a,b)){cerr<<"bad interval "<<id<<" depth "<<d<<endl;return 10;}
+      if(r.exact()){if(r.lo!=v)return 11;prev=r.lo;break;}
+      if(r.hi<=a){if(first)++first_low;lw=min(2*lw,2*IBOUND);a=max(-IBOUND,prev-lw);}
+      else if(r.lo>=b){if(first)++first_high;uw=min(2*uw,2*IBOUND);b=min(IBOUND,prev+uw);}
+      else return 12;
+      if(++retries>200)return 13;first=false;
+    }if(!ok)break;
+  }
+  pair<int,int> tv{};if(ok){tv=tag.root_choice(p,depth,h,hid);ok=!tag.capped;}
+  double seconds=double(clock()-t0)/CLOCKS_PER_SEC;
+  if(!ok){cout<<"CAP_TAG "<<id<<" "<<ow<<endl;continue;}if(tv!=oracle.back()||tv.first!=prev){cerr<<"root mismatch "<<id<<endl;return 14;}
+  cout<<"OK "<<id<<" "<<ow<<" "<<tv.first<<" "<<tv.second<<" "<<queries<<" "<<retries<<" "<<first_high<<" "<<first_low<<" "<<tag.nodes<<" "<<tag.reads<<" "<<seconds<<endl;
  }
- cout<<"depth="<<depth<<" roots="<<s.roots<<" ref_cap="<<s.ref_cap<<" tag_cap="<<s.tag_cap<<" verified="<<s.verified<<" window_queries_checked="<<s.queries<<" nodes="<<s.nodes<<" reads="<<s.reads<<" interval_cert="<<s.cert<<" exact_cert="<<s.exact_cert<<" TTexact="<<s.tt_exact<<" TTlower="<<s.tt_lower<<" TTupper="<<s.tt_upper<<" store_exact="<<s.store_exact<<" store_lower="<<s.store_lower<<" store_upper="<<s.store_upper<<" store_double="<<s.store_both<<" violations=0\n";
 }
--- aspiration-conservative.cpp
+++ aspiration-narrow.cpp
@@ -66,12 +66,13 @@
  }
  void put(const TKey&k,BoundResult r){if(r.lo>r.hi)throw 3;auto[it,ins]=tt.emplace(k,r);if(!ins){it->second.lo=max(it->second.lo,r.lo);it->second.hi=min(it->second.hi,r.hi);if(it->second.lo>it->second.hi)throw 4;}auto z=it->second;if(z.exact())++stores_exact;else if(z.lo>-IBOUND&&z.hi<IBOUND)++stores_both;else if(z.lo>-IBOUND)++stores_lower;else if(z.hi<IBOUND)++stores_upper;}
  BoundResult ab(const Position&p,int depth,int a,int b,vector<Rep>&h,int hid){if(nodes>=cap){capped=true;return {};}++nodes;TKey k{rep(p),p.halfmove_clock(),depth,hid};auto it=tt.find(k);if(it!=tt.end()&&it->second.answers(a,b)){auto r=it->second;if(r.exact())++tt_exact;else if(r.lo>=b)++tt_lower;else ++tt_upper;return r;}
+  int orig_a=a, orig_b=b; BoundResult prior{}; if(it!=tt.end()){prior=it->second;a=max(a,prior.lo);b=min(b,prior.hi);if(a>=b)throw 12;}
   MoveList ml;generate_legal_moves(p,ml);optional<int> t;if(ml.empty())t=p.side_to_move()==root?-30000:30000;else if(p.halfmove_clock()>=FIFTY_MOVE_PLIES||std::count(h.begin(),h.end(),rep(p))>=2)t=0;if(t){BoundResult r{*t,*t};put(k,r);return r;}
-  if(!depth){auto r=leaf(p,a,b);if(!r.answers(a,b))throw 5;put(k,r);return r;}
+  if(!depth){auto r=leaf(p,a,b);if(!r.answers(a,b))throw 5;r.lo=max(r.lo,prior.lo);r.hi=min(r.hi,prior.hi);if(r.lo>r.hi||!r.answers(orig_a,orig_b))throw 14;put(k,r);return r;}
   bool mx=p.side_to_move()==root;int a0=a,b0=b;BoundResult agg=mx?BoundResult{-IBOUND,-IBOUND}:BoundResult{IBOUND,IBOUND};h.push_back(rep(p));int childid=push_id(hid,rep(p));for(auto mv:ml){auto r=ab(p.after(mv),depth-1,a,b,h,childid);if(capped)break;if(!r.answers(a,b))throw 6;
     if(mx){agg.lo=max(agg.lo,r.lo);agg.hi=max(agg.hi,r.hi);a=max(a,agg.lo);if(a>=b){agg.hi=IBOUND;++cutoffs;break;}}
     else{agg.lo=min(agg.lo,r.lo);agg.hi=min(agg.hi,r.hi);b=min(b,agg.hi);if(a>=b){agg.lo=-IBOUND;++cutoffs;break;}}
-  }h.pop_back();if(capped)return {};if(!agg.answers(a0,b0)){cerr<<"not window-compatible "<<agg.lo<<","<<agg.hi<<" window "<<a0<<","<<b0<<"\n";throw 7;}put(k,agg);return agg;
+  }h.pop_back();if(capped)return {};if(!agg.answers(a0,b0)){cerr<<"not window-compatible "<<agg.lo<<","<<agg.hi<<" window "<<a0<<","<<b0<<"\n";throw 7;}agg.lo=max(agg.lo,prior.lo);agg.hi=min(agg.hi,prior.hi);if(agg.lo>agg.hi||!agg.answers(orig_a,orig_b))throw 13;put(k,agg);return agg;
  }
  pair<int,int> root_choice(const Position&p,int depth,vector<Rep>&h,int hid){MoveList ml;generate_legal_moves(p,ml);if(ml.empty()||p.halfmove_clock()>=FIFTY_MOVE_PLIES||std::count(h.begin(),h.end(),rep(p))>=2)return {0,-1};h.push_back(rep(p));int childid=push_id(hid,rep(p));int a=-IBOUND,b=IBOUND,best=-1,i=0;for(auto mv:ml){auto x=ab(p.after(mv),depth-1,a,b,h,childid);if(capped)break;if(x.exact()&&x.lo>a){a=x.lo;best=i;}else if(!x.exact()&&x.hi>a)throw 8;++i;}h.pop_back();return {a,best};}
 };


## Results
64 previously unused opening IDs, 58 fully completed (6 reference cap abstentions). Both variants: 403 requests total, 113 retries. Conservative: 572158 nodes, 115985 absolute reads. With narrowing: 571561 nodes, 115867 reads. −0.104% nodes and −0.102% reads; no decision or score discrepancy at any depth. 21 faster node counts / 37 tied / 0 greater in these roots. CPU timings too short/noisy to claim a benefit. The earlier 7% gain was in a repeated verification-window protocol, and does not generalize to this iterative-deepening aspiration sequence. Preserve proof; no integration based on these results.

## Next
Replace full ordered history key with canonical exact counts since last irreversible move, keeping halfmove clock/depth. Test independent scalar reference and realistic aspiration. No production modification.
