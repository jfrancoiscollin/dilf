# Ablation de recherche sur les 189 écarts confirmés par Scan
25 décembre 2026. Aucune modification du moteur de production ni des poids. Protocole préfixé : [scan-loss189-ablation-protocol.md](scan-loss189-ablation-protocol.md).

189/189 cas, 170 parties ; 1 890 recherches, toutes au plafond exact prescrit (400 000 ou 1 600 000 nœuds par enfant), aucune valeur de mat ni score manquant. État et historique des deux enfants identiques après correction PR1098 des métadonnées de promotion. AMD EPYC 7763. Sur les 119 cas critiques, le meilleur signal est la désactivation du NMP (nmp_min_depth=99), à budget égal et sans surcoût médian sur ce lot. Ne pas confondre préférence relative avec résultat de partie ou force de jeu.

| Configuration | Préférence Scan positive 189 | Prioritaires 119 | Témoins 70 | CPU médian deux enfants (ms) |
|---|---:|---:|---:|---:|
| Base 400k | 106 | 53 | 53 | 233,2 |
| Base 1600k | 123 | 59 | 64 | 953,7 |
| NMP off 1600k | 159 | 93 | 66 | 953,0 |
| Exemption forcing 1600k | 137 | 72 | 65 | 915,1 |
| Qsearch forcing1 1600k | 126 | 61 | 65 | 856,1 |

NMP off vs base 1600k : +36 cas nets (47 améliorés, 11 dégradés), +19,05 points, IC95 bootstrap par ouverture [+11,56 ; +26,13]. Sous-ensemble prioritaire +34 nets (44 améliorés, 10 dégradés), **+28,57 points**, IC95 [+17,39 ; +39,66]. 83/189 marges >=0,50 vs 64, et 31/119 vs 9. Rapport CPU médian apparié 1,004 sur total, 1,001 prioritaire. Profondeur moyenne 19,53 contre 19,93 : la préférence gagne malgré une légère réduction de profondeur. Exemption forcing +7,41 points sur corpus, mais moindre marge forte chez témoins ; qsearch forcing1 +1,59 points, non convaincant. Intervalles descriptifs, trois comparaisons exploratoires, échantillon délibérément biaisé vers les désaccords.

Exemple id99 noirs ply81 : marge Jass -1,73 → +0,79, Scan +0,54 ; id179 blancs ply90 : -0,07 → +1,36, Scan +2,67. Des régressions existent : id176 blancs ply80 +1,29 → -0,14 ; id19 noirs ply97 +0,85 → -0,50. Ne pas désactiver globalement en production sur ce seul test. Tester NMP conditionnel (threat adverse, structure tactique, finale), contre RC2 sur ouvertes inédites et à cadence égale. Puis réentraîner les poids sur architecture validée.

## Post-entraînement ciblé
Utiliser les données de désaccord seulement pour identifier les motifs et calibrer l'apprentissage, et régénérer les labels à partir du moteur corrigé et du meilleur régime de recherche confirmé. Regrouper les positions par partie/ouverture, éviter les doublons et positions sœurs dans train/validation/test. Comparer à budget identique (a) poursuite de l'entraînement avec données ordinaires, (b) entraînement ciblé avec mélange de données ordinaires, (c) cible de regret relatif + valeur ordinaire et éventuellement persistance à plusieurs profondeurs. Ajuster le ratio difficile/ordinaire sur validation seulement, par exemple 25/75, 50/50 et 75/25 au départ ; ne pas oublier le WDL et les positions ordinaires. Mesurer regret, préférence, WDL par phase et force de jeu Elo sur ouvertures non vues; conserver les poids de départ pour rollback. Sur le PC de JF : self-play avec nouvelle architecture, label de score/recherche de référence à budget accru, variantes concurrentes, puis fine-tuning, sans présumer que les labels Scan sont vérité. Aucun entraînement massif avant PC.

## Sortie et code reproductible

```text
CASES 189 Counter({'small': 111, 'same': 70, 'opposed': 8}) unique games 170
base400k missing/mate 0 full node cap 378 / 378
base1600k missing/mate 0 full node cap 378 / 378
no_nmp missing/mate 0 full node cap 378 / 378
no_reduce_forcing missing/mate 0 full node cap 378 / 378
qs_forcing1 missing/mate 0 full node cap 378 / 378

STRATUM all 189
base400k positive 106 strong 37 opposed 15 median 0.05 avg_depth 16.4 median_cpu 233.2
  vs base1600k + / - 19 36 delta_pp -8.99 CI95 -16.57 -1.62 median CPU ratio 0.236
base1600k positive 123 strong 64 opposed 14 median 0.19 avg_depth 19.93 median_cpu 953.7
no_nmp positive 159 strong 83 opposed 12 median 0.41 avg_depth 19.53 median_cpu 953.0
  vs base1600k + / - 47 11 delta_pp 19.05 CI95 11.56 26.13 median CPU ratio 1.004
no_reduce_forcing positive 137 strong 61 opposed 9 median 0.25 avg_depth 17.89 median_cpu 915.1
  vs base1600k + / - 30 16 delta_pp 7.41 CI95 0.53 14.36 median CPU ratio 0.946
qs_forcing1 positive 126 strong 66 opposed 8 median 0.27 avg_depth 18.54 median_cpu 856.1
  vs base1600k + / - 26 23 delta_pp 1.59 CI95 -5.49 8.95 median CPU ratio 0.902

STRATUM 119 priority 119
base400k positive 53 strong 7 opposed 12 median -0.01 avg_depth 16.4 median_cpu 229.5
  vs base1600k + / - 17 23 delta_pp -5.04 CI95 -15.52 5.13 median CPU ratio 0.233
base1600k positive 59 strong 9 opposed 12 median 0.0 avg_depth 20.01 median_cpu 945.4
no_nmp positive 93 strong 31 opposed 11 median 0.25 avg_depth 19.5 median_cpu 944.5
  vs base1600k + / - 44 10 delta_pp 28.57 CI95 17.39 39.66 median CPU ratio 1.001
no_reduce_forcing positive 72 strong 15 opposed 8 median 0.08 avg_depth 17.9 median_cpu 908.0
  vs base1600k + / - 27 14 delta_pp 10.92 CI95 0.0 21.55 median CPU ratio 0.945
qs_forcing1 positive 61 strong 15 opposed 7 median 0.03 avg_depth 18.59 median_cpu 849.2
  vs base1600k + / - 21 19 delta_pp 1.68 CI95 -8.94 12.3 median CPU ratio 0.901

STRATUM 70 agreement witnesses 70
base400k positive 53 strong 30 opposed 3 median 0.37 avg_depth 16.41 median_cpu 235.0
  vs base1600k + / - 2 13 delta_pp -15.71 CI95 -27.03 -5.41 median CPU ratio 0.24
base1600k positive 64 strong 55 opposed 2 median 0.81 avg_depth 19.79 median_cpu 965.5
no_nmp positive 66 strong 52 opposed 1 median 0.88 avg_depth 19.59 median_cpu 966.6
  vs base1600k + / - 3 1 delta_pp 2.86 CI95 -2.82 8.57 median CPU ratio 1.011
no_reduce_forcing positive 65 strong 46 opposed 1 median 0.75 avg_depth 17.86 median_cpu 920.0
  vs base1600k + / - 3 2 delta_pp 1.43 CI95 -4.55 7.58 median CPU ratio 0.955
qs_forcing1 positive 65 strong 51 opposed 1 median 0.72 avg_depth 18.46 median_cpu 859.0
  vs base1600k + / - 5 4 delta_pp 1.43 CI95 -7.14 9.72 median CPU ratio 0.906
large reversals base1600k []
large reversals no_nmp [(14, False, 71, -0.69, 1.11, 2.33), (99, False, 81, -1.73, 0.79, 0.54), (105, False, 71, -0.06, 0.84, 0.83), (50, False, 77, -0.01, 1.26, 3.99), (28, True, 58, -0.42, 0.56, 1.25), (176, True, 80, 1.29, -0.14, 1.9), (67, False, 91, -0.2, 0.67, 0.83), (24, False, 99, -0.54, 1.09, 4.07), (41, False, 73, -0.18, 0.56, 0.97), (100, False, 91, -0.16, 1.38, 1.65), (113, True, 74, -0.08, 0.63, 1.13), (98, True, 48, -0.04, 1.46, 1.21), (72, False, 83, -0.52, 0.73, 1.0), (58, False, 53, -0.1, 0.94, 2.46), (19, False, 97, 0.85, -0.5, 3.52), (134, True, 92, -0.21, 1.35, 0.99), (9, True, 86, -0.34, 0.52, 1.74), (179, True, 90, -0.07, 1.36, 2.67), (154, True, 80, -0.16, 1.1, 1.03), (100, True, 54, -0.08, 0.56, 1.87), (2, False, 71, -0.07, 0.59, 0.72)]
large reversals no_reduce_forcing [(105, False, 71, -0.06, 0.76, 0.83), (148, True, 40, -0.02, 0.64, 0.94), (100, False, 91, -0.16, 1.53, 1.65), (98, True, 48, -0.04, 1.82, 1.21), (19, False, 97, 0.85, -0.08, 3.52), (134, True, 92, -0.21, 0.58, 0.99), (75, True, 42, 0.71, -0.13, 1.2)]
large reversals qs_forcing1 [(64, True, 94, -0.13, 0.69, 4.33), (62, True, 80, 0.6, -0.07, 1.21), (55, True, 72, 1.41, -0.04, 1.97), (100, False, 91, -0.16, 0.95, 1.65), (21, True, 88, -0.65, 0.53, 1.28), (19, False, 97, 0.85, -0.64, 3.52), (75, True, 42, 0.71, -0.04, 1.2), (3, True, 92, -0.78, 1.07, 4.28), (70, False, 53, 0.54, -0.56, 0.99)]
```

```python
import json,collections as C,statistics as S,random
from pathlib import Path
P=Path(__file__).resolve().parent
R=[json.loads(l) for f in sorted(P.glob('ablation_*.jsonl')) for l in f.open()]
A=['base400k','base1600k','no_nmp','no_reduce_forcing','qs_forcing1']
assert len(R)==len(set((r['id'],r['white'],r['ply']) for r in R))
def valid(r,a):return all(v['q'] is not None and abs(v['q'])<90 for v in r['arms'][a].values())
def delta(r,a):return r['arms'][a]['best']['q']-r['arms'][a]['played']['q']
def stat(rows,tag):
    print('\nSTRATUM',tag,len(rows))
    for a in A:
        V=[delta(r,a) for r in rows];cpu=[sum(v['cpu'] for v in r['arms'][a].values()) for r in rows]
        print(a,'positive',sum(d>0 for d in V),'strong',sum(d>=.5 for d in V),'opposed',sum(d<=-.5 for d in V),'median',round(S.median(V),3) if V else None,'avg_depth',round(S.mean(v['depth'] for r in rows for v in r['arms'][a].values()),2) if rows else None,'median_cpu',round(S.median(cpu),1) if cpu else None)
        if a=='base1600k' or not rows:continue
        d=[int(delta(r,a)>0)-int(delta(r,'base1600k')>0) for r in rows]
        group=C.defaultdict(list)
        for r,v in zip(rows,d):group[r['id']].append(v)
        groups=list(group.values());rng=random.Random(20261225);boot=[]
        for i in range(5000):
            s=rng.choices(groups,k=len(groups));boot.append(sum(sum(g) for g in s)/sum(map(len,s)))
        boot.sort()
        print('  vs base1600k + / -',d.count(1),d.count(-1),'delta_pp',round(100*S.mean(d),2),'CI95',round(100*boot[125],2),round(100*boot[4874],2),'median CPU ratio',round(S.median(c/sum(v['cpu'] for v in r['arms']['base1600k'].values()) for r,c in zip(rows,cpu)),3))
print('CASES',len(R),C.Counter(r['category'] for r in R),'unique games',len({(r['id'],r['white']) for r in R}))
for a in A:
 print(a,'missing/mate',sum(not valid(r,a) for r in R),'full node cap',sum(v['nodes']==(400000 if a=='base400k' else 1600000) for r in R for v in r['arms'][a].values()),'/',2*len(R))
Q=[r for r in R if all(valid(r,a) for a in A)]
stat(Q,'all')
stat([r for r in Q if r['category']!='same'],'119 priority')
stat([r for r in Q if r['category']=='same'],'70 agreement witnesses')
for a in A[1:]:
 rr=[r for r in Q if (delta(r,a)>=.5 and delta(r,'base1600k')<=0) or (delta(r,a)<=0 and delta(r,'base1600k')>=.5)]
 print('large reversals',a,[(r['id'],r['white'],r['ply'],round(delta(r,'base1600k'),2),round(delta(r,a),2),round(r['reference_delta'],2)) for r in rr])
```
