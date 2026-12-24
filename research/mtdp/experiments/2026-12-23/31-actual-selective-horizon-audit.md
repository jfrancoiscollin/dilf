# Passive Jass horizon audit
RC1+direct diagonals, real selective negamax; record maximum descendant negamax ply observed on each call, compare actual descendant ply delta against nominal depth. Includes recursive same-position IID/LMR/extension/null and threat reentry; no changed control flow or results. Only negamax calls (qsearch internal plies not counted unless reentering). Count overrun events all nonnegative depths and king endgames <=12 separately; counts across aborted fixed-node roots are lower-bound on actual possible extensions, not frequency in games. Record actual NMP and scan threat reentries. Hard ceiling for path checks is MAX_PLY-1, not nominal depth; draw clock can bound number of real king moves before draw even when null passes do not increase halfmove. Null probe omits current path push and quiescence reentry adds phantom ply, so parity assumption requires guard; conservative dw+db still bounds number of actual king moves. This is diagnostic only; compare full receipts to uninstrumented direct on same 48+48 roots.

## Receipts
```
mtdp_models/actual_horizon_rc1/lot_0.log:READY 922813 425345
mtdp_models/actual_horizon_rc1/lot_0.log:HORIZON total=457751 over=116 positive=267220 posover=116 end=149952 endover=31 endpos=90239 endposover=31 maxexcess=4 maxendexcess=4 nmp=7779 reentry=0
mtdp_models/actual_horizon_rc1/lot_1.log:READY 1035523 480639
mtdp_models/actual_horizon_rc1/lot_1.log:HORIZON total=514459 over=166 positive=300067 posover=166 end=138734 endover=44 endpos=86269 endposover=44 maxexcess=4 maxendexcess=3 nmp=9859 reentry=0

```
Full receipt (all ROOT lines and STATIC/READY) exactly matches uninstrumented direct baseline for both lots. 1,958,336 search nodes, 905984 evals. 972210 observed negamax calls at nonnegative depth, 567287 positive depth, 282 nominal overrun events (0.0497% positive-depth calls); 176508 positive-depth gated endgame calls, 75 overruns (0.0425%); maximum excess 4 overall, 4 endgame. 17638 actual null probes, zero qsearch threat reentries in default config. Observed maximum is not a guaranteed bound or proof of absence under other configurations. Actual qsearch has optional same-position phantom-ply negamax reentry, and null position flips trait with unchanged clock and can enter negamax before current hash path push. Nominal depth/strict move parity thus cannot be blindly used for context projection. Hard negamax ply cap is 64; path check occurs only prior to it, and draw at clock50 independently of history. Before next irreversible real move, dw+db real king moves is a safe lower bound ignoring alternation; if greater than min(63−ply,49−clock), a prior state cannot cause a different draw before hard cap/clock, subject to current path state and null/reentry bookkeeping. This bound may be too weak. Investigate proof support sets for history-dependent TT entries: only actual nonterminal-repetition checks during bound proof within reversible segment need history constraints, plus terminal positive witnesses; store compatibility predicate rather than fixed depth radius. In fixed horizon, condition replay of proof is exact; selective Jass other state (move ordering, pruning, depth & mate normalization) must be guarded separately. No production modification.

## Patch
```diff
--- a/src/search.cpp
+++ b/src/search.cpp
@@ -37,6 +37,24 @@
 #include <memory>
 #include <cassert>
 namespace jass {
+namespace {
+struct HorizonCounts {uint64_t total=0,over=0,end=0,endover=0,positive=0,posover=0,endpos=0,endposover=0,nmp=0,reentry=0;int maxexcess=0,maxendexcess=0;};
+thread_local HorizonCounts hc;
+struct HorizonFrame;
+thread_local HorizonFrame* horizon_top=nullptr;
+struct HorizonFrame{
+ int ply,depth,furthest;bool ending;HorizonFrame* parent;
+ HorizonFrame(int p,int d,const Position&pos):ply(p),depth(d),furthest(p),ending(bool(pos.white_kings()|pos.black_kings())&&popcount(pos.occupied())<=12),parent(horizon_top){horizon_top=this;}
+ ~HorizonFrame(){horizon_top=parent;if(parent)parent->furthest=std::max(parent->furthest,furthest);
+ if(depth<0)return;int ex=furthest-ply-depth;++hc.total;hc.over+=ex>0;hc.maxexcess=std::max(hc.maxexcess,ex);
+ if(depth>0){++hc.positive;hc.posover+=ex>0;}
+ if(ending){++hc.end;hc.endover+=ex>0;hc.maxendexcess=std::max(hc.maxendexcess,ex);if(depth>0){++hc.endpos;hc.endposover+=ex>0;}}
+ }
+};
+}
+extern "C" void mtdp_shadow_init(const scan_eval::ScanWeights*){}
+extern "C" void mtdp_shadow_print(){std::cout<<"HORIZON total="<<hc.total<<" over="<<hc.over<<" positive="<<hc.positive<<" posover="<<hc.posover<<" end="<<hc.end<<" endover="<<hc.endover<<" endpos="<<hc.endpos<<" endposover="<<hc.endposover<<" maxexcess="<<hc.maxexcess<<" maxendexcess="<<hc.maxendexcess<<" nmp="<<hc.nmp<<" reentry="<<hc.reentry<<std::endl;}
+
 #ifdef L_PROFILE
 thread_local uint64_t l_eligible=0,l_cmp_full=0,l_cmp_done=0,l_order_calls=0;
 #endif
@@ -731,7 +749,7 @@
             && threat_left > 0
             && ply < MAX_PLY - 4
             && opponent_can_capture(pos)) {
-            ++scan_threat_reentries;
+            ++scan_threat_reentries; ++hc.reentry;
             push_accumulator_null(ply);
             const bool previous = suppress_scan_verify;
             suppress_scan_verify = true;
@@ -838,6 +856,7 @@
 
 int Searcher::negamax(const Position& pos, int depth, int ply,
                       int alpha, int beta) {
+    HorizonFrame horizon_frame(ply,depth,pos);
     if (stopped) return 0;
     DepthOneMoveTrace* const trace =
         (ply == 1) ? active_depth_one_move : nullptr;
@@ -1114,7 +1133,7 @@
                     const int R          = params.nmp_r_base + depth / params.nmp_r_div;
                     const int reduced    = depth - 1 - R;
                     const int safe_depth = reduced < 1 ? 1 : reduced;
-                    const Position null_pos = pos.after_null();
+                    ++hc.nmp; const Position null_pos = pos.after_null();
                     push_accumulator_null(ply);
                     was_null = true;
                     const int null_score = -negamax(null_pos, safe_depth, ply + 1,

```
