# MTDP — targeted correction with protected decisions (2026-12-26)

## Diagnostic (development cohort only)
On the existing 171 fresh expanded Scan-validation roots, partition by champion's persistent regret min(r50k,r200k): stable <=10cp (133), moderate 10<r<50cp (31), serious >=50cp (7). No test data used; the validation cohort was already exposed and is exploratory.

| Model | Stable A: mean change high-budget regret | Moderate A | Serious A |
|---|---:|---:|---:|
| Previous ScanTREE near-parity | +6.14cp | -6.81cp | -23.29cp |
| Expanded TREE seed 20270233 | +5.23cp | -6.13cp | -28.86cp |

For expanded TREE33 among the 133 stable A positions, 41 decisions changed; 14 improved, 23 worsened (4 equal). The 38 moderate/serious positions improved in aggregate, but the improvement was overwhelmed by collateral decision errors on the 133 stable positions. This is descriptive relative to Scan, not ground truth or causal proof.

## New objective (predefined)
Use native A search (depth12/80k nodes, exact history) on the **1,541 existing training roots only**, not the shallower H8 teacher to determine if A is stable. Previous teacher and history hashes checked; all 1,541 searches finished, 100,452,608 nodes, 1,186 stable, 264 moderate and 91 serious. No production changes.

Let qθ(s,a) be fixed-tree minimax surrogate with obligatory-capture closure, a_A native A decision, and q0 baseline surrogate. On stable training positions use a one-sided relative margin penalty
`P(s,θ)=γ/(2 m T²) Σ_a max[0,(qθ(a)-qθ(a_A))-(q0(a)-q0(a_A))-0.02]²`
where q measured in pawn-equivalent units, T=.25; 0.02 corresponds to 2cp allowed degradation. This does not require the surrogate to predict A's actual search; it penalizes worsening the margins relative to the reference. If P=0, every competitor's relative surrogate margin worsens by at most 2cp. At points where active leaves are unique, the gradient is the signed feature difference of the active leaves; the squared hinge is differentiable at threshold. This does **not** certify native selective-search behavior. On nonstable cases use clipped persistent Scan regret under softmax policy, as previously. Maintain all broad WDL samples and regularization, serious native errors sampled 3x.

Compare fixed arms γ=.25 and γ=1, λ=.25, TREEQ, otherwise previous settings (600 steps, LR=.001, L2=.02, output anchor=.08, same broad WDL, fixed seeds 20270261–63). Preserve exact-fold export and native feature-prediction verification, finite difference test. Qualification on previously used development validation only: high-budget mean regret and clipped persistent regret no worse than A and prior near-parity model, at least one improvement vs each; additionally stable subset may not degrade either metric, broad WDL NLL <= A. Any candidate passing must be confirmed on new independent openings/positions, and Elo against champion before promotion. No claims before results.

Protocol implemented as isolated training experiment; latest trained champion remains unchanged.
