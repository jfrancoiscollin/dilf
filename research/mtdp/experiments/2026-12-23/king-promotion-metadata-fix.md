# Jass RC2 — fausses promotions lors de captures de dames

Anomalie reproduite sur develop 376bad580bf710944ecd14780c680dfa2629c9cc. `CaptureCtx` émet le drapeau promotes selon le rang de destination mais sans vérifier que la pièce qui bougeait était un pion. Deux tests miroir B:W41:BK19 et W:WK32:B10 échouent tous deux avant (260 assertions, 2 échecs) et passent après patch (260 assertions, zéro échec; perft 1–5 inchangé). Position::after et accumulator conservent une dame existante via was_king||promotes; compteur demi-coup réinitialisé par capture indépendamment du drapeau. Extension de promotion dans search.cpp peut être déclenchée à tort si ext_promotion=true (false par défaut). Le drapeau entre aussi dans l’égalité/packed TT, DSSD/TB/d3 ranking si actifs, export des datasets et features de résidu. Le test réel `extract_f6` avant/après, sur deux exemples miroir, montre correction de trois variables (legal_promotion_move_count_delta, legal_capture_promote_count_delta, opponent_reply_promote_fraction); sur les vrais coups de pion témoins aucun changement.

Sur 338 parties du benchmark Jass RC2–Scan, replay complet et validation des 338 positions finales : 45 022 demi-coups, 10 065 captures, 1 049 captures de dames. 970 drapeaux promotion, 119 faux (12,27 % des étiquettes, 0,2643 % de tous les coups). Jass 40/285, Scan 79/685 (les coups Scan sont résolus vers le générateur Jass, non une erreur chez Scan). 851 vrais. Cela prouve une contamination des étiquettes et compteurs historiques dans ce corpus, pas un effet Elo ou une contamination de tous les modèles. Pour les futurs datasets, recalculer la sémantique du drapeau et vérifier les labels/hashes; ne pas mélanger contrats de features anciens et nouveaux sans validation. Patch local uniquement, aucun poids/prod modifié; compilation complète + A/B prévue avant PR/fusion.

Patch minimal et résultats :
```diff
diff --git a/src/movegen.cpp b/src/movegen.cpp
index c85cefe..6eae9fe 100644
--- a/src/movegen.cpp
+++ b/src/movegen.cpp
@@ -57,6 +57,7 @@ struct CaptureCtx {
     Square         cur_sq{NO_SQUARE};
     Bitboard       captured_bb{0};
     std::uint8_t   captured_count{0};
+    bool           moving_king{false};
 
     MoveList* out{nullptr};
 
@@ -88,7 +89,7 @@ void emit_chain(CaptureCtx& ctx) {
     m.to           = ctx.cur_sq;
     m.num_captures = ctx.captured_count;
     m.captured     = ctx.captured_bb;   // already maintained during the chain
-    m.promotes = is_promotion_square(ctx.cur_sq, ctx.us);
+    m.promotes = !ctx.moving_king && is_promotion_square(ctx.cur_sq, ctx.us);
     for (const auto& existing : *ctx.out) {
         if (existing == m) return;
     }
@@ -178,6 +179,7 @@ void generate_captures(const Position& pos, MoveList& out) {
         extend_man_captures(ctx);
     }
 
+    ctx.moving_king = true;
     Bitboard kings = kings_us;
     while (kings) {
         const Square s = pop_lsb(kings);
diff --git a/tests/test_movegen.cpp b/tests/test_movegen.cpp
index b49b095..7a5bf9e 100644
--- a/tests/test_movegen.cpp
+++ b/tests/test_movegen.cpp
@@ -144,6 +144,25 @@ void test_man_promotes_at_end_of_capture() {
 // -----------------------------------------------------------------------------
 // Captures — kings
 // -----------------------------------------------------------------------------
+void test_existing_king_capture_to_promotion_rank() {
+    // A king ending a capture on its own promotion rank remains a king,
+    // but no new promotion takes place (important for search and labels).
+    for (const auto& fen : {"B:W41:BK19", "W:WK32:B10"}) {
+        const Position p = parse(fen);
+        MoveList ml;
+        generate_legal_moves(p, ml);
+        JASS_CHECK_EQ(ml.size(), static_cast<std::size_t>(1));
+        if (ml.size() != 1) continue;
+        const bool black = p.side_to_move() == Color::Black;
+        JASS_CHECK(contains_capture(ml, black ? 19 : 32, black ? 46 : 5,
+                                    {static_cast<Square>(black ? 41 : 10)}));
+        JASS_CHECK(!ml[0].promotes);
+        const auto next = p.after(ml[0]);
+        JASS_CHECK(next.piece_at(black ? 46 : 5) ==
+                   (black ? Piece::BlackKing : Piece::WhiteKing));
+    }
+}
+
 void test_king_capture_multiple_landings() {
     // White king at 33, black man at 28 on the NW diagonal. The king may
     // land on any empty square strictly past the captured piece — i.e. one
@@ -321,6 +340,7 @@ void run_movegen_tests() {
     test_man_through_promotion_no_promote();
     test_man_promotes_at_end_of_capture();
     test_king_capture_multiple_landings();
+    test_existing_king_capture_to_promotion_rank();
     test_king_equivalent_capture_paths_are_deduplicated();
     test_after_clears_captures_and_flips_stm();
     test_composed_halfmove_clock_hash_alias();
---FEATURE-DIFF---
--- promotion_feat_before.txt	2026-12-24 23:03:18.434598727 +0100
+++ promotion_feat_after.txt	2026-12-24 23:03:40.466696275 +0100
@@ -7,13 +7,13 @@
 mean_captured_king_count_delta 0
 unique_capture_landing_count_delta -1
 unique_capture_origin_count_delta -1
-legal_promotion_move_count_delta -1
-legal_capture_promote_count_delta -1
+legal_promotion_move_count_delta 0
+legal_capture_promote_count_delta 0
 forced_move_indicator_delta -1
 capture_landing_dispersion_delta 0
 opponent_reply_count 1
 opponent_reply_capture_fraction 1
-opponent_reply_promote_fraction 1
+opponent_reply_promote_fraction 0
 min_parent_material_delta_after_reply -1
 mean_parent_material_delta_after_reply -1
 max_parent_material_delta_after_reply -1
@@ -34,13 +34,13 @@
 mean_captured_king_count_delta 0
 unique_capture_landing_count_delta -1
 unique_capture_origin_count_delta -1
-legal_promotion_move_count_delta -1
-legal_capture_promote_count_delta -1
+legal_promotion_move_count_delta 0
+legal_capture_promote_count_delta 0
 forced_move_indicator_delta -1
 capture_landing_dispersion_delta 0
 opponent_reply_count 1
 opponent_reply_capture_fraction 1
-opponent_reply_promote_fraction 1
+opponent_reply_promote_fraction 0
 min_parent_material_delta_after_reply -1
 mean_parent_material_delta_after_reply -1
 max_parent_material_delta_after_reply -1

```

Audit reproductible :
```python
{'moves': 45022, 'opt_moves': 22448, 'captures': 10065, 'base_moves': 22574, 'promote_flag': 970, 'base_promote_flag': 685, 'true_promote': 851, 'games': 338, 'king_captures': 1049, 'opt_promote_flag': 285, 'false_promote': 119, 'opt_false_promote': 40, 'base_false_promote': 79}
[(60, False, 99, '19 46 1 1 68719476736'), (60, False, 134, '35 2 1 1 536870912'), (112, True, 109, '32 46 1 1 1099511627776'), (142, True, 102, '29 1 1 1 131072'), (82, False, 109, '32 46 1 1 1099511627776'), (82, True, 122, '45 3 2 1 549755814016'), (162, False, 148, '25 3 1 1 524288'), (10, False, 82, '35 2 1 1 4096')]
from pathlib import Path
src=Path(__file__).with_name('tactical_geometry.py').read_text()
exec(src.split('# Check all actual child boards')[0])
import collections
counts=collections.Counter();samples=[]
for c in (2,3):
 for l in (root/f'games_{c}.jsonl').read_text().splitlines():
  g=json.loads(l);o=pool[g['id']];b,s=parse(o['state'].split()[6])
  for i,x in enumerate(g['moves']):
   arm,move=x[:2];f,t,n,pr,mask=map(int,move.split())
   assert b[f-1]!='e' and b[f-1].lower()==s
   counts['moves']+=1
   counts[arm+'_moves']+=1
   if n:counts['captures']+=1
   if b[f-1].isupper() and n:counts['king_captures']+=1
   if pr:
    counts['promote_flag']+=1;counts[arm+'_promote_flag']+=1
    if b[f-1].isupper():
     counts['false_promote']+=1;counts[arm+'_false_promote']+=1
     if len(samples)<8:samples.append((g['id'],g['opt_white'],i,move))
    else:counts['true_promote']+=1
   b=apply(b,(f-1,t-1,n,bool(pr),mask));s=opp(s)
  assert parse(g['final_state'].split()[6])==(b,s),(g['id'],g['opt_white'])
  counts['games']+=1
print(dict(counts));print(samples)

```
