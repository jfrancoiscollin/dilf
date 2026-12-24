# Sélection adaptative sous budget réel

Protocole exploratoire gelé, 24 décembre 2026. RC2 CURRICULUM inchangé, Intel Xeon, core 4 Jass/core 5 Scan. Le spread des scores des enfants à 25 ms est un indicateur (pas un certificat): seuil choisi sur les 24 états de développement initiaux, grille 100 à 500 par pas de 25, meilleur classement des chutes/témoins à 200 (18/24). Les 24 états de confirmation de la cascade précédente ne servent pas à choisir le seuil. Exclusion des 48 ouvertures précédentes; uniquement les 250 parties initiales, pour conserver le corpus réservé à la calibration WDL. Il ne reste que 5 ouvertures admissibles avec chute >=65; on retient les 5 et 12 témoins. Bilan séparé par groupe, aucun ajustement sur ce petit lot. La chute observée sert uniquement à échantillonner, jamais à décider.

Comparaison racine 2400 ms nominale contre cascade conditionnelle calculée à partir des 25 ms par enfant; si dispersion <200, recherche racine sur temps restant, sinon top4 puis top2 sous le temps mural restant. Le budget réel inclut les reconstructions de processus côté cascade; l'overhead du dernier appel peut néanmoins dépasser la limite. Référence Scan évalue les deux coups choisis à 400 et 1200 ms, dans des ordres randomisés; aucun jugement de force Elo à partir des scores. Aucun changement de production ni poids. Scripts ci-dessous.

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
used={json.loads(l[7:])['id'] for name in ('budget_sensitivity.log','adaptive4_holdout.log') for l in pathlib.Path(__file__).resolve().with_name(name).read_text().splitlines() if l.startswith('RESULT ')}
candidates=[];controls=[]
for g in games:
 if g['id'] in used:continue
 own=[i for i,x in enumerate(g['moves']) if x[0]=='opt']
 for i,j in zip(own,own[1:]):
  a,b=g['moves'][i],g['moves'][j]
  if not(12<=i<=65 and abs(a[4])<=150 and abs(b[4])<10000 and int(a[1].split()[2])==0):continue
  drop=a[4]-b[4]
  if g['score']==0 and drop>=65:candidates.append((drop,g,i))
  if abs(drop)<=15:controls.append((drop,g,i))
rng=random.Random(20261227);rng.shuffle(candidates);rng.shuffle(controls)
selected=[]
for group,rows in [('drop',candidates),('control',controls)]:
 for drop,g,i in rows:
  if g['id'] in used:continue
  selected.append((group,drop,g,i));used.add(g['id'])
  if sum(x[0]==group for x in selected)>=12:break
print('AVAILABLE',len({g['id'] for _,g,_ in candidates}),len({g['id'] for _,g,_ in controls}),flush=True)
assert selected
print('SELECT',json.dumps([{'group':a,'id':g['id'],'opt_white':g['opt_white'],'ply':i,'drop':d} for a,d,g,i in selected]),flush=True)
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

# Threshold frozen on original development sample: grid 100..500, steps25,
# balanced drop/control accuracy; best 200 (18/24). No reference Q used.
limit=2400
for group,drop,g,i in selected:
 base=root_search(g,i,limit)
 start=time.monotonic();a=replay(g,i)
 try:legal=a.send('LEGAL').split(' ; ')[1:]
 finally:a.close()
 assert len(legal)>=2
 coarse=[child(g,i,z,25) for z in legal]
 span=max(z['q'] for z in coarse)-min(z['q'] for z in coarse)
 trigger=span>=200 and not any(invalid(z) for z in coarse)
 top4=[];mid=[];top2=[];deep=[]
 def remaining():return max(1,int(limit-(time.monotonic()-start)*1000))
 if trigger:
  top4=sorted(coarse,key=lambda z:(-z['q'],z['move']))[:4]
  mid=[child(g,i,z['move'],min(150,max(1,remaining()//(len(top4)+2)))) for z in top4]
  top2=top4[:2] if any(invalid(z) for z in mid) else sorted(mid,key=lambda z:(-z['q'],z['move']))[:2]
  for j,z in enumerate(top2):deep.append(child(g,i,z['move'],max(1,remaining()//(len(top2)-j))))
  final=top2[0]['move'] if any(invalid(z) for z in deep) else sorted(deep,key=lambda z:(-z['q'],z['move']))[0]['move']
 else:
  fallback=root_search(g,i,remaining());final=fallback['move']
 assert final in legal and base['move'] in legal
 print('RESULT '+json.dumps({'id':g['id'],'opt_white':g['opt_white'],'group':group,'ply':i,'drop':drop,'legal_count':len(legal),'baseline':base,'coarse':coarse,'span':span,'trigger':trigger,'top4':top4,'mid':mid,'top2':top2,'deep':deep,'choice':final,'end_to_end_ms':1000*(time.monotonic()-start)}),flush=True)

```

```python
"""Evaluate disagreement between two frozen strategies. One Scan process per
position, new-game before every search, randomized order, both children.
Same choices -> exact zero pairwise difference, no need to evaluate.
"""
import json,pathlib,sys,time,random
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scan_bench'))
import match as m
root=m.P
pool={o['id']:o for o in json.loads((root/'openings.json').read_text())}
games={(g['id'],g['opt_white']):g for c in (2,3) for l in (root/f'games_{c}.jsonl').read_text().splitlines()[:125] for g in [json.loads(l)]}
log=pathlib.Path(__file__).resolve().with_name('gated_eval.log')
rng=random.Random(20261228)
seen=set()
target=None
while target is None or len(seen)<target:
 for ln in log.read_text().splitlines():
  if ln.startswith('SELECT '):target=len(json.loads(ln[7:]))
  if not ln.startswith('RESULT '):continue
  try:r=json.loads(ln[7:])
  except json.JSONDecodeError:continue
  if r['id'] in seen:continue
  seen.add(r['id']);g=games[r['id'],r['opt_white']];o=pool[r['id']];moves={'baseline':r['baseline']['move'],'cascade':r['choice']}
  out={k:r[k] for k in ('group','id','opt_white','ply','drop')};out['moves']=moves;out['q']={}
  if moves['baseline']==moves['cascade']:
   print('RESULT '+json.dumps(out),flush=True);continue
  h=[m.hubmove(x[1]) for x in g['moves'][:r['ply']]];initial=m.hubpos(o['state'].split()[6])
  s=m.Scan(5)
  try:
   for budget in (400,1200):
    out['q'][str(budget)]={}; order=list(moves);rng.shuffle(order)
    for k in order:
     s.send('new-game');m.MS=budget
     hm,n,d,sc,wall,cpu,extra=s.search(initial,h+[m.hubmove(moves[k])])
     out['q'][str(budget)][k]={'q':-sc,'depth':d,'nodes':n,'wall':wall}
  finally:s.close()
  print('RESULT '+json.dumps(out),flush=True)
 if target is None or len(seen)<target:time.sleep(2)

```
