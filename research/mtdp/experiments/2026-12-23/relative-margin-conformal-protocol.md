# MTDP — Ensemble de coups par marge relative et calibration

## Objet mathématique
Soit A l'ensemble des quatre meilleurs coups après les recherches à 25ms, c(a) leur score et m(a) leur score après 150ms. Définir les gaps g(a)=max c−c(a). Soit M=argmax m et R=min_{a∈M} g(a). Alors l'ensemble S_t={a:g(a)≤t} contient au moins un meilleur coup selon m si et seulement si R≤t. C'est une équivalence exacte, y compris les égalités, mais limitée aux quatre candidats; les valeurs m ne sont pas un oracle de minimax. Le seuil empirique donne une règle d'allocation de calcul sur les seuls écarts relatifs.

Si n scores R de calibration et le suivant sont échangeables, t=R_(ceil((n+1)(1−alpha))) (infini si rang>n) donne une couverture marginale au moins 1−alpha par argument du rang uniformisé, les égalités et inclusion ≤ étant conservatrices. Il ne garantit ni couverture conditionnelle ni robustesse au changement de distribution, ni valeur exacte. Pour α=0,10, n=24, rang23, seuil 13; α=0,20 seuil5, α=0,05 seuil24. Seuils calculés uniquement sur no_oracle_adaptive4.log. Les deux anciens lots servent de stress-tests descriptifs (pas d'ajustement). Comparaison à top1/2/3/4 fixe; couverture du meilleur à 150ms, nombre de candidats retenus, regret sur m. Le temps économisé est potentiel, pas mesuré par cette relecture.

Nouvel échantillon de 32 ouvertures disjointes des 65 utilisées, tirées du même lot de 250 parties d'origine, seed20261229. Un seul demi-coup calme 12–65 et |score enregistré|≤150 par ouverture, sans sélectionner la chute future ni le résultat de la partie. Les ouvertures restantes du tournoi réservées WDL ne sont pas touchées. CPU Intel core4; recherches froides 25ms pour tous les coups puis 150ms sur top4. On ne choisit pas les seuils au vu de ce test. Pas de modification des poids/moteur.

```python
"""Frozen holdout: same cascade 25ms all, top4 150ms each, top2 split remainder.
No Scan input to decisions. Separate old 24 opening IDs. Nominal 2400ms.
"""
import json,pathlib,sys,time,random
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scan_bench'))
import match as m
root=m.P
pool={o['id']:o for o in json.loads((root/'openings.json').read_text())}
games=[json.loads(l) for c in (2,3) for l in (root/f'games_{c}.jsonl').read_text().splitlines()[:125]]
used={json.loads(l[7:])['id'] for name in ('budget_sensitivity.log','adaptive4_holdout.log','gated_eval.log') for l in pathlib.Path(__file__).resolve().with_name(name).read_text().splitlines() if l.startswith('RESULT ')}
rng=random.Random(20261229);rng.shuffle(games)
selected=[]
for g in games:
 if g['id'] in used:continue
 eligible=[i for i,x in enumerate(g['moves']) if x[0]=='opt' and 12<=i<=65 and int(x[1].split()[2])==0 and abs(x[4])<=150]
 if not eligible:continue
 i=rng.choice(eligible);selected.append((g,i));used.add(g['id'])
 if len(selected)==32:break
assert len(selected)==32
print('SELECT',json.dumps([{'id':g['id'],'opt_white':g['opt_white'],'ply':i} for g,i in selected]),flush=True)
def replay(g,i):
 a=m.Jass(4);o=pool[g['id']]
 assert a.send(f"OPEN {o['seed']} {o['plies']}")==o['state']
 for x in g['moves'][:i]:a.send('MOVE '+x[1])
 return a
def child(g,i,move,budget):
 a=replay(g,i)
 try:
  assert move in a.send('LEGAL').split(' ; ')[1:]
  state=a.send('MOVE '+move).split()
  if state[3]!='-':
   v=0 if state[3].startswith('D') else (30000 if (state[3]=='W')==g['opt_white'] else -30000)
   return {'move':move,'q':v,'nodes':0,'depth':0,'wall':0,'terminal':state[3]}
  q=a.send(f'SEARCH {budget}').split()
  return {'move':move,'q':-int(q[8]),'nodes':int(q[6]),'depth':int(q[7]),'wall':float(q[9])}
 finally:a.close()
def invalid(z):return not z.get('terminal') and (z['nodes']==0 or z['depth']==0)
def root_search(g,i,budget):
 start=time.monotonic();a=replay(g,i)
 try:
  q=a.send(f'SEARCH {budget}').split()
  return {'move':' '.join(q[1:6]),'score':int(q[8]),'depth':int(q[7]),'nodes':int(q[6]),'wall':float(q[9]),'end_to_end_ms':1000*(time.monotonic()-start)}
 finally:a.close()


for g,i in selected:
 start=time.monotonic();a=replay(g,i)
 try:legal=a.send('LEGAL').split(' ; ')[1:]
 finally:a.close()
 coarse=[child(g,i,z,25) for z in legal]
 top4=sorted(coarse,key=lambda z:(-z['q'],z['move']))[:4]
 mid=[child(g,i,z['move'],150) for z in top4]
 print('RESULT '+json.dumps({'id':g['id'],'opt_white':g['opt_white'],'ply':i,'legal_count':len(legal),'coarse':coarse,'top4':top4,'mid':mid,'end_to_end_ms':1000*(time.monotonic()-start)}),flush=True)
---REPORT---
import json,math,statistics
names=['no_oracle_adaptive4.log','adaptive4_holdout.log','gated_eval.log','relative_margin_random.log']
def load(f):
 out=[]
 for l in open(f):
  if not l.startswith('RESULT '):continue
  r=json.loads(l[7:]);c={z['move']:z['q'] for z in r['top4']};m={z['move']:z['q'] for z in r['mid']}
  if not c or len(c)!=len(m) or any(z['nodes']==0 or z['depth']==0 for z in r['mid'] if not z.get('terminal')):continue
  best=max(m.values());gaps={k:max(c.values())-v for k,v in c.items()};score=min(gaps[k] for k,v in m.items() if v==best)
  out.append((r['id'],r.get('group','random'),gaps,m,score))
 return out
d,h,g,t=map(load,names)
assert len(d)==24 and len(h)==24 and len(g)==17 and len(t)==32
print('CALIBRATION SCORES',sorted(x[-1] for x in d))
def result(rows,select):
 sets=[select(x) for x in rows]
 regret=[max(x[3].values())-max(x[3][k] for k in s) for x,s in zip(rows,sets)]
 sizes=[len(s) for s in sets];all_n=sum(len(x[2]) for x in rows)
 return {'N':len(rows),'coverage':sum(v==0 for v in regret),'actions_retained':sum(sizes),'all_actions':all_n,'mean_size':round(statistics.mean(sizes),3),'avg_mid_regret':round(statistics.mean(regret),3),'worst_mid_regret':max(regret),'miss_ids':[x[0] for x,v in zip(rows,regret) if v]}
for alpha in [0.2,0.1,0.05]:
 k=math.ceil((len(d)+1)*(1-alpha));q=sorted(x[-1] for x in d)[k-1] if k<=len(d) else float('inf')
 print('ALPHA',alpha,'Q',q,'QUANTILE',k)
 for label,rows in zip(['dev','holdout','gated','random'],[d,h,g,t]):
  print(label,result(rows,lambda x:{k for k,v in x[2].items() if v<=q}))
for n in [1,2,3,4]:
 print('FIXED TOP',n)
 for label,rows in zip(['dev','holdout','gated','random'],[d,h,g,t]):
  print(label,result(rows,lambda x:sorted(x[2],key=lambda k:(x[2][k],k))[:n]))

```
