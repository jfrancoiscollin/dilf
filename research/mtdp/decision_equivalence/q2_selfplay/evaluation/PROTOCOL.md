# Q2 prospective self-play · score freeze v1 · 2026-12-05

Inputs: exactly the 2,997 frozen targets in the cohort receipt, original
reference/test split, no score-dependent target selection. Synthetic play,
all target plies even (white to move); no human or black-to-move generalization.

Reference: pinned Scan 3.1 commit 7aae17e7b7bfc47744601afb1ee7655e18983ce5,
distributed scan_linux, pinned data and config, HUB, one thread, book and
tablebases disabled, TT reset each successor, depth 8, fresh history.
All FMJD legal actions generated independently with king-origin-v1.
Each successor scored independently; deny a position any metric if any
action lacks a verified score. No-legal-move successor is +10000 for mover.
Use exact depth-8 integer HUB-derived score, except an early result strictly
outside [-8000,8000] explicitly emitted at a lower depth is accepted only
when no exact depth was emitted; report count/range and use category distances
separately. Never replace a missing ordinary score. Root categories are
loss < -8000, ordinary [-8000,8000], win > 8000, not calibrated WDL.
Technical fixture only: initial board (absent from frozen targets).
Partition receipts pinned before either scoring partition. Scoring test
may be computed in parallel, but rankings are built from reference alone;
write rankings and their receipt before evaluating with test scores.

Eligibility: at least two moves; both sides kingless; all actions quiet,
non-promoting; any other position abstains and requires engine fallback.
Main methods L/LCB/Q use frozen fmjd_export signatures plus full exact
action catalogue. Local R1 (primary), R2 and R3 (diagnostic) use the
archived diagonal origin/destination neighborhood. Full transfer only
when *every* legal descriptor is distinct within each board and the entire
sorted descriptor catalogue matches across reference/test. Index each
separately, use mean source per-position regret by matched action. Ties
in first pick break by ascending numeric path/captures/promotion; for
recall@3 bracket all ties, including the reference tie at cut. An eligible
board without a match uses legal order; do not promote partial match to
full coverage. Seeded SHA256 random order (seed string q2-v1-control).
Every ranking lists all actions once. No reference scores from test.
Score-blind fraction and cluster count for transfer coverage, before labels.

Separately, non-deployable diagnostic: actionwise matching with partial
coverage. Locally ambiguous actions neither train nor transfer. Require
two distinct reference opening families per descriptor; use mean
(score minus per-position mean score), unmatched or ambiguous = zero;
compare same scheme absolute normalized origin/destination vs radius
1/2/3 (R1 hypothesis). Report coverage of any and of all actions; this
does not satisfy bijection and cannot justify integration. No tuning.
No search savings are measured.

Report all positions, fallback counts, eligible/full/covered informative
positions (more than 3 moves) separately, missing scores per partition,
tie-aware top1, top3 interval (all reference actions at or above third
rank are relevant), first-action regret all units and ordinary-only,
severe drops from non-forced-loss to forced loss, pairwise rank sign
agreement on strictly ordered reference pairs (prediction ties = 0.5).
Report paired cluster bootstrap of recall lower bound, 5000 replicates,
seed 20261205, by opening family, with Kish effective count and biggest
share. Forced and tactical do not enter transfer quality; count in total
and mark for reference-engine fallback, not free successes. Primary
quality denominator: eligible with >3 actions and complete scores.
Report analogous paired comparison restricted to transferred R1 boards
if any, but do not infer generalization from sparse samples.
For Q2 screen, strict R1 must have >=5% eligible coverage, demonstrable
extra compression over L/LCB, >=30 effective covered families and no
family >10%; no-go if any of these fail, leakage/domain violations,
or lower 95% recall@3 difference vs strongest of L/LCB/legal/random < -0.01.
Any incomplete reference scoring blocks positive gate. No production changes.
