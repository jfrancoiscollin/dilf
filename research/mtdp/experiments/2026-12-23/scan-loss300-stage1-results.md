# Première passe complète : les 300 défaites RC2 face à Scan

25 décembre, 09h06. Toutes les 300 défaites exactes du tournoi ont été rejouées avec historique et état final vérifiés, 18 621 tours Jass (100ms Scan racine et, en cas de désaccord, deux enfants comparés à 100ms). L'analyse CPU utilise AMD EPYC 7763, différente du tournoi. Empreintes du moteur et poids vérifiées. 3 406 coups forcés, 7 221 accords, 6 238 désaccords comparables, 1 756 désaccords sans score exploitable (notamment réponses forcées). Pour le taux strict, exclure aussi 1 360 accords/désaccords avec scores de mat ≥90 en valeur absolue. Dénominateur final 12 099 décisions, 524 écarts Scan >=0,50. Ne pas traiter les décisions sans scores ou forcées comme correctes. Accord moteur ne prouve pas optimalité.

| Phase (pièces restantes) | Coups tranquilles éligibles | Écart ≥0,50 | Taux |
|---|---:|---:|---:|
| ≥25 | 4 542 | 49 | 1,08 % |
| 13–24 | 3 864 | 274 | 7,09 % |
| ≤12 | 3 098 | 199 | 6,42 % |
| Total | 11 504 | 522 | 4,54 % |

Prises éligibles : 2/595 (0,34 %). La majorité des prises étaient forcées. Résultat descriptif sur défaites sélectionnées, pas preuve causale ni faiblesse spécifique, car il faut connaître l'exposition sur parties non perdues et tenir compte des exclusions. La deuxième passe compare 463 pivots (au moins un par défaite), Scan 400/1200ms et Jass 1200ms après avancement des réponses forcées, et 100 parties témoins seront analysées selon le même protocole. Aucun poids / production modifié.

[Protocole stage1](scan-loss300-protocol.md) · [Stage2 et témoins](scan-loss300-deep-controls.md)

```text
LOSSES
GAMES 300 TURNS 18621
STATUS {'agree': 7221, 'forced': 3406, 'compared': 6238, 'no_score': 1756}
all {'all': 18621, 'agree': 7221, 'eligible': 12099, 'gap': 524, 'forced': 3406, 'compared': 6238, 'no_score': 1756, 'mate_excluded': 1360} RATE 4.331
capture {'all': 4035, 'forced': 3290, 'agree': 563, 'eligible': 595, 'gap': 2, 'compared': 124, 'mate_excluded': 92, 'no_score': 58} RATE 0.336
end <=12 {'all': 5512, 'agree': 2534, 'mate_excluded': 1274, 'no_score': 389, 'forced': 666, 'eligible': 3183, 'gap': 199, 'compared': 1923} RATE 6.252
end <=12 capture {'all': 730, 'forced': 550, 'compared': 49, 'eligible': 85, 'gap': 0, 'mate_excluded': 90, 'agree': 126, 'no_score': 5} RATE 0.0
end <=12 quiet {'all': 4782, 'agree': 2408, 'mate_excluded': 1184, 'no_score': 384, 'forced': 116, 'eligible': 3098, 'gap': 199, 'compared': 1874} RATE 6.423
middle 13-24 {'all': 5960, 'forced': 1245, 'compared': 1743, 'eligible': 4017, 'gap': 275, 'agree': 2360, 'no_score': 612, 'mate_excluded': 86} RATE 6.846
middle 13-24 capture {'all': 1413, 'forced': 1245, 'agree': 137, 'eligible': 153, 'gap': 1, 'compared': 18, 'no_score': 13, 'mate_excluded': 2} RATE 0.654
middle 13-24 quiet {'all': 4547, 'compared': 1725, 'eligible': 3864, 'gap': 274, 'agree': 2223, 'no_score': 599, 'mate_excluded': 84} RATE 7.091
opening >=25 {'all': 7149, 'agree': 2327, 'eligible': 4899, 'gap': 50, 'forced': 1495, 'compared': 2572, 'no_score': 755} RATE 1.021
opening >=25 capture {'all': 1892, 'forced': 1495, 'agree': 300, 'eligible': 357, 'gap': 1, 'compared': 57, 'no_score': 40} RATE 0.28
opening >=25 quiet {'all': 5257, 'agree': 2027, 'eligible': 4542, 'gap': 49, 'compared': 2515, 'no_score': 715} RATE 1.079
quiet {'all': 14586, 'agree': 6658, 'eligible': 11504, 'gap': 522, 'compared': 6114, 'no_score': 1698, 'mate_excluded': 1268, 'forced': 116} RATE 4.538
```
## Code agrégation
```python
"""Descriptive phase and move-type rates with opening-cluster bootstrap.
No causal claims; denominator is comparable (agree or both valid scores).
Mate-contaminated numerical contrasts labelled separately.
"""
import json,glob,collections,random,statistics as st
from pathlib import Path
P=Path(__file__).resolve().parent
def read(prefix):return [json.loads(l) for f in sorted(P.glob(prefix+'_*.jsonl')) for l in open(f)]
def phase(r):
 n=sum(len([x for x in t[1:].split(',') if x]) for t in r['fen'].split(':')[1:])
 return 'opening >=25' if n>=25 else 'middle 13-24' if n>=13 else 'end <=12'
def evaluate(r):
 if r['status'] not in ('agree','compared'):return None
 if r['status']=='compared' and any(abs(e['score'])>=90 for e in r['children'].values()):return None
 if r['status']=='agree' and abs(r['root']['score'])>=90:return None
 return int(r.get('delta',0)>=.5)
def summarize(gs):
 print('GAMES',len(gs),'TURNS',sum(len(g['rows']) for g in gs))
 R=[r for g in gs for r in g['rows']]
 print('STATUS',dict(collections.Counter(r['status'] for r in R)))
 by=collections.defaultdict(collections.Counter)
 for g in gs:
  for r in g['rows']:
   ty='quiet' if r['played'].split()[2]=='0' else 'capture'
   for key in ('all',ty,phase(r),phase(r)+' '+ty):
    c=by[key];c['all']+=1;c[r['status']]+=1
    v=evaluate(r)
    if v is not None:c['eligible']+=1;c['gap']+=v
    elif r['status'] in ('agree','compared'):c['mate_excluded']+=1
 for k,c in sorted(by.items()):
    print(k,dict(c),'RATE',round(c['gap']/c['eligible']*100,3) if c['eligible'] else None)
 return by
def bootstrap(L,C):
 # paired openings clustered across both outcomes; same resamples for all.
 agg=collections.defaultdict(lambda:collections.defaultdict(lambda:[0,0]))
 for tag,gs in [('L',L),('C',C)]:
  for g in gs:
   for r in g['rows']:
    v=evaluate(r)
    if v is None:continue
    ty='quiet' if r['played'].split()[2]=='0' else 'capture'
    for k in ('all',ty,phase(r),phase(r)+' '+ty):
     a=agg[g['id']][tag,k];a[0]+=v;a[1]+=1
 ids=sorted(agg);keys=sorted({k for d in agg.values() for _,k in d});rng=random.Random(20261225);vals=collections.defaultdict(list)
 for _ in range(5000):
    s=collections.Counter(rng.choices(ids,k=len(ids)));counts=collections.defaultdict(lambda:[0,0])
    for id,n in s.items():
     for k,(a,b) in agg[id].items():counts[k][0]+=a*n;counts[k][1]+=b*n
    for k in keys:
     a,b=counts['L',k];c,d=counts['C',k]
     if b and d:vals[k].append(a/b-c/d)
 for k,v in sorted(vals.items()):
    v.sort();print('RISK DIFFERENCE LOSS-CONTROL',k,'CI95(pp)',round(100*v[int(.025*len(v))],2),round(100*v[int(.975*len(v))-1],2))
if __name__=='__main__':
 L=read('losses');C=read('controls')
 print('LOSSES');summarize(L)
 if C:print('CONTROLS');summarize(C)
 if len(L)==300 and len(C)==100:bootstrap(L,C)
```
