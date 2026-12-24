# Confirmation indépendante de la cascade 4→2

Paramètres congelés : 25 ms tous coups, 150 ms top4, reste entre top2, budget nominal 2400 ms. 24 nouvelles ouvertures parmi les 250 premières parties, aucune des 24 ouvertures exploratoires. 12 chutes et 12 témoins éligibles, tirés par seed 20261225, ouverture unique. Pas de Scan durant choix. Comparer à racine 2400ms, puis évaluer les coups divergents avec Scan (400/1200ms par successeur, signe inversé, no-game-data) ; exclure mesures profondeur/nœuds0, et rapporter temps bout en bout. Résultat évalué par delta Q commun, pas simple accord de coup. Échantillon segmenté et conditionné, pas un test de force Elo.

```
SELECT [{"group": "drop", "id": 52, "opt_white": true, "ply": 64, "drop": 80}, {"group": "drop", "id": 47, "opt_white": false, "ply": 61, "drop": 78}, {"group": "drop", "id": 95, "opt_white": false, "ply": 49, "drop": 77}, {"group": "drop", "id": 11, "opt_white": true, "ply": 64, "drop": 70}, {"group": "drop", "id": 115, "opt_white": true, "ply": 60, "drop": 95}, {"group": "drop", "id": 44, "opt_white": false, "ply": 57, "drop": 101}, {"group": "drop", "id": 6, "opt_white": true, "ply": 36, "drop": 66}, {"group": "drop", "id": 10, "opt_white": false, "ply": 63, "drop": 75}, {"group": "drop", "id": 50, "opt_white": true, "ply": 60, "drop": 102}, {"group": "drop", "id": 175, "opt_white": true, "ply": 58, "drop": 79}, {"group": "drop", "id": 104, "opt_white": true, "ply": 64, "drop": 80}, {"group": "drop", "id": 144, "opt_white": false, "ply": 41, "drop": 80}, {"group": "control", "id": 161, "opt_white": true, "ply": 46, "drop": 11}, {"group": "control", "id": 36, "opt_white": false, "ply": 43, "drop": -5}, {"group": "control", "id": 26, "opt_white": true, "ply": 12, "drop": 0}, {"group": "control", "id": 30, "opt_white": false, "ply": 21, "drop": 4}, {"group": "control", "id": 151, "opt_white": false, "ply": 17, "drop": -5}, {"group": "control", "id": 112, "opt_white": true, "ply": 16, "drop": 0}, {"group": "control", "id": 59, "opt_white": true, "ply": 38, "drop": -7}, {"group": "control", "id": 12, "opt_white": false, "ply": 61, "drop": -1}, {"group": "control", "id": 16, "opt_white": false, "ply": 39, "drop": 5}, {"group": "control", "id": 94, "opt_white": true, "ply": 22, "drop": 2}, {"group": "control", "id": 48, "opt_white": true, "ply": 34, "drop": -5}, {"group": "control", "id": 33, "opt_white": false, "ply": 19, "drop": 3}]
"""Frozen holdout: same cascade 25ms all, top4 150ms each, top2 split remainder.
No Scan input to decisions. Separate old 24 opening IDs. Nominal 2400ms.
"""
import json,pathlib,sys,time,random
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scan_bench'))
import match as m
root=m.P
pool={o['id']:o for o in json.loads((root/'openings.json').read_text())}
games=[json.loads(l) for c in (2,3) for l in (root/f'games_{c}.jsonl').read_text().splitlines()[:125]]
old=pathlib.Path(__file__).resolve().with_name('budget_sensitivity.log')
used={json.loads(l[7:])['id'] for l in old.read_text().splitlines() if l.startswith('RESULT ')}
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
rng=random.Random(20261225);rng.shuffle(candidates);rng.shuffle(controls)
selected=[]
for group,rows in [('drop',candidates),('control',controls)]:
 for drop,g,i in rows:
  if g['id'] in used:continue
  selected.append((group,drop,g,i));used.add(g['id'])
  if sum(x[0]==group for x in selected)>=12:break
assert len(selected)==24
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
for group,drop,g,i in selected:
 base=root_search(g,i,2400)
 start=time.monotonic();a=replay(g,i)
 try:legal=a.send('LEGAL').split(' ; ')[1:]
 finally:a.close()
 assert len(legal)>=2
 coarse=[child(g,i,z,25) for z in legal]
 fallback=None
 if any(invalid(z) for z in coarse):
  fallback=root_search(g,i,2400-25*len(legal));top4=[];mid=[];top2=[];deep=[];final=fallback['move']
 else:
  top4=sorted(coarse,key=lambda z:(-z['q'],z['move']))[:4]
  mid=[child(g,i,z['move'],150) for z in top4]
  top2=top4[:2] if any(invalid(z) for z in mid) else sorted(mid,key=lambda z:(-z['q'],z['move']))[:2]
  budget=2400-25*len(legal)-150*len(top4)
  assert budget>0
  deep=[child(g,i,z['move'],budget//len(top2)) for z in top2]
  final=top2[0]['move'] if any(invalid(z) for z in deep) else sorted(deep,key=lambda z:(-z['q'],z['move']))[0]['move']
 assert final in legal and base['move'] in legal
 print('RESULT '+json.dumps({'id':g['id'],'opt_white':g['opt_white'],'group':group,'ply':i,'drop':drop,'legal_count':len(legal),'baseline':base,'coarse':coarse,'top4':top4,'mid':mid,'top2':top2,'deep':deep,'choice':final,'fallback':fallback,'end_to_end_ms':1000*(time.monotonic()-start)}),flush=True)

```
