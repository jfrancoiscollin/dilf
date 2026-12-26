# MTDP — convex decision certificates with native rounded Jass scores (2026-12-26)
 
## New result
The strategy witness certificate remains valid when Jass's affine evaluation is followed by sign-dependent drawish scaling, integer rounding/truncation, saturation and terminal constants. This extends [the affine theorem](mtdp-search-strategy-witness-loss.md), not a claim about selective search, transposition cutoffs, or Elo.

Let x=100 times the raw affine value in root-player POV (no FM terms). Fix the leaf's material, so its two scaling factors a,b are independent of weights: a for x<0, b otherwise, each in {1/8,1/2,1}. Then g(x)=a*x for x<0 and b*x otherwise. The exact native static evaluator rounds in White POV first with floor(z+0.5), then applies the integer drawish division, converts POV and clips to [-M,M], M=20000. Because g is continuous and 1-Lipschitz, rounding contributes ≤0.5cp and truncation contributes <1cp, so before clipping the deviation from g is ≤δ=1.5cp (with small floating-point guard in code).

Fix an anchor x0 and m=a if x0<0, b otherwise. Construct global envelopes:
- If a≤b, g is convex = max(a*x,b*x): lower l=m*x; upper u=max(a*x,b*x).
- If a>b, g is concave = min(a*x,b*x): lower l=min(a*x,b*x); upper u=m*x.

l is concave and u convex; both agree with g at the anchor. The clipped native score is bracketed by L=min(M,l−δ), U=max(−M,u+δ). This direction of clipping preserves concavity/convexity and validity: lower may extend below −M and upper above +M, deliberately. Terminal leaves have L=U=their fixed score.

For a fixed MAX strategy on target t, take the minimum L across all leaves reachable under every MIN response. For each competing action a, take the maximum U across all leaves reachable under its fixed MIN strategy and every MAX response. Thus L_t ≤ Q_t and U_a ≥ Q_a for the exact finite tree of **native** leaf scores. For any nonnegative teacher regret c with c(t)=0, define:
 
L_cert(θ) = max(0, max_{a:c(a)>0}(c(a)+U_a(θ)−L_t(θ))).
 
The functions L_t and U_a are respectively concave and convex in affine weights; L_cert is convex and upper-bounds both the exact direct minimax loss and the teacher cost of *every* maximizing action (even ties or changed internal variants). No single-PV shortcut. Valid even when sign changes or score clipping becomes active. Tightness may be poor for large perturbations in saturating regions; the test demonstrates this explicitly. For learning with known trust regions, tighter fixed envelopes can be derived next. 

## Actual legal-tree checks
C++ RC2 instrumented only to expose the raw White-POV pre-rounding score, same evaluator and CURRICULUM weights SHA256 `319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1`. Two independent cohorts, 72 roots each (24/phase), seeds 20270351 and 20270353; disjoint even under rotation/color symmetry. Each root drawn from a separate random legal trajectory, no score selection, not claimed representative self-play. Tree H3 + complete mandatory capture closure; engine legal moves, majority capture, promotion, clock and repeated-state history; terminal no-move score ±30000 adjusted by ply, 25-move and threefold draws zero. Reference target and clipped cost c=min(50,max(0,regret−10)) from the anchor on this same fixed tree. 16 weight variants per cohort (anchor, zero, scales 10/−1/100, 11 mild perturbation strengths on quantized weights; no change to champion). Includes native sign switches, saturation and terminal leaves. Actual native score reconstructed exactly from raw coordinate and material at each evaluated leaf.
 
| Cohort | Roots | Actions | Full leaves | Witness distinct leaves | Leaf-bound checks | Tree/weight checks | Timing |
|---|---:|---:|---:|---:|---:|---:|---|
| Initial | 72 | 722 | 57,722 | 4,737 | 923,552 | 1,152 | non-counterbalanced exploratory |
| Holdout | 72 | 691 | 51,223 | 4,771 | 819,568 | 1,152 | alternating crossover, 4 repeats |
 
Combined **1,743,120 leaf bounds and 2,304 tree/weight cases, zero violations**. 212,427 leaf sign changes and 54,284 saturations; 667 changed best indices. Full leaf counts 108,945 versus 9,508 witness leaf indices (−91.27% potential leaf reads); terminal cases included. On holdout, timing measured same pinned AMD EPYC 7763 core 4: full leaf evaluation + minimax traversal 0.67944s, witness evaluation + certified bound 0.08394s (−87.65%). Four repeats alternating order, with identical witness evaluations compared against full evaluation. Extraction/setup 0.031s outside repeated evaluation; no training gradient, export or full optimizer cost measured. The anchor teacher exactly gives zero loss in both cohorts for the chosen costs, but extreme 100× weight scaling causes loose certificates, not invalid ones. This is a fixed-tree surrogate, **not** a proof of native selective search or Elo improvement.

[Code + diagnostic diff](mtdp-native-rounded-witness-code.txt) · [Raw output, root FENs and provenance](mtdp-native-rounded-witness-results.txt). 
 