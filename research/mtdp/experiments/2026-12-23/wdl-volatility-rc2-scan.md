# WDL – la volatilité d'un score de recherche ajoute-t-elle de l'information ?

Extension exploratoire de wdl-phase-calibration-rc2-scan.md, mêmes 250 parties / 126 ouvertures. 9 733 décisions avec un score Jass non-mat précédent disponible dans le même match. On définit z=asinh(score/100), delta=z_t−z_{t−1}. Variables candidates |delta|, z|delta|, delta signé, profondeur terminée. Comparaison sur exactement le même sous-ensemble, folds groupés par ouverture, pondération par partie. Aucun accès aux 150 dernières parties pour l'apprentissage ni ajustement de Jass.

| Modèle | NLL | Brier | Δ NLL vs phase |
|---|---:|---:|---:|
| Score + phase | 0.349337 | 0.201232 | 0 |
| Phase + volatilité | 0.349590 | 0.201503 | +0.000253 |
| Phase + volatilité + trend | 0.349466 | 0.201460 | +0.000129 |
| Phase + profondeur | 0.349672 | 0.201217 | +0.000335 |

IC bootstrap de chaque delta inclut zéro. Aucune amélioration suffisamment claire pour retenir ces variables; conserver le modèle simple phase. La volatilité de scores entre deux positions distinctes n'est pas une vraie mesure d'incertitude d'une même position. Prochain axe : comparer des évaluations de la même position à différents budgets et quantifier les erreurs de signe/classement, sans utiliser de label du futur pour les prédictions.

## Reproduction
```python
"""Exploratory grouped cross-validation of search-score WDL calibration.
No engine weights changed. Input original RC2/Scan game logs, frozen first 125 games/core.
"""
import json, pathlib, numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GroupKFold
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from collections import Counter
import sys
root=pathlib.Path(sys.argv[1])
pool={o['id']:o for o in json.loads((root/'openings.json').read_text())}
rows=[]
for core in (2,3):
 for line in (root/f'games_{core}.jsonl').read_text().splitlines()[:125]:
  g=json.loads(line); side=pool[g['id']]['state'].split()[6].split(':')[1:]
  pieces=sum(len(s[1:].split(',')) for s in side)
  local=[]; prev=None
  for ply,m in enumerate(g['moves']):
   if m[0]=='opt' and abs(m[4])<10000 and ply<80:
    s=np.arcsinh(float(m[4])/100)
    phase=(40-pieces)/40
    if prev is not None:
     delta=s-prev
     local.append((g['id'],int(g['opt_white']),int(g['score']*2),s,phase,s*phase,ply/80,abs(delta),delta, s*abs(delta),m[3]))
    prev=s
   elif m[0]=='opt': prev=None
   pieces-=int(m[1].split()[2])
  for r in local: rows.append((*r,1/len(local)))
a=np.array(rows);groups=a[:,0].astype(int); y=a[:,2].astype(int); w=a[:,-1]; models={
 'prior':np.zeros((len(a),1)),
 'score':a[:,3:4],
 'score_phase':a[:,3:6],
 'score_phase_ply':a[:,3:7],
 'volatility':a[:,[3,4,5,7,9]],
 'trend':a[:,[3,4,5,7,8,9]],
 'depth':a[:,[3,4,5,10]],
}
pred={k:np.zeros((len(a),3)) for k in models}
for tr,te in GroupKFold(n_splits=5).split(a,y,groups):
 assert not set(groups[tr])&set(groups[te])
 for k,X in models.items():
  fit=make_pipeline(StandardScaler(), LogisticRegression(C=1,max_iter=500))
  fit.fit(X[tr],y[tr],logisticregression__sample_weight=w[tr]);pred[k][te]=fit.predict_proba(X[te])
print('games',len(set(zip(groups,a[:,1]))),'openings',len(set(groups)),'positions',len(a), 'weighted_game_outcomes',Counter(y))
losses={}
for k,p in pred.items():
 nll=-np.log(np.clip(p[np.arange(len(y)),y],1e-12,1))
 brier=np.sum((np.eye(3)[y]-p)**2,axis=1)
 losses[k]=nll
 print(k,'NLL',np.average(nll,weights=w),'Brier',np.average(brier,weights=w))
rng=np.random.default_rng(20261224)
ids=np.unique(groups)
for k in ('volatility','trend','depth'):
 diff=losses[k]-losses['score_phase']; sums=np.array([(diff[groups==i]*w[groups==i]).sum() for i in ids]);weights=np.array([w[groups==i].sum() for i in ids])
 ii=rng.integers(len(ids),size=(10000,len(ids)))
 bs=sums[ii].sum(axis=1)/weights[ii].sum(axis=1)
 print(k,'NLL delta vs score_phase',np.average(diff,weights=w),'paired bootstrap percentile conditional on CV models',np.quantile(bs,[.025,.975]))

```
