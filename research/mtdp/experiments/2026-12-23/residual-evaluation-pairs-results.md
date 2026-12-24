# MTDP — résultat des résidus géométriques Jass/Scan

32 paires d'actions, 29 évaluables (ids 29,176,193 exclus sur règle profondeur/nœuds/score), développement 13 positions, test 16. Jass 1200ms médian profondeur 21, Scan 20 environ sur test (unités moteurs différentes). Pente de calibration 0,80286. Correction des neuf variables fixée avant test, ridge λ=10. MAE développement 0,14149→0,08847 (−37,5%), test 0,15959→0,19984 (+25,2%); delta bootstrap conditionnel +0,04025, IC95 [0,00259;0,10016], n=16, prudence. Accord de signe test 8/13→9/13, insuffisant pour retenir. Sur l'ensemble 14/26 préférences non nulles concordent sans correction. Les cas 23 et 68 illustrent surtout des écarts de préférence sous-estimés (Jass +0,25/+0,21, Scan +0,84/+0,92). Cas 9 : correction +0,504 alors que Scan +0,02. Les variables élémentaires ne généralisent pas; ne pas adopter les poids, ni retoucher λ sur ce test. Les deux variables matériau et progression sont invariantes dans ce lot de couples de coups calmes de pions (coefficients zéro).

Suite : rechercher des configurations relationnelles et menaces à plusieurs demi-coups, analyser les PV des désaccords stables et les variations avec le budget, distinguer évaluation et recherche avec des labels de même profondeur ou tablebase quand disponible. Les différences Scan ne sont pas une vérité terrain; préserver corpus WDL. Ce test n'est pas un entraînement réel.

Exécution : après les 32 paires Jass et 9 paires Scan, arrêt volontaire du worker séquentiel. Les 23 restantes ont été réparties entre cores4/5 selon parité d'index, mêmes paramètres et processus frais par position. Aucun doublon, 32/32 résultats complets. Traces Jass archivées séparément dans residual-evaluation-jass-traces.md. Voici résultats, SHA, log Scan compressé et scripts de reprise et rapport.

```text
EXCLUDED [29, 176, 193]
SLOPE 0.802861685214627 FEATURES {'material_proxy': 0.0, 'pawn_advance': 0.0, 'center': -0.04542579679997793, 'own_links': 0.002714387081931311, 'isolated': 0.004034152474720184, 'backrank': 0.007460516802447853, 'flank_imbalance': -0.02142878606537762, 'opponent_legal': -0.05596968719165332, 'opponent_forced_capture': 0.05268850974267999}
train N 13 nonzero 13 both_nonzero 12 Jass sign match 6 base match 6 ridge match 5 MAE base 0.14148587501528678 MAE ridge 0.08847029269538546 depth medians [20. 21. 20. 19.]
ID Jass_delta Scan_delta base pred
73 -0.05 0.01 -0.0401 -0.0879
65 -0.06 -0.04 -0.0482 0.0264
79 0.08 -0.04 0.0642 0.0072
169 0.0 -0.16 0.0 0.0014
140 0.08 0.15 0.0642 0.0757
114 0.05 0.03 0.0401 0.0354
69 0.11 -0.21 0.0883 0.0267
185 0.23 -0.05 0.1847 0.1085
76 -0.02 -0.08 -0.0161 -0.07
160 -0.06 -0.01 -0.0482 0.0395
192 -0.08 0.05 -0.0642 -0.0405
179 0.17 0.74 0.1365 0.5939
63 -0.01 0.06 -0.008 0.0661
test N 16 nonzero 13 both_nonzero 13 Jass sign match 8 base match 8 ridge match 9 MAE base 0.15959459459459457 MAE ridge 0.19984173934799815 depth medians [21. 21. 20. 20.]
ID Jass_delta Scan_delta base pred
82 0.01 0.07 0.008 0.0195
117 -0.13 0.28 -0.1044 -0.1015
127 -0.05 -0.02 -0.0401 -0.0416
42 0.0 0.0 0.0 -0.0719
15 -0.02 0.04 -0.0161 -0.037
23 0.25 0.84 0.2007 0.2029
68 0.21 0.92 0.1686 0.1194
60 -0.05 0.06 -0.0401 -0.0439
147 0.03 0.0 0.0241 0.0159
49 0.01 -0.06 0.008 0.0143
74 0.05 0.14 0.0401 0.0653
103 -0.04 -0.09 -0.0321 -0.0354
9 -0.03 0.02 -0.0241 0.504
77 0.04 0.21 0.0321 0.023
87 0.09 0.02 0.0723 0.1658
22 0.02 0.0 0.0161 0.017
all N 29 nonzero 26 both_nonzero 25 Jass sign match 14 base match 14 ridge match 14 MAE base 0.15147689271421522 MAE ridge 0.14991660808993035 depth medians [21. 21. 20. 20.]
ID Jass_delta Scan_delta base pred
73 -0.05 0.01 -0.0401 -0.0879
65 -0.06 -0.04 -0.0482 0.0264
79 0.08 -0.04 0.0642 0.0072
169 0.0 -0.16 0.0 0.0014
140 0.08 0.15 0.0642 0.0757
114 0.05 0.03 0.0401 0.0354
69 0.11 -0.21 0.0883 0.0267
185 0.23 -0.05 0.1847 0.1085
76 -0.02 -0.08 -0.0161 -0.07
160 -0.06 -0.01 -0.0482 0.0395
192 -0.08 0.05 -0.0642 -0.0405
179 0.17 0.74 0.1365 0.5939
63 -0.01 0.06 -0.008 0.0661
82 0.01 0.07 0.008 0.0195
117 -0.13 0.28 -0.1044 -0.1015
127 -0.05 -0.02 -0.0401 -0.0416
42 0.0 0.0 0.0 -0.0719
15 -0.02 0.04 -0.0161 -0.037
23 0.25 0.84 0.2007 0.2029
68 0.21 0.92 0.1686 0.1194
60 -0.05 0.06 -0.0401 -0.0439
147 0.03 0.0 0.0241 0.0159
49 0.01 -0.06 0.008 0.0143
74 0.05 0.14 0.0401 0.0653
103 -0.04 -0.09 -0.0321 -0.0354
9 -0.03 0.02 -0.0241 0.504
77 0.04 0.21 0.0321 0.023
87 0.09 0.02 0.0723 0.1658
22 0.02 0.0 0.0161 0.017
TEST PAIRED MAE DELTA ridge-base 0.04024714475340356 bootstrap95 [0.00258926 0.10015776]
---SHA---
d7535587c60b9ec44c6c460b301f4748be8d146081e4b9ec73633d9abc0def7d  residual_pairs_scan_combined.log
de1bff577b2f121d525771d0e7c07dca1a85d23920fd2a8c3df5c717a41a7787  residual_pairs_resume.py
d0a4e37cdda766fad058c7952821d97dde8c6459f8a6fb32a97f8f38cd9ea1aa  residual_pairs_combined_report.py
---REFGZIP---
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
MZ0g8e0jAAA=

---RESUME---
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
core=int(sys.argv[2])
prev={json.loads(l[7:])["id"] for l in pathlib.Path(__file__).resolve().with_name("residual_pairs_scan.log").read_text().splitlines() if l.startswith("RESULT ")}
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
 r=json.loads(line[7:])
 if r['id'] in prev or j%2!=core%2:continue
 g=games[r['id'],r['opt_white']];o=pool[r['id']]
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
  h=[m.hubmove(x[1]) for x in g['moves'][:r['ply']]];initial=m.hubpos(o['state'].split()[6]);s=m.Scan(core)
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
J=load('residual_pairs_jass.log');S=load('residual_pairs_scan_combined.log')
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
# Paired bootstrap conditional on fit, small sample exploratory interval.
x,y,X=arrays(test);base=scale*x;pred=base+(X/rms)@beta
diff=abs(y-pred)-abs(y-base)
rng=np.random.default_rng(20261230);bs=np.mean(rng.choice(diff,(20000,len(diff)),replace=True),axis=1)
print('TEST PAIRED MAE DELTA ridge-base',np.mean(diff),'bootstrap95',np.quantile(bs,[.025,.975]))

```
