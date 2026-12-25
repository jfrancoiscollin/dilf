# Duels NMP sélectifs, 400/400 terminées
25 décembre 2026. **Aucune promotion.** Deux candidats contre RC2 corrigé PR1098, 200 parties chacun, chacune des mêmes 100 ouvertures inédites jouée dans les deux couleurs ; binaire identique, poids CURRICULUM inchangés, 100 ms/coup, TT16 MiB, 1 thread, AMD EPYC7763, préchauffage bitbases explicite. Archives séparées, aucune partie du tournoi global off réutilisée. 200 clés uniques pour chaque bras, 100 paires chacun, légalité et état synchronisés à chaque coup. Protocole [nmp-candidates-400-protocol.md](nmp-candidates-400-protocol.md).

| Bras | WDL | Score | Elo contre base | IC95 par ouverture |
|---|---:|---:|---:|---:|
| Garde24 (NMP off <=24 pièces) | 75/56/69 | 51,5% | +10,43 | [-15,65;+36,62] |
| Scan verification (NMP off + vérification réduite) | 71/40/89 | 45,5% | -31,35 | [-61,43;-1,74] |

La comparaison appariée entre les deux duels (mêmes ouvertures, bases rejouées indépendamment, **pas un duel direct** entre candidats) donne différence de score +6,0 pp [0,75;11,25] et différence des Elo +41,78 [5,21;78,65]. Intervalle descriptif bootstrap 20 000 ouvertures ; deux bras exploratoires ; ne pas surinterpréter un résultat limite sans confirmation. Résultat directionnel vérification Scan défavorable, même après shadow >120/150ms. Garde24 n'a pas de gain significatif vs base, et proche du global off (+8,7 non significatif sur pool différent). Ne pas additionner ces résultats. 
- Garde24 : profondeur 19,18 vs 19,40, NPS 3,172M vs 3,141M; shadow à 120 et 150ms +8,69 Elo, pas significatif.
- Vérification Scan : profondeur 18,89 vs 19,39, NPS 3,378M vs 3,206M; débit supérieur sans force accrue ; shadow 120ms -33,1 Elo ; 150ms inchangé.
- Mesures CPU et NPS intra-duel uniquement. Les deux références sont des parties distinctes et les cœurs différents.
- Conclusion : conserver RC2. NMP global et gate24 méritent de rester des ablations (non promus); ne pas introduire la copie directe de vérification Scan. Le cadre MTDP adaptatif et le certificat par un coup légal sont des pistes distinctes, mais le premier calibrage réel dépasse le risque cible et le prototype naïf de hint est rejeté (voir [pilot réel](mtdp-adaptive-verification-real-pilot.md) et [hint](mtdp-legal-hint-prototype.md)). 
- Priorité : isoler le probe et comprendre réutilisation TT/historique, puis tester une vraie vérification conditionnelle ou l'ordre des coups sans spéculation. Recalibrer actualisation du risque sur ouvertures indépendantes. Ne pas modifier poids avant le PC de JF.

## Sortie entière

### gate24

```text
GAMES 200 PAIRS 100 UNPAIRED 0
PAIRED WDL 75 56 69 score 0.515 elo 10.426196175570942 pair boot95 -15.645167545330589 36.61569708208699
PENTANOMIAL {0.0: 2, 0.25: 17, 0.5: 57, 0.75: 21, 1.0: 3}
TERMINATION {'DCAP': 12, 'W': 88, 'D3': 32, 'B': 56, 'D25': 12}
COLOR OPT_W 0.595 OPT_B 0.435
base {'nodes': 3511729639, 'depth': 295922, 'wall': 1118070.5505770056, 'cpu': 1115603.487, 'plies': 15253, 'late_120': 5, 'late_150': 3} avg depth 19.40090474005114 NPS 3140883.7637192863 avg wall 73.30168167422839 max_wall 447.767290999991
opt {'nodes': 3535936333, 'depth': 292672, 'wall': 1114758.0617439908, 'cpu': 1112362.357, 'plies': 15259, 'late_120': 2, 'late_150': 1} avg depth 19.180287043711907 NPS 3171931.609508327 avg wall 73.05577441142871 max_wall 210.05812900000365
STRATUM 0 pairs 25 score 0.53 elo 20.87120466602866
STRATUM 1 pairs 25 score 0.52 elo 13.904842503684801
STRATUM 2 pairs 25 score 0.5 elo 0.0
STRATUM 3 pairs 25 score 0.51 elo 6.94963842776909
SHADOW first violation limit_ms 120 WDL 75 55 70 score 0.5125 elo 8.687699877294484 pair boot95 -19.128260449779447 36.61569708208699 violations {'base': 3, 'opt': 2} changed 4
SHADOW first violation limit_ms 150 WDL 75 55 70 score 0.5125 elo 8.687699877294484 pair boot95 -17.386277512436145 34.860070287560106 violations {'opt': 1, 'base': 2} changed 2
OVERSHOOT base over100 count 3185 excess_ms 2219.003281997857 over120 5 over150 3
OVERSHOOT opt over100 count 2921 excess_ms 1443.7276470005372 over120 2 over150 1
```

### verify

```text
GAMES 200 PAIRS 100 UNPAIRED 0
PAIRED WDL 71 40 89 score 0.455 elo -31.354042247811993 pair boot95 -61.433567223132016 -1.7371924043128806
PENTANOMIAL {0.0: 8, 0.25: 21, 0.5: 57, 0.75: 9, 1.0: 5}
TERMINATION {'B': 62, 'W': 98, 'D3': 34, 'DCAP': 3, 'D25': 3}
COLOR OPT_W 0.545 OPT_B 0.365
base {'nodes': 3455913254, 'depth': 286796, 'wall': 1078036.058549987, 'cpu': 1076119.375, 'plies': 14790, 'late_120': 0, 'late_150': 0} avg depth 19.391210277214334 NPS 3205749.22015909 avg wall 72.88952390466443 max_wall 116.05062199998883
opt {'nodes': 3630940825, 'depth': 279180, 'wall': 1075004.8807900068, 'cpu': 1073122.009, 'plies': 14782, 'late_120': 1, 'late_150': 0} avg depth 18.88648356108781 NPS 3377604.0368595067 avg wall 72.72391292044425 max_wall 127.67867200000182
STRATUM 0 pairs 25 score 0.52 elo 13.904842503684801
STRATUM 1 pairs 25 score 0.41 elo -63.227261968963525
STRATUM 2 pairs 25 score 0.43 elo -48.96256003716197
STRATUM 3 pairs 25 score 0.46 elo -27.85437125655777
SHADOW first violation limit_ms 120 WDL 71 39 90 score 0.4525 elo -33.106215988373535 pair boot95 -65.02429664245844 -1.7371924043128806 violations {'opt': 1} changed 1
SHADOW first violation limit_ms 150 WDL 71 40 89 score 0.455 elo -31.354042247811993 pair boot95 -61.433567223132016 -1.7371924043128806 violations {} changed 0
OVERSHOOT base over100 count 3080 excess_ms 1331.4539360018784 over120 0 over150 0
OVERSHOOT opt over100 count 2850 excess_ms 1310.1485870011516 over120 1 over150 0
```

### Comparaison appariée

```text
COMMON opening pairs 100 gate score 0.515 verify score 0.455 paired score difference 0.06 95% 0.007499999999999951 0.11249999999999999 Elo difference 41.78023842338293 95% 5.211664078349925 78.65044176389813
opening differences Counter({0.0: 51, 0.25: 22, 0.5: 10, -0.25: 7, -0.5: 7, 0.75: 2, -0.75: 1})
counts 200 200
```

```python
import json,collections,random,math,statistics
from pathlib import Path
P=Path(__file__).resolve().parent
def load(tag):
 r=[json.loads(l) for f in (P/tag).glob('games_*.jsonl') for l in f.open()]
 assert len(r)==len({(g['id'],g['opt_white']) for g in r})
 groups=collections.defaultdict(list)
 for g in r:
  assert sum(g['stats'][a]['plies'] for a in ('opt','base'))==g['plies']==len(g['moves'])
  groups[g['id']].append(g)
 scores={id:statistics.mean(g['score'] for g in v) for id,v in groups.items() if len(v)==2}
 assert all({g['opt_white'] for g in v}=={True,False} for v in groups.values() if len(v)==2)
 return r,scores
a,A=load('gate24');b,B=load('verify');common=sorted(set(A)&set(B))
def elo(s):return 400*math.log10(s/(1-s)) if 0<s<1 else (-math.inf if s==0 else math.inf)
if common:
 x=[(A[k],B[k]) for k in common];m1=statistics.mean(t[0] for t in x);m2=statistics.mean(t[1] for t in x)
 rnd=random.Random(826431);d=[];e=[]
 for _ in range(20000):
  z=rnd.choices(x,k=len(x));s1=statistics.mean(t[0] for t in z);s2=statistics.mean(t[1] for t in z);d.append(s1-s2);e.append(elo(s1)-elo(s2))
 d.sort();e.sort()
 print('COMMON opening pairs',len(common),'gate score',m1,'verify score',m2,'paired score difference',m1-m2,'95%',d[500],d[19499],'Elo difference',elo(m1)-elo(m2),'95%',e[500],e[19499])
 print('opening differences',collections.Counter(A[k]-B[k] for k in common))
 print('counts',len(a),len(b))
 # Both series use independently played baselines, not direct head-to-head.
```
