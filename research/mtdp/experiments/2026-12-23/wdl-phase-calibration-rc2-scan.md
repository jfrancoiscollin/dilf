# Calibration WDL conditionnelle à la phase – expérience exploratoire RC2/Scan (24 déc. 2026)

Question : la valeur de recherche de Jass est-elle mieux convertie en distribution W/N/D quand on connaît aussi le matériel total restant ? Aucun poids de Jass modifié, aucun entraînement du moteur.

## Protocole
250 parties : les 125 premières de chaque journal du tournoi RC2–Scan 200 ms, pool fixé. 126 ouvertures, 9 984 décisions Jass avant le 80e demi-coup, scores de mat exclus. Variable cible = résultat final du point de vue de Jass. Score transformé asinh(score/100). Phase = (40 − nombre de pièces restantes)/40, calculée depuis le FEN initial et les captures antérieures. Cinq folds GroupKFold par identifiant d'ouverture (les deux couleurs et tous les plies d'une ouverture dans le même fold), poids 1/nombre de positions admissibles par partie. Régression logistique multinomiale régularisée (C=1), normalisation sur train uniquement. Évaluation hors fold; bootstrap par ouverture 10 000 réplications conditionnel aux modèles CV.

| Modèle | Log-loss | Brier multiclasses |
|---|---:|---:|
| Prior seul | 0.730517 | 0.400257 |
| Score | 0.358162 | 0.205495 |
| Score + phase + interaction | 0.350374 | 0.201744 |
| Score + phase + interaction + ply | 0.351023 | 0.202269 |

Delta log-loss phase vs score = −0.007788, −2.17%; intervalle bootstrap [−0.012636, −0.002755]. Le ply seul ajouté au modèle de phase ne l'améliore pas sur cet échantillon. Ce résultat porte uniquement sur la calibration des scores de recherche relativement à Scan, pas sur la qualité de l'évaluation statique, le jeu ou l'Elo. Le bootstrap conditionnel ne mesure pas toute l'incertitude d'apprentissage; la comparaison est exploratoire et ne doit pas servir de gate. Le déséquilibre de force du match impose une calibration indépendante sur self-play. Prochain test préenregistré : frozen modèle phase vs score sur les ouvertures qui n'ont aucun résultat dans ce lot, sans réajuster après, puis transfert au corpus de self-play. Conserver même pondération par partie et groupe par ouverture. Pas de changement production.

## Script reproductible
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
  local=[]
  for ply,m in enumerate(g['moves']):
   if m[0]=='opt' and abs(m[4])<10000 and ply<80:
    s=np.arcsinh(float(m[4])/100)
    phase=(40-pieces)/40
    local.append((g['id'],int(g['opt_white']),int(g['score']*2),s,phase,s*phase,ply/80))
   pieces-=int(m[1].split()[2])
  for r in local: rows.append((*r,1/len(local)))
a=np.array(rows);groups=a[:,0].astype(int); y=a[:,2].astype(int); w=a[:,-1]; models={
 'prior':np.zeros((len(a),1)),
 'score':a[:,3:4],
 'score_phase':a[:,3:6],
 'score_phase_ply':a[:,3:7],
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
for k in ('score_phase','score_phase_ply'):
 diff=losses[k]-losses['score']; sums=np.array([(diff[groups==i]*w[groups==i]).sum() for i in ids]);weights=np.array([w[groups==i].sum() for i in ids])
 ii=rng.integers(len(ids),size=(10000,len(ids)))
 bs=sums[ii].sum(axis=1)/weights[ii].sum(axis=1)
 print(k,'NLL delta vs score',np.average(diff,weights=w),'paired bootstrap percentile conditional on CV models',np.quantile(bs,[.025,.975]))

```
