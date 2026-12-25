# Confirmation indépendante de la calibration WDL par phase

25 décembre 2026. Vérification préfixée dans le protocole de calibration du 24 décembre : ajuster les deux modèles logistiques gelés sur les 250 premières parties (125/core), tester uniquement les ouvertures totalement inédites parmi les 150 suivantes. 126 ouvertures train et 74 ouvertures test (148 parties, 5 915 observations), aucun chevauchement ni nouvel hyperparamètre. Filtre et pondération identiques à wdl-phase-calibration-rc2-scan.md : score Jass asinh(score/100), phase (40-pièces)/40 et interaction, hors scores mat et ply≥80; une unité de poids par partie. Modèle phase jamais recalibré sur le test. Bootstrap groupé par ouverture, conditionnel aux modèles entraînés. La probabilité est celle de l'issue finale face à Scan dans CE protocole, pas une probabilité universelle de gain ni une hausse Elo.

Résultat : NLL 0,356924 → 0,352168 (−1,33%), Brier 0,207126 → 0,204852 (−1,10%). IC95 du delta NLL [−0,01118;+0,00236], Brier [−0,00630;+0,00198]. Direction cohérente avec test exploratoire mais non significative sur holdout ; garder comme brique d'apprentissage et calibration à réévaluer, sans adoption automatique ni modification des poids. Dernier stratum fin de partie très peu représenté (104 positions filtrées), ne pas surinterpréter.

```text
TRAIN 250 126 9984 Counter({0.0: 189, 0.5: 33, 1.0: 28})
TEST 148 74 5915 Counter({0.0: 110, 1.0: 20, 0.5: 18})
score NLL 0.35692401655767 Brier 0.20712551342526275 coef [[-2.48425820815511], [-0.22345200130712764], [2.707710209462233]]
score opening positions 3467 NLL 0.3734213595710259
score middle positions 2344 NLL 0.33683710065793054
score end positions 104 NLL 0.25979834771792665
score_phase NLL 0.3521678025929094 Brier 0.20485229830360618 coef [[-1.9673052476357225, 0.03979909371427484, -0.9862675746303717], [-0.22322344072293052, 0.3501195030685738, -0.12152513504254947], [2.1905286883586506, -0.38991859678285085, 1.1077927096729216]]
score_phase opening positions 3467 NLL 0.37083631522335625
score_phase middle positions 2344 NLL 0.33006856439321836
score_phase end positions 104 NLL 0.22805692835509425
NLL delta -0.004756213964760547 paired opening bootstrap95 [-0.01117809  0.00235618]
Brier delta -0.0022732151216565783 paired opening bootstrap95 [-0.00629977  0.00198322]
```

```python
"""Frozen independent opening holdout: no parameter tuning on final games.
Use exact transformations, filtering, weights and logistic pipeline of wdl_calibration.py.
Train first 125 games/core; holdout only openings absent entirely from training.
"""
import json,pathlib,sys,numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from collections import Counter
root=pathlib.Path(sys.argv[1])
pool={o['id']:o for o in json.loads((root/'openings.json').read_text())}
logs=[[json.loads(l) for l in (root/f'games_{c}.jsonl').read_text().splitlines()] for c in (2,3)]
assert all(len(x)==200 for x in logs)
train=[g for log in logs for g in log[:125]]
seen={g['id'] for g in train}
test=[g for log in logs for g in log[125:] if g['id'] not in seen]
assert not seen & {g['id'] for g in test}
assert len(train)==250 and len(test)==148 and len(seen)==126
def rows(gs):
 out=[]
 for g in gs:
  side=pool[g['id']]['state'].split()[6].split(':')[1:]
  pieces=sum(len(s[1:].split(',')) for s in side)
  local=[]
  for ply,m in enumerate(g['moves']):
   if m[0]=='opt' and abs(m[4])<10000 and ply<80:
    s=np.arcsinh(float(m[4])/100); p=(40-pieces)/40
    local.append((g['id'],int(g['opt_white']),int(g['score']*2),s,p,s*p,ply/80))
   pieces-=int(m[1].split()[2])
  for r in local:out.append((*r,1/len(local)))
 return np.array(out)
a=rows(train); b=rows(test)
y=a[:,2].astype(int);z=b[:,2].astype(int);w=a[:,-1];v=b[:,-1];groups=b[:,0].astype(int)
print('TRAIN',len(train),len(seen),len(a),Counter(g['score'] for g in train))
print('TEST',len(test),len(set(groups)),len(b),Counter(g['score'] for g in test))
losses={}; bscores={}
for name,s in [('score',slice(3,4)),('score_phase',slice(3,6))]:
 model=make_pipeline(StandardScaler(),LogisticRegression(C=1,max_iter=500))
 model.fit(a[:,s],y,logisticregression__sample_weight=w)
 p=model.predict_proba(b[:,s]);assert list(model[-1].classes_)==[0,1,2]
 nll=-np.log(np.clip(p[np.arange(len(z)),z],1e-12,1))
 brier=np.sum((np.eye(3)[z]-p)**2,axis=1)
 losses[name]=nll;bscores[name]=brier
 print(name,'NLL',np.average(nll,weights=v),'Brier',np.average(brier,weights=v),'coef',model[-1].coef_.tolist())
 for phase,mask in [('opening',b[:,4]<=.375),('middle',(b[:,4]>.375)&(b[:,4]<=.675)),('end',b[:,4]>.675)]:
  if mask.any():print(name,phase,'positions',mask.sum(),'NLL',np.average(nll[mask],weights=v[mask]))
rng=np.random.default_rng(20261225);ids=np.unique(groups)
ii=rng.integers(len(ids),size=(10000,len(ids)))
for name,diff in [('NLL',losses['score_phase']-losses['score']),('Brier',bscores['score_phase']-bscores['score'])]:
 sums=np.array([(diff[groups==i]*v[groups==i]).sum() for i in ids]);weights=np.array([v[groups==i].sum() for i in ids])
 bs=sums[ii].sum(axis=1)/weights[ii].sum(axis=1)
 print(name,'delta',np.average(diff,weights=v),'paired opening bootstrap95',np.quantile(bs,[.025,.975]))
```
