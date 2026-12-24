# Passive audit of source context for actual Jass TT scores
No decision changes, same RC1+direct diagonals and weights. Instrument both search.cpp's two store call sites and tt.cpp accepted destination only (depth-rejected stores do not update provenance). For each accepted store associate actual key with source halfmove clock, trailing engine hash_path suffix bounded by halfmove, source ply and was_null. Reset observer per top-level fresh test table. On actual successful negamax probe, only count cutoffs existing code would take (depth and bound), classify exact/upper/lower; compare clock and ordered relevant history suffix to accepted source. Report source unknown if no corresponding accepted metadata; this uses engine's existing hashes, not mathematically exact board identity. Matching context does not guarantee selective equality; differing context does not establish an erroneous cutoff. No extra probes, altered replacement, or new decisions. Probe root cases h10 exact budget compare complete receipts. Diagnostic only, no timing claim, single thread. Store accepted metadata by key (replaced entry never probed again until a new accepted store; tables reset per search).
# Experimental context guard on actual Jass TT cutoff
Use same accepted-store provenance as passive audit. For actual cutoff only, require same clock and same ordered trailing engine-hash path and same was_null flag. No change to TT move ordering, score used in singular extension, replacement or root store. This is intentionally a diagnostic intervention, not a proof of selective search safety. If metadata missing, block. Use same RC1+direct+weights, h10 fixed node cap and roots as passive; compare score/move, completed depth, nodes, counts. Time not measured (shadow observer expensive). Changes at equal node budget do not demonstrate correctness or strength. Follow up only with independent high-budget reference/Scan or fixed-horizon evaluation; no production modification.

## Passive audit results
1,958,336 nodes and 905984 evals; every ROOT and STATIC/READY receipt identical to uninstrumented direct. 149391 actual TT cutoffs, 115903 same clock and ordered trailing engine-hash history, 33488 mismatched (22.42%), of which 17204 same clock/different suffix and 16284 differ clock and suffix; 0 missing accepted origin and 0 unmatched stores. Gated endgame 58324 cutoffs of which 28256 different context (48.45%). Different ply 5023, null flag different 1257. Context mismatch alone does NOT prove error; these are cutoff observations, not unique positions or game frequency. Accepted store-hook preserves slot geometry and only records successful writes. Passive telemetry no CPU claim.

## Full path gate experiment
96 generated roots exact node cap32k, h10; forbid only cutoff if clock/suffix/null flag differ, other TT consumers unchanged. 1,958,336→2,006,643 nodes (+2.47%), 20 score changes, 5 move changes, 5 completed-depth changes, 4 move changes at equal completed depth. This establishes search sensitivity, not correctness. Compare exactly these five disagreements with Scan 3.1 independent search at 50k/200k/800k nodes, reconstructed full legal play from start, root plus both child actions, no tablebase/book, one thread. In the 800k reference, case 6439939446920481283 guard 17-11 matches Scan root, child scores root perspective +0.18 vs base 0 (consistent three budgets); case 528752633314322200 base 36-18 child +5.04 vs guard 36-4 +4.79 (Scan root 15-20), consistent base preference three budgets. Two cases both already in decisive loss zone (mate-type scores -99.xx, do not rank small mate distances as centipawns); fifth <0.02 pawn difference, neither matches Scan root. Child horizons differ, so reference is not exact regret. No consistent direction and added search nodes, **reject broad gate as candidate**. Explore clock-only near-D25 guard on distinct preselected high-clock real game roots; no tuning on this set, no production modification. 

## Raw count receipts
```text
mtdp_models/actual_tt_context_rc1/lot_0.log:READY 922813 425345
mtdp_models/actual_tt_context_rc1/lot_0.log:CONTEXT probes=140831 cut=69925 exact=2238 lower=60520 upper=7167 missing=0 same=55029 clockdiff=0 pathdiff=6711 both=8185 plydiff=2445 nulldiff=566 end=29263 enddiff=12210 zero=49528 stores=188750 accepted=186594 unmatched=0 pending_lost=2155
mtdp_models/actual_tt_context_rc1/lot_1.log:READY 1035523 480639
mtdp_models/actual_tt_context_rc1/lot_1.log:CONTEXT probes=157590 cut=79466 exact=2326 lower=68696 upper=8444 missing=0 same=60874 clockdiff=0 pathdiff=10493 both=8099 plydiff=2578 nulldiff=691 end=29061 enddiff=16046 zero=55613 stores=209271 accepted=206595 unmatched=0 pending_lost=2676
mtdp_models/actual_tt_context_rc1/guard/lot_0.log:READY 942942 442549
mtdp_models/actual_tt_context_rc1/guard/lot_0.log:CONTEXT probes=148135 cut=78060 exact=2463 lower=62227 upper=13370 missing=0 same=60138 clockdiff=0 pathdiff=8268 both=9654 plydiff=4607 nulldiff=1605 end=36167 enddiff=15314 zero=54731 stores=194996 accepted=187640 unmatched=0 pending_lost=7356 guard_block=19727
mtdp_models/actual_tt_context_rc1/guard/lot_1.log:READY 1063701 502370
mtdp_models/actual_tt_context_rc1/guard/lot_1.log:CONTEXT probes=162610 cut=87327 exact=2563 lower=68939 upper=15825 missing=0 same=66348 clockdiff=0 pathdiff=10904 both=10075 plydiff=4867 nulldiff=1307 end=35784 enddiff=18326 zero=61375 stores=219266 accepted=210731 unmatched=0 pending_lost=8534 guard_block=22935

```
## Scan summary (root and child perspective, depth/score in pawns/nodes/done)
```text
6039395813114332010 50000 31-26 31-27 (13, '-6.78', 49039, 'done move=21-17 ponder=23-28') (12, '99.38', 13519, 'done move=3-8 ponder=21-17') (12, '99.85', 31758, 'done move=23-12 ponder=21-16')
6039395813114332010 200000 31-26 31-27 (16, '-97.86', 58957, 'done move=21-17 ponder=23-28') (13, '99.89', 169222, 'done move=23-7 ponder=36-31') (13, '99.85', 123417, 'done move=23-12 ponder=21-16')
6039395813114332010 800000 31-26 31-27 (16, '-99.84', 662750, 'done move=21-17 ponder=23-7') (19, '99.89', 744691, 'done move=23-7 ponder=36-31') (16, '99.85', 742113, 'done move=23-12 ponder=21-16')
6439939446920481283 50000 17-12 17-11 (12, '0.18', 32449, 'done move=17-11 ponder=24-29') (12, '0.00', 33844, 'done move=24-19 ponder=12-7') (12, '-0.15', 36964, 'done move=24-13 ponder=31-26')
6439939446920481283 200000 17-12 17-11 (16, '0.18', 190440, 'done move=17-11 ponder=24-13') (15, '0.00', 134999, 'done move=24-19 ponder=12-7') (15, '-0.18', 159617, 'done move=24-13 ponder=31-26')
6439939446920481283 800000 17-12 17-11 (19, '0.19', 703316, 'done move=17-11 ponder=24-19') (19, '0.00', 631611, 'done move=24-19 ponder=12-7') (18, '-0.18', 618739, 'done move=24-19 ponder=11-6')
528752633314322200 50000 36-18 36-4 (12, '4.10', 48520, 'done move=15-20 ponder=16-32') (12, '-4.07', 40869, 'done move=16-32 ponder=15-20') (11, '-3.85', 45468, 'done move=16-38 ponder=4-18')
528752633314322200 200000 36-18 36-4 (15, '4.75', 190426, 'done move=15-20 ponder=16-32') (16, '-4.67', 193002, 'done move=16-2 ponder=17-21') (14, '-4.22', 172007, 'done move=16-38 ponder=4-18')
528752633314322200 800000 36-18 36-4 (18, '5.11', 667956, 'done move=15-20 ponder=16-32') (19, '-5.04', 624984, 'done move=16-2 ponder=17-21') (17, '-4.79', 610063, 'done move=16-32 ponder=15-20')
1845649497707405919 50000 14-20 23-29 (11, '-99.25', 21403, 'done move=14-20 ponder=16-11') (12, '99.91', 46104, 'done move=31-27 ponder=22x31x27') (11, '99.91', 45461, 'done move=31-27 ponder=22x31x27')
1845649497707405919 200000 14-20 23-29 (19, '-99.90', 185585, 'done move=14-20 ponder=8-24') (22, '99.91', 198356, 'done move=31-27 ponder=22x31x27') (20, '99.91', 193394, 'done move=31-27 ponder=22x31x27')
1845649497707405919 800000 14-20 23-29 (54, '-99.90', 796078, 'done move=14-20 ponder=8-24') (61, '99.91', 792626, 'done move=31-27 ponder=22x31x27') (55, '99.91', 787659, 'done move=31-27 ponder=22x31x27')
15888738212167295371 50000 2-8 2-16 (11, '-0.19', 34959, 'done move=2-19 ponder=20-25') (11, '0.18', 37393, 'done move=20-25 ponder=8-19') (11, '0.19', 40508, 'done move=27-18 ponder=16-32')
15888738212167295371 200000 2-8 2-16 (15, '-0.18', 158179, 'done move=2-19 ponder=20-25') (14, '0.18', 157317, 'done move=27-32 ponder=8-30') (14, '0.18', 151101, 'done move=27-18 ponder=16-2')
15888738212167295371 800000 2-8 2-16 (19, '-0.24', 758931, 'done move=2-19 ponder=27-16') (19, '0.24', 660458, 'done move=20-25 ponder=8-19') (20, '0.25', 757536, 'done move=27-18 ponder=16-2')

```
## Patch (passive instrumentation, then guard)
```diff
--- a/src/search.cpp
+++ b/src/search.cpp
@@ -1,3 +1,4 @@
+#include "context.hpp"
 // SPDX-License-Identifier: AGPL-3.0-or-later
 // Copyright (c) 2026 Jean-François Collin
 
@@ -942,6 +943,10 @@
     { BD_TIME(tt); tt_hit = tt->probe(hash, tt_entry); }
     if (tt_hit) ++tt_hits;
     if (depth_one_trace && tt_hit) ++depth_one_trace->tt_hits;
+    if (tt_hit) { const int shadow_s=score_from_tt(tt_entry.score,ply); const auto b=tt_entry.bound();
+        const bool shadow_cut=tt_entry.depth>=depth&&(b==Bound::Exact||(b==Bound::Lower&&shadow_s>=beta)||(b==Bound::Upper&&shadow_s<=alpha));
+        mtdp_ctx::hit(hash,pos.halfmove_clock(),ply,was_null,hash_path,int(b),bool(pos.white_kings()|pos.black_kings())&&popcount(pos.occupied())<=12,shadow_cut);
+    }
     if (tt_hit && tt_entry.depth >= depth) {
         const int s = score_from_tt(tt_entry.score, ply);
         if (tt_entry.bound() == Bound::Exact) {
@@ -1611,6 +1616,7 @@
         else if (best > alpha_orig) bound = Bound::Exact;
         else                        bound = Bound::Upper;
 
+        mtdp_ctx::pending(hash,pos.halfmove_clock(),ply,was_null,hash_path);
         { BD_TIME(tt); tt->store(hash, pack_move(best_move),
                                  score_to_tt(best, ply), depth, bound); }
     }
@@ -1746,6 +1752,7 @@
         return res;
     }
 
+    mtdp_ctx::reset();
     Searcher s;
     s.tt        = &tt;
     s.params    = limits.params;
@@ -2100,6 +2107,7 @@
         res.depth    = depth;
         res.completed_depth = depth;
 
+        mtdp_ctx::pending(root_hash,pos.halfmove_clock(),0,false,game_history);
         tt.store(root_hash, pack_move(iter_best),
                  score_to_tt(iter_score, /*ply=*/0),
                  depth, Bound::Exact);
--- a/src/tt.cpp
+++ b/src/tt.cpp
@@ -1,3 +1,4 @@
+#include "context.hpp"
 // SPDX-License-Identifier: AGPL-3.0-or-later
 // Copyright (c) 2026 Jean-François Collin
 
@@ -85,6 +86,7 @@
     dest->score     = static_cast<std::int16_t>(score);
     dest->depth     = static_cast<std::int8_t>(depth);
     dest->set_bound_gen(bound, current_gen_);
+    mtdp_ctx::accepted(key);
 }
 
 std::size_t TranspositionTable::size() const noexcept {
--- a/search_context.cpp
+++ b/search_guard.cpp
@@ -947,7 +947,7 @@
         const bool shadow_cut=tt_entry.depth>=depth&&(b==Bound::Exact||(b==Bound::Lower&&shadow_s>=beta)||(b==Bound::Upper&&shadow_s<=alpha));
         mtdp_ctx::hit(hash,pos.halfmove_clock(),ply,was_null,hash_path,int(b),bool(pos.white_kings()|pos.black_kings())&&popcount(pos.occupied())<=12,shadow_cut);
     }
-    if (tt_hit && tt_entry.depth >= depth) {
+    if (tt_hit && tt_entry.depth >= depth && mtdp_ctx::allow(hash,pos.halfmove_clock(),was_null,hash_path)) {
         const int s = score_from_tt(tt_entry.score, ply);
         if (tt_entry.bound() == Bound::Exact) {
             if (trace) { trace->tt_cutoff = true; trace->first_resolution_stage = "tt_exact"; }

```
## Provenance observer
```cpp
#pragma once
#include "zobrist.hpp"
#include <cstdint>
#include <vector>
namespace jass { namespace mtdp_ctx {
void reset();
void pending(ZobristHash key, int clock, int ply, bool is_null, const std::vector<ZobristHash>& path);
void accepted(ZobristHash key);
void hit(ZobristHash key, int clock, int ply, bool is_null, const std::vector<ZobristHash>& path, int bound, bool end, bool cutoff);
}}
#include "context.hpp"
#include "scan_eval.hpp"
#include <unordered_map>
#include <algorithm>
#include <iostream>
namespace jass { namespace mtdp_ctx {
struct Meta{int clock=0,ply=0;bool is_null=false;std::vector<ZobristHash> tail;};
struct Counts{uint64_t probes=0,cut=0,exact=0,lower=0,upper=0,missing=0,same=0,clockdiff=0,pathdiff=0,both=0,plydiff=0,nulldiff=0,end=0,enddiff=0,zero=0,stores=0,accepted=0,unmatched=0,pending_lost=0;};
thread_local std::unordered_map<ZobristHash,Meta> map;thread_local Meta pend;thread_local ZobristHash pkey=0;thread_local bool valid=false;thread_local Counts c;
Meta capture(int clock,int ply,bool is_null,const std::vector<ZobristHash>& path){Meta m;m.clock=clock;m.ply=ply;m.is_null=is_null;size_t n=std::min(path.size(),size_t(std::max(clock,0)));m.tail.assign(path.end()-n,path.end());return m;}
void reset(){map.clear();valid=false;}
void pending(ZobristHash key,int clock,int ply,bool is_null,const std::vector<ZobristHash>& path){++c.stores;if(valid)++c.pending_lost;pend=capture(clock,ply,is_null,path);pkey=key;valid=true;}
void accepted(ZobristHash key){++c.accepted;if(!valid||key!=pkey){++c.unmatched;map.erase(key);return;}map[key]=std::move(pend);valid=false;}
void hit(ZobristHash key,int clock,int ply,bool is_null,const std::vector<ZobristHash>& path,int bound,bool end,bool cutoff){++c.probes;if(!cutoff)return;++c.cut;c.exact+=bound==1;c.lower+=bound==2;c.upper+=bound==3;c.end+=end;auto it=map.find(key);if(it==map.end()){++c.missing;return;}auto& m=it->second;auto q=capture(clock,ply,is_null,path);bool cd=m.clock!=q.clock,pd=m.tail!=q.tail;
 c.same+=!cd&&!pd;c.clockdiff+=cd&&!pd;c.pathdiff+=pd&&!cd;c.both+=cd&&pd;c.plydiff+=m.ply!=ply;c.nulldiff+=m.is_null!=is_null;c.zero+=m.clock==0&&clock==0;c.enddiff+=end&&(cd||pd);
}
}}
namespace jass { extern "C" void mtdp_shadow_init(const scan_eval::ScanWeights*){} extern "C" void mtdp_shadow_print(){const auto&s=mtdp_ctx::c;std::cout<<"CONTEXT probes="<<s.probes<<" cut="<<s.cut<<" exact="<<s.exact<<" lower="<<s.lower<<" upper="<<s.upper<<" missing="<<s.missing<<" same="<<s.same<<" clockdiff="<<s.clockdiff<<" pathdiff="<<s.pathdiff<<" both="<<s.both<<" plydiff="<<s.plydiff<<" nulldiff="<<s.nulldiff<<" end="<<s.end<<" enddiff="<<s.enddiff<<" zero="<<s.zero<<" stores="<<s.stores<<" accepted="<<s.accepted<<" unmatched="<<s.unmatched<<" pending_lost="<<s.pending_lost<<std::endl;}}

```
