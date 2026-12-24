# 28 — Same board, incompatible optimal actions: real histories

Hypothesis: board and trait alone are not sufficient for exact decision-only equivalence when repetitions count. Select before evaluating: for each game with repeated pre-move structural FEN in real tournament corpus, choose one pair of first and second occurrences uniformly using seed 24122029, then shuffle and take 64 games per cohort. Exclude terminal roots, replay seed+opening and full legal path using same CURRICULUM; verify FEN. Both observations are genuine legal prefixes of same game, not hypothetical edited states. Reference fixed horizon with no-move +/-30000, D3 structural exact, 50-ply draw and static evaluation. Cap 60k per root for reference, record abstentions. Board-only diagnostic on previous independent sample at h6 had no observed mismatches (46 complete); absence of counterexample not proof.

| Depth | Complete pairs | Value changes | First-best move changes | No D25 possible | Value changes among no D25 | First-best move changes among no D25 |
|---|---:|---:|---:|---:|---:|---:|
|4|128|29|29|117|18|18|
|5|124|24|22|110|12|12|
|6|77|13|13|71|8|9|

Clock-safe means max initial halfmove plus horizon strictly <50; thus any difference in that subset is due to repetition history, not the clock rule. Exact full-window evaluation of **every legal root action** at h4 (150k cap) completed all 128 pairs: 36 different optimal sets, **16 disjoint optimal sets**; 10 disjoint among 117 clock-safe pairs. This falsifies a shared exact-optimal decision on board/trait equivalence, not merely a different tie-break. Example elo_400 opening 158,opt_white false, prefixes 194 and 198 moves, W:WK7:BK1,K50, halfmove 14/18, prior count 0/1, exact h4 scores -19 and 0, optimal index {2} vs {0}; transferring optimal choice incurs 17 cp (first to second) and 1 cp (second to first). No D25 reaches. All scores from fixed horizon; not game-theoretic WDL or actual Jass selective errors. Sample intentionally enriched in repetitions; not population error-rate. Actual Jass path loop treats one previous encounter as draw, so its semantics differ and must be studied separately. Constructed proofs and diagnostics must respect this distinction.

Next: compute full per-action regret and minimax common action gap for these pairs; then isolate minimum score-blind history information (counts of nearby reachable repeated states and horizon-based non-reachability certificates) and compare conservative/certified TT against actual board-only on fixed-horizon search. No release or weight changes.

## Reproduction
Generator:
```python
import json,pathlib,random
root=pathlib.Path('../..');rng=random.Random(24122029)
for name in ['elo_400','elo_confirm_400']:
 p=root/name;pool=json.loads((p/'openings.json').read_text());cases=[]
 for f in p.glob('games_*.jsonl'):
  for line in f.open():
   g=json.loads(line);op=pool[g['id']];b={};parts=op['state'].split()[-1].split(':');trait=parts[0];seen={};pairs=[]
   for side in parts[1:]:
    for v in side[1:].split(','):
     if v:b[int(v[1:] if v.startswith('K') else v)]=(side[0],v.startswith('K'))
   for i,m in enumerate(g['moves']):
    fen=trait+':'+':'.join(c+','.join(('K' if k else '')+str(s) for s,(x,k) in sorted(b.items()) if x==c) for c in ('W','B'))
    if len(b)<=12 and any(k for c,k in b.values()):
     if fen in seen and len(seen[fen])==1:pairs.append((seen[fen][0],i,fen))
     seen.setdefault(fen,[]).append(i)
    f0,t,nc,prom,mask=map(int,m[1].split());c,k=b.pop(f0);caps=[sq for sq in range(1,51) if mask>>(sq-1)&1];assert len(caps)==nc and all(b[sq][0]!=c for sq in caps)
    for sq in caps:del b[sq]
    b[t]=(c,k or bool(prom));trait='B' if trait=='W' else 'W'
   if pairs:
    i,j,fen=rng.choice(pairs);cases.append((g,op,i,j,fen))
 rng.shuffle(cases);cases=cases[:64]
 with open(f'rep_{name}.txt','w') as f:
  f.write(str(2*len(cases))+'\n')
  for g,op,i,j,fen in cases:
   for n in (i,j):
    f.write(f"{op['seed']} {op['plies']} {n} {g['id']} {int(g['opt_white'])} {fen}\n")
    for m in g['moves'][:n]:f.write(m[1]+'\n')
 print(name,'pairs',len(cases))

```
Source alongside.

## Common decision minimax regret
For each pair let g=min_a max(V1−Q1(a),V2−Q2(a)). Exact distribution in cp from full action vectors: 0:112, 1:5, 2:4, 3:3, 5:1, 6:2, 8:1. Clock-safe 117 cases: 0:107, 1:3, 2:3, 3:1, 5:1, 6:1, 8:1. Thus board+trait can share an ε-optimal move for all tested pairs at ε=8 cp; 16 exact incompatibilities are genuine but worst common regret modest in these h4 evaluations. Maximum 8 cp in elo_confirm_400 opening 175 opt_white=false, moves 240/244, W:WK2:BK6,K49,K50, clocks 12/16, prior counts 0/1. This is a sample-level guarantee only, not a population-wide bound or WDL.
