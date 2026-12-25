# Confirmation des gardes NMP sur 49 ouvertures disjointes du pilot

25 décembre 2026. 49/49 positions préfixées, chacune d'une ouverture absente des 142 ouvertures du pilot de 189 cas. 24 défaites, 11 nulles et 14 victoires. Après confirmation Scan 400/1200ms, 14 écarts stables non-mate, 23 instables et 12 missing/mate. Les quatre bras Jass corrigé ont utilisé exactement 1,6M nœuds par enfant, 112 recherches au total, aucune valeur mate ou manquante. Poids CURRICULUM inchangés.

| Bras | Positif | >=0,50 | <=-0,50 | Médiane delta | CPU médian apparié vs base |
|---|---:|---:|---:|---:|---:|
| Base | 9/14 | 5 | 2 | 0,21 | 1 |
| Sans NMP | 10/14 | 7 | 0 | 0,515 | 0,978 |
| NMP off <=12 pièces | 10/14 | 7 | 1 | 0,505 | 1,002 |
| NMP off <=24 pièces | 10/14 | 7 | 0 | 0,515 | 0,972 |

Les trois variantes ont 3 améliorations et 2 dégradations de préférence par rapport à la base (+7,14 pp, IC95 [-21,43 ; +35,71]). Sur cinq défaites, 2/5 → 4/5 ; sur neuf non-défaites, 7/9 → 6/9. Signal directionnel cohérent mais non robuste. Aucun choix de production ou supériorité du gate24 ne peut être considéré validé; les marges plus fortes ne prouvent pas de gain Elo. Ne pas retuner les seuils sur cet échantillon. Tester en jeu apparié à cadence identique, sélection d'ouvertures totalement nouvelles, même architecture et poids, référence RC2 PR1098, avant tout changement. Ne pas lancer le réentraînement réel avant le PC de JF.

## Sortie

```text
CASES 49 Counter({'unstable': 23, 'stable': 14, 'missing_or_mate': 12}) Counter({0.0: 24, 1.0: 14, 0.5: 11})
base1600k missing/mate 0 full cap 28 / 28
no_nmp missing/mate 0 full cap 28 / 28
gate12 missing/mate 0 full cap 28 / 28
gate24 missing/mate 0 full cap 28 / 28

STRATUM all 14
base1600k positive 9 strong 5 opposed 2 median 0.21 avg_depth 19.75 median_cpu 1171.6
no_nmp positive 10 strong 7 opposed 0 median 0.515 avg_depth 19.54 median_cpu 1118.1
  vs base + / - 3 2 delta_pp 7.14 CI95 -21.43 35.71 median CPU ratio 0.978
gate12 positive 10 strong 7 opposed 1 median 0.505 avg_depth 19.54 median_cpu 1128.5
  vs base + / - 3 2 delta_pp 7.14 CI95 -21.43 35.71 median CPU ratio 1.002
gate24 positive 10 strong 7 opposed 0 median 0.515 avg_depth 19.5 median_cpu 1114.0
  vs base + / - 3 2 delta_pp 7.14 CI95 -21.43 35.71 median CPU ratio 0.972

STRATUM loss 5
base1600k positive 2 strong 1 opposed 2 median -0.4 avg_depth 20.5 median_cpu 1192.1
no_nmp positive 4 strong 2 opposed 0 median 0.47 avg_depth 20.7 median_cpu 1136.9
  vs base + / - 2 0 delta_pp 40.0 CI95 0 80.0 median CPU ratio 0.901
gate12 positive 4 strong 2 opposed 1 median 0.22 avg_depth 20.9 median_cpu 1158.5
  vs base + / - 2 0 delta_pp 40.0 CI95 0 80.0 median CPU ratio 1.006
gate24 positive 4 strong 2 opposed 0 median 0.47 avg_depth 20.7 median_cpu 1135.6
  vs base + / - 2 0 delta_pp 40.0 CI95 0 80.0 median CPU ratio 0.916

STRATUM non-loss 9
base1600k positive 7 strong 4 opposed 0 median 0.3 avg_depth 19.33 median_cpu 1132.0
no_nmp positive 6 strong 5 opposed 0 median 0.56 avg_depth 18.89 median_cpu 1099.3
  vs base + / - 1 2 delta_pp -11.11 CI95 -44.44 22.22 median CPU ratio 0.986
gate12 positive 6 strong 5 opposed 0 median 0.56 avg_depth 18.78 median_cpu 1088.5
  vs base + / - 1 2 delta_pp -11.11 CI95 -44.44 22.22 median CPU ratio 0.998
gate24 positive 6 strong 5 opposed 0 median 0.56 avg_depth 18.83 median_cpu 1053.4
  vs base + / - 1 2 delta_pp -11.11 CI95 -44.44 22.22 median CPU ratio 1.011
```

## Script de rapport

```python
import json,collections as C,statistics as S,random
from pathlib import Path
P=Path(__file__).resolve().parent
R=[json.loads(l) for f in sorted(P.glob('gate_*.jsonl')) for l in f.open()]
A=['base1600k','no_nmp','gate12','gate24']
assert len(R)==len(set(r['id'] for r in R))
print('CASES',len(R),C.Counter(r['status'] for r in R),C.Counter(r['outcome'] for r in R))
Q=[r['ablation'] for r in R if r['status']=='stable']
def valid(r,a):return all(v['q'] is not None and abs(v['q'])<90 for v in r['arms'][a].values())
for a in A:
 print(a,'missing/mate',sum(not valid(r,a) for r in Q),'full cap',sum(v['nodes']==1600000 for r in Q for v in r['arms'][a].values()),'/',2*len(Q))
Q=[r for r in Q if all(valid(r,a) for a in A)]
def delta(r,a):return r['arms'][a]['best']['q']-r['arms'][a]['played']['q']
def stat(rows,tag):
 print('\nSTRATUM',tag,len(rows))
 for a in A:
  D=[delta(r,a) for r in rows];cpu=[sum(v['cpu'] for v in r['arms'][a].values()) for r in rows]
  print(a,'positive',sum(d>0 for d in D),'strong',sum(d>=.5 for d in D),'opposed',sum(d<=-.5 for d in D),'median',round(S.median(D),3) if D else None,'avg_depth',round(S.mean(v['depth'] for r in rows for v in r['arms'][a].values()),2) if rows else None,'median_cpu',round(S.median(cpu),1) if cpu else None)
  if a=='base1600k' or not rows:continue
  v=[int(delta(r,a)>0)-int(delta(r,'base1600k')>0) for r in rows];rng=random.Random(20261225);boot=sorted(S.mean(rng.choices(v,k=len(v))) for _ in range(5000))
  print('  vs base + / -',v.count(1),v.count(-1),'delta_pp',round(100*S.mean(v),2),'CI95',round(100*boot[125],2),round(100*boot[4874],2),'median CPU ratio',round(S.median(c/sum(x['cpu'] for x in r['arms']['base1600k'].values()) for r,c in zip(rows,cpu)),3))
stat(Q,'all')
scores={r['id']:r['outcome'] for r in R}
stat([r for r in Q if scores[r['id']]==0],'loss')
stat([r for r in Q if scores[r['id']]!=0],'non-loss')
```
