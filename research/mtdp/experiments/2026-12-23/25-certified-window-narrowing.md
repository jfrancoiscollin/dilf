# 25 — Narrowing a search window by a certified TT interval

Given a previously stored valid interval [L,U] containing the fixed-horizon minimax value V and an open window (a,b), first return directly if exact, U<=a or L>=b. Otherwise a'=max(a,L), b'=min(b,U) are strictly ordered. Search with this narrower window, obtaining valid [l,u] containing V and answering it. Return [max(l,L), min(u,U)]. If the result is exact, done. If it failed low at a'=a, it still answers the original window; if a'=L>a, u<=L and V>=L imply V=L (the intersection collapses). Dually, fail-high at b'=U<b implies V=U. Thus the returned intersection always answers the original window. No inference depends on the scalar endpoint being the true score, and the original TT key is unchanged. Check every returned intersection and window answer before storage. Final full-window root score and first maximizing move must remain identical.

## Results
Discovery 50 roots across depths 3/4/5: 148 complete cases, 1036 requests, 226774 ->211047 nodes (−6.94%), 38832->35807 reads (−7.79%). Confirm on 64 different openings/positions (32 per tournament cohort), preselected using random.Random(24122026) on prior 200 position lists, excluding all opening IDs from the original endgame tests, shuffle before first 32 distinct IDs. At h4/5, 117 complete cases / 819 requests, 11 reference cap abstentions. Original -> tightened: 417750 ->388139 nodes (−7.09%), 75722 ->70230 absolute evaluations (−7.25%). All four cohort/depth slices favorable, zero violations, exact score and chosen move. Full path legal replay and history unchanged. Windows deliberately include repeated oracle-near probes, so this is not yet a production Jass gain. Next use realistic non-oracle aspiration/iterative deepening windows and measure costs without reusing this sample to tune gates. No production modification.

## Receipts and patch
```text
depth=3 roots=25 ref_cap=0 tag_cap=0 verified=25 window_queries_checked=175 nodes=7246 reads=1304 interval_cert=3000 exact_cert=44 TTexact=379 TTlower=234 TTupper=824 store_exact=1611 store_lower=713 store_upper=251 store_double=3234 violations=0
depth=3 roots=25 ref_cap=0 tag_cap=0 verified=25 window_queries_checked=175 nodes=5898 reads=985 interval_cert=2214 exact_cert=67 TTexact=315 TTlower=349 TTupper=672 store_exact=1337 store_lower=634 store_upper=198 store_double=2393 violations=0
depth=4 roots=25 ref_cap=0 tag_cap=0 verified=25 window_queries_checked=175 nodes=33591 reads=6606 interval_cert=15860 exact_cert=382 TTexact=582 TTlower=887 TTupper=1096 store_exact=7964 store_lower=804 store_upper=5847 store_double=16411 violations=0
depth=4 roots=25 ref_cap=0 tag_cap=0 verified=25 window_queries_checked=175 nodes=19463 reads=3889 interval_cert=7284 exact_cert=424 TTexact=517 TTlower=787 TTupper=1313 store_exact=4923 store_lower=633 store_upper=3617 store_double=7673 violations=0
depth=5 roots=25 ref_cap=2 tag_cap=0 verified=23 window_queries_checked=161 nodes=68363 reads=11586 interval_cert=35367 exact_cert=908 TTexact=548 TTlower=1158 TTupper=1350 store_exact=14625 store_lower=10510 store_upper=3063 store_double=37109 violations=0
depth=5 roots=25 ref_cap=0 tag_cap=0 verified=25 window_queries_checked=175 nodes=76486 reads=11437 interval_cert=37771 exact_cert=1965 TTexact=708 TTlower=1258 TTupper=4613 store_exact=16521 store_lower=10041 store_upper=3600 store_double=39745 violations=0
depth=4 roots=32 ref_cap=0 tag_cap=0 verified=32 window_queries_checked=224 nodes=52959 reads=9416 interval_cert=24910 exact_cert=526 TTexact=1152 TTlower=2104 TTupper=1961 store_exact=11967 store_lower=1411 store_upper=8427 store_double=25937 violations=0
depth=4 roots=32 ref_cap=0 tag_cap=0 verified=32 window_queries_checked=224 nodes=71562 reads=12582 interval_cert=32328 exact_cert=418 TTexact=1738 TTlower=3612 TTupper=3175 store_exact=15330 store_lower=1272 store_upper=13165 store_double=33270 violations=0
depth=5 roots=32 ref_cap=5 tag_cap=0 verified=27 window_queries_checked=189 nodes=151923 reads=27955 interval_cert=72728 exact_cert=2122 TTexact=1830 TTlower=2768 TTupper=6134 store_exact=35738 store_lower=23309 store_upper=5944 store_double=76200 violations=0
depth=5 roots=32 ref_cap=6 tag_cap=0 verified=26 window_queries_checked=182 nodes=141306 reads=25769 interval_cert=71039 exact_cert=1563 TTexact=1417 TTlower=2433 TTupper=6541 store_exact=30924 store_lower=20654 store_upper=5299 store_double=74038 violations=0
depth=4 roots=32 ref_cap=0 tag_cap=0 verified=32 window_queries_checked=224 nodes=49965 reads=8748 interval_cert=23950 exact_cert=513 TTexact=883 TTlower=1855 TTupper=1704 store_exact=11087 store_lower=1400 store_upper=8066 store_double=24970 violations=0
depth=4 roots=32 ref_cap=0 tag_cap=0 verified=32 window_queries_checked=224 nodes=67327 reads=11723 interval_cert=31097 exact_cert=408 TTexact=1259 TTlower=2849 TTupper=2911 store_exact=14166 store_lower=1259 store_upper=12853 store_double=32030 violations=0
depth=5 roots=32 ref_cap=5 tag_cap=0 verified=27 window_queries_checked=189 nodes=137398 reads=25504 interval_cert=65783 exact_cert=2018 TTexact=1149 TTlower=2385 TTupper=4819 store_exact=32248 store_lower=22166 store_upper=5583 store_double=69048 violations=0
depth=5 roots=32 ref_cap=6 tag_cap=0 verified=26 window_queries_checked=182 nodes=133449 reads=24255 interval_cert=67807 exact_cert=1518 TTexact=982 TTlower=2044 TTupper=5717 store_exact=28925 store_lower=19872 store_upper=5166 store_double=70743 violations=0
--- tagged.cpp
+++ tagged_narrow.cpp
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

```
