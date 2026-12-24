# MTDP — certified static contrast without reading shared pattern weights

## Hypotheses
Validated RC1+direct experimental runtime, CURRICULUM (8 men-only patterns, scale 1000, version 515, no FM, exact Scan rounding and drawish scaling). Compare two legal quiet king moves from the same parent. Children have identical men occupancy, both king counts, material, tempo T and side to move. These do not imply equal all features or game value. They imply all eight raw pattern values and the mid/end blending coefficients are common. 

Let M_i,E_i be integer mid/end **extras-only weighted sums** for child i; P_M,P_E the shared pattern sums. Under the six eval flags, centrality, proximity, mobility, PST, skew and material extras are integers; no fractional term in this evaluation. T=clamp(9|BM|+Σ_white rows−Σ_black rows,0,300) is integer. The pre-rounded white POV score is
x_i = −[T(P_M+M_i)+(300−T)(P_E+E_i)]/(3 scale).
On subtraction, P_M and P_E cancel. For fixed child trait σ=+1 White, −1 Black, raw STM contrast
δ = −σ [T(M_a−M_b)+(300−T)(E_a−E_b)]/3000 = N/3000.
A certificate uses only the extras weights, T, common material and trait, **zero motif table reads**; no assumption that sharing persists beyond the compared leaves.

## Certified bound including floating rounding and scaling 
Conservative feature maxima for legal reachable states: PST each ≤1; men ≤20 per camp; mobility ≤400; abs left balance≤20; centrality/proximity≤180; safe/denied ≤360; abs skew≤180; first king indicator≤1; surplus king count≤19. With the authentic weight arrays, absolute pattern bank bounds [11450,9176], extras bounds [607183,295681], total [618633,304857]. These exact integer products/sums are representable in IEEE double. In the runtime double phase computation (T/300), complementary phase, two products/addition, division by1000 and multiply100, an absolute raw-score error bound e=1e−6 cp is conservative: binary64 unit roundoff 2^−53, magnitude ≤6.2e5 before scale, even a generous 32u·6.3e5 < 3e−9. No clipping assumption (loose total bound can exceed 20000cp). Pair error ≤2e < 1/3000 cp. Thus if N is nonzero its sign gives the true raw contrast orientation under the runtime arithmetic.

Rounding R(x)=floor(x+0.5) is monotone and |R(x)−R(y)|≤ceil(|x−y|). The integer drawish transform (division with truncation toward zero by 1,2 or8 according to sign and fixed material) is monotone and 1-Lipschitz on integers, as is saturation to [−20000,20000]. Both children share the transform because material and trait are identical. Therefore valid static score difference bounds:
- N>0: [0, ceil((N+1)/3000)];
- N<0: [−ceil((−N+1)/3000),0];
- N=0: [−1,1], unless M_a=M_b and E_a=E_b, in which case expression identical gives [0,0].
Here ±1 numerator unit is larger than roundoff. Weak orientation (not strict) is preserved even if scaling or clipping flattens; no assumption about unknown common absolute pattern score or its sign.

## Real runtime test (reproducible bounded legal generation)
Seeds 19267,59009,87299,36473; 250 accepted parent samples per seed, legal random trajectories from start, length15…149, parent quiet move list with >=2 king moves; only compare quiet king moves, no capture or man move. Parent count is sampled, not claimed deduplicated. For every child verify identical men occupancy and both king counts; full RC1+direct ScanEvalNetwork::evaluate supplies independent numeric truth. Compute certificate solely from extras using integer accumulations and exact rational delta. 
- 1,000 parents, 8,313 children, 36,322 unordered comparisons (also both orientations verified). Zero bound violations. 36,313 pairs weak orientation certified, 1,663 genuine score ties. Mean width 23.1801cp, median 18cp, max205cp (compared to the naive [-40000,+40000] bound from saturation; not a fair comparison with tighter evaluative certificates).
- A candidate weakly best among **king moves** was certified on all 1,000 parent samples; this is a static post-move ordering, not best among all legal actions or at search depth>0. It is not a measured runtime speed or proof of true win/draw/loss.
- The eight common pattern contributions can be omitted from this *contrast* even when an absolute sum cache would be unprofitable. Deeper propagation only if synchronized legal trajectory/state/history/terminal guards and valid leaf contrast bounds exist. Future test: measure aligned child paths in real Jass sibling subtrees, compare exact robust regret certificates from differences vs independent bounds, cost of obtaining them including fallback. First small depth1/h2 finite full-minimax harness before introducing any selective search cut. No change to production.
