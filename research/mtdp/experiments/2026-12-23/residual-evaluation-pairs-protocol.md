# MTDP — Résidus d'évaluation décisionnelle, géométrie

JF souhaite comprendre quelles variables d'évaluation échappent à Jass. Première exploration sans entraînement des poids ni modification du moteur. Travailler sur les deux meilleurs coups à 150ms parmi les quatre du dernier échantillon de 32 ouvertures (sélection fixée sans Scan), ordre lexical pour orienter le contraste a−b; ordre d'exécution randomisé seed20261230+j. Recherche forcée de chacun des deux successeurs, full history, Jass/RC2 CURRICULUM 1200ms core4, Scan 3.1 1200ms core5 Intel, nouvelle partie par recherche. Profondeurs observées mais non comparables strictement entre moteurs. Exclure recherche sans nœud/profondeur, mate/score extrême. Premières 16 ouvertures développement, dernières 16 test, sans réglage sur le test. Scan est référence imparfaite, mesure mêlant évaluation et recherche; aucune prétention de vérité.

Contrastes antisymétriques : x=(Jass(a)−Jass(b))/100, y=Scan(a)−Scan(b). Baseline calibrée par moindres carrés sans intercept, pente≥0 sur développement seulement. Correction linéaire y≈s x + wᵀ(φ(a)−φ(b)), ridge λ=10 avec échelle RMS sur train (pas de centrage, garde antisymétrie). φ décrit neuf caractéristiques géométriques simples du successeur : proxy matériel (dame=3, pas une valeur optimale), avancée des pions, centralité, connexions diagonales, isolés, gardiens du dernier rang, déséquilibre d'ailes, mobilité adverse, nombre maximal de prises adverses. Les sept premières sont relatives au camp qui vient de jouer; les deux dernières correspondent aux réponses adverses. Un modèle à intercept nul change exactement de signe si on échange les actions. Il sert à détecter une piste, pas à publier neuf poids nouveaux à partir d'un échantillon minuscule. Évaluer MAE des écarts et accord de signe sur lot test, profondeur/nœuds et limites. Pas d'Elo ni de garantie causalité. Corpus WDL restant intact.

```python
"""Frozen paired residual diagnostic: same two candidates selected by Jass 150ms.
Run separately for Jass core4 and Scan core5. No weight updates."""
import json,pathlib,sys,random
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scan_bench'))
import match as m
root=m.P
pool={o['id']:o for o in json.loads((root/'openings.json').read_text())}
games={(g['id'],g['opt_white']):g for c in (2,3) for l in (root/f'games_{c}.jsonl').read_text().splitlines()[:125] for g in [json.loads(l)]}
log=pathlib.Path(__file__).resolve().with_name('relative_margin_random.log')
mode=sys.argv[1]
def replay(g,i):
 a=m.Jass(4);o=pool[g['id']]
 assert a.send(f"OPEN {o['seed']} {o['plies']}")==o['state']
 for x in g['moves'][:i]:a.send('MOVE '+x[1])
 return a
def xy(v):
 r,c=divmod(v-1,5);return r,2*c+(1-r%2)
def side_stats(fen,side):
 b=m.hubpos(fen)[1:];p=[xy(i+1) for i,x in enumerate(b) if x==side.lower()]
 kings=[xy(i+1) for i,x in enumerate(b) if x==side]
 occ=set(p+kings)
 adv=sum((9-r if side=='W' else r) for r,c in p)
 center=sum((4.5-abs(c-4.5)) for r,c in p+kings)
 links=sum((r+dr,c+dc) in occ for r,c in occ for dr in (-1,1) for dc in (-1,1))/2
 iso=sum(not any((r+dr,c+dc) in occ for dr in (-1,1) for dc in (-1,1)) for r,c in occ)
 back=sum(r==(9 if side=='W' else 0) for r,c in p)
 flank=abs(sum(c<5 for r,c in p+kings)-sum(c>=5 for r,c in p+kings))
 return [len(p)+3*len(kings),adv,center,links,iso,back,flank]
for j,line in enumerate(l for l in log.read_text().splitlines() if l.startswith('RESULT ')):
 r=json.loads(line[7:]);g=games[r['id'],r['opt_white']];o=pool[r['id']]
 valid=[z for z in r['mid'] if z['nodes']>0 and z['depth']>0 and not z.get('terminal')]
 if len(valid)<2:continue
 top=sorted(valid,key=lambda z:(-z['q'],z['move']))[:2]
 moves=sorted(z['move'] for z in top);order=list(moves);random.Random(20261230+j).shuffle(order)
 out={'id':r['id'],'split':'train' if j<16 else 'test','ply':r['ply'],'opt_white':r['opt_white'],'moves':moves,'q':{}}
 if mode=='jass':
  for move in order:
   e=replay(g,r['ply'])
   try:
    assert move in e.send('LEGAL').split(' ; ')[1:]
    state=e.send('MOVE '+move).split()
    if state[3]!='-':
     out['q'][move]={'terminal':state[3]};continue
    side='W' if r['opt_white'] else 'B';opp='B' if side=='W' else 'W'
    f=[a-b for a,b in zip(side_stats(state[6],side),side_stats(state[6],opp))]
    f += [int(state[4]),max(int(z.split()[2]) for z in e.send('LEGAL').split(' ; ')[1:])]
    q=e.send('SEARCH 1200').split()
    out['q'][move]={'q':-int(q[8]),'depth':int(q[7]),'nodes':int(q[6]),'wall':float(q[9]),'features':f,'fen':state[6]}
   finally:e.close()
 else:
  h=[m.hubmove(x[1]) for x in g['moves'][:r['ply']]];initial=m.hubpos(o['state'].split()[6]);s=m.Scan(5)
  try:
   for move in order:
    s.send('new-game');m.MS=1200
    hm,n,d,sc,wall,cpu,extra=s.search(initial,h+[m.hubmove(move)])
    out['q'][move]={'q':-sc,'depth':d,'nodes':n,'wall':wall}
  finally:s.close()
 print('RESULT '+json.dumps(out),flush=True)
---REPORT---
import json,numpy as np
from pathlib import Path
def load(n):return {r['id']:r for l in Path(n).read_text().splitlines() if l.startswith('RESULT ') for r in [json.loads(l[7:])]}
J=load('residual_pairs_jass.log');S=load('residual_pairs_scan.log')
assert set(J)==set(S)
names=['material_proxy','pawn_advance','center','own_links','isolated','backrank','flank_imbalance','opponent_legal','opponent_forced_capture']
rows=[]
excluded=[]
for k,j in J.items():
 s=S[k];assert j['moves']==s['moves'] and j['split']==s['split']
 a,b=j['moves'];ja,jb=j['q'][a],j['q'][b];sa,sb=s['q'][a],s['q'][b]
 if any(z.get('nodes',0)<=0 or z.get('depth',0)<=0 for z in [ja,jb,sa,sb]) or any(abs(z['q'])>=lim for z,lim in [(ja,10000),(jb,10000),(sa,100),(sb,100)]):
  excluded.append(k);continue
 rows.append((k,j['split'],(ja['q']-jb['q'])/100,sa['q']-sb['q'],[x-y for x,y in zip(ja['features'],jb['features'])],ja['depth'],jb['depth'],sa['depth'],sb['depth']))
print('EXCLUDED',excluded)
train=[r for r in rows if r[1]=='train'];test=[r for r in rows if r[1]=='test']
assert len(train)>=8 and len(test)>=8
def arrays(rs):return np.array([r[2] for r in rs]),np.array([r[3] for r in rs]),np.array([r[4] for r in rs])
x,y,X=arrays(train);scale=max(0,(x@y)/(x@x));R=y-scale*x
rms=np.sqrt(np.mean(X**2,axis=0));rms=np.where(rms>0,rms,1);Z=X/rms
beta=np.linalg.solve(Z.T@Z+10*np.eye(Z.shape[1]),Z.T@R)
print('SLOPE',scale,'FEATURES',dict(zip(names,beta.tolist())))
for label,rs in [('train',train),('test',test),('all',rows)]:
 x,y,X=arrays(rs);base=scale*x;pred=base+(X/rms)@beta
 print(label,'N',len(rs),'nonzero',sum(y!=0),'both_nonzero',sum((y!=0)&(x!=0)),'Jass sign match',sum((np.sign(x)==np.sign(y))&(y!=0)),'base match',sum((np.sign(base)==np.sign(y))&(y!=0)),'ridge match',sum((np.sign(pred)==np.sign(y))&(y!=0)),'MAE base',np.mean(abs(y-base)),'MAE ridge',np.mean(abs(y-pred)),'depth medians',np.median(np.array([r[5:] for r in rs]),axis=0))
 print('ID Jass_delta Scan_delta base pred')
 for r,b,p in zip(rs,base,pred):print(r[0],round(r[2],4),round(r[3],4),round(b,4),round(p,4))

```
