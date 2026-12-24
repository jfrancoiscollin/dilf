# MTDP — menaces de matériel à horizon variable

Générateur Python indépendant de dames internationales, majorité obligatoire, dames volantes, pièces capturées bloquantes, promotion en fin de rafle. 320 comparaisons des ensembles complets de coups légaux avec Jass sur 64 successeurs et continuations aléatoires de 4 demi-coups, zéro divergence; 40 contrôles supplémentaires sur les cas difficiles préexistants, zéro divergence. Ce n'est pas une preuve universelle du générateur.

## Méthode mathématique
V_h(b,s)=max_a −V_{max(0,h−1)}(a(b),opposé(s)), avec évaluation matérielle (pion 1, dame 3) si h=0 ET aucune prise obligatoire, et −100 si aucun coup légal. Les captures forcées sont résolues jusqu'au prochain nœud calme, donc terminaison par diminution stricte du nombre de pièces dans la phase de captures. Le résultat est exact pour ce proxy fini, sans histoire de répétition et sans valeur positionnelle. Il ne garantit pas de perte de la partie, ni une perte à un horizon arbitraire. On compare deux coups candidats par contraste des déficits de matière relatifs au successeur immédiatement après le coup.

## Résultat
Sur 64 successeurs (32 paires), 7 montrent un déficit matériel à au moins un horizon 0–3. Dans les deux cas test où Scan accentuait la préférence (23,68), la distinction émerge après plusieurs demi-coups : id23, 18–23 neutre, 5–10 perd un pion au proxy h3 puis h4. Id68, 12–18 neutre à h2/h3, 4–10 perd un pion; mais à h4 les deux perdent un pion, donc préférence matérielle disparaît. Cas179 : une préférence proxy opposée à Scan à h0–3 disparaît à h4. Cas193 : déficit à h0–1 disparaît à h2. Cas176 : déficit apparu h2 persiste h4. Ce sont des exemples sélectionnés a posteriori, pas fréquence générale. Les séquences témoins minimax sont enregistrées.

Stress-test des 20 désaccords Jass/Scan du lot difficile antérieur : 17 références Scan valides. À h2–4 seulement 2 contrastes matériels non nuls; un contredit la préférence Scan, l'autre correspond à une égalité Scan. Donc les menaces matérielles seules ne sont pas un prédicteur général des désaccords. Elles restent un diagnostic exact du proxy, utile pour séparer menace temporaire/réelle à horizon fixé et pour le programme d'équivalence décisionnelle.

## Fragilité des réponses
Pour chaque réponse adverse z, évaluer tous les coups légaux de défense, puis uniquement captures forcées. Soit M_z leur meilleure valeur proxy. Définir f_z= fraction des décisions de défense dont la valeur est au moins une unité sous M_z. Quatre variables max f_z, moyenne f_z, minimum du nombre de réponses sûres (relatives au proxy) et fraction des coups adverses donnant f_z>0. Correction ridge identique au test résiduel, train13/test16 déjà examinés donc exploratoire: MAE train 0,14149→0,12197; test 0,15959→0,23245 (+45,7 %), signe 8/13→6/13. Rejet, pas d'ajustement sur ce petit lot. Pas de modification poids/production.

Conclusion : l'horizon modifie bien les équivalences décisionnelles; il faut intégrer l'évolution du regret et des compensations plutôt que pénaliser une perte matérielle instantanée. Prochaine direction : sur corpus plus large et indépendant, distinguer les motifs de compensation / mobilité future et développer des cibles d'apprentissage robustes à la profondeur, avec références de recherche approfondies ou finales exactes. Les résultats actuels ne permettent pas d'attribuer le déficit Elo à une cause précise.

Scripts, résultats et traces compressées (gzip/base64), SHA-256 :
```text
13398 tactical_fragility.log
10311 tactical_geometry.log
 8077 tactical_stress.log
 5146 tactical_witness.log
  973 tactical_fragility.py
 2467 tactical_fragility_report.py
 4190 tactical_geometry.py
 1112 tactical_stress.py
  780 tactical_witness.py
46454 total
a8864bb7ddc6bd8883ae06c80f2c819b26bd935252ee7b367713ba002cc86e99  tactical_fragility.log
fcc414f0b224f3b67533838e792b38f480ad344ad214e00f6ec37cafc25ef2c3  tactical_geometry.log
3da9a0b4d8cd84fbb1f102134839a23444f3bc8014e31ae19bb3de49fc0fd9af  tactical_stress.log
af321f50eae8188496ec1e6df05881b9fee4b90d391e80a09ea850f665629b78  tactical_witness.log
cbcb9f7791a959817c09576782b55117443a65529ed0d7c13714f483e6dc2db3  tactical_fragility.py
b8d93c6c5ebdb07d3138c45f9d5a5ddb664b66b22b3286b143d6523177bd0295  tactical_fragility_report.py
070304778daca2338f01a0244c438f4f87f14188c11d152b1753b1b9686ebbdb  tactical_geometry.py
4cd9b420c6869eadd9ccd79ccb24c814519e95564570765ca9eb082b2122ca9d  tactical_stress.py
40628bf40d0f87da50e97cb0d7c6f5216755a2c3e5441939a7c16f56f6ea7a36  tactical_witness.py
EXCLUDED [29, 176, 193]
SLOPE 0.802861685214627 FEATURES {'max_bad_fraction': 0.0167661952665044, 'mean_bad_fraction': 0.06510718925891831, 'min_safe_count': 0.0, 'opponent_trap_fraction': -0.044977736674742634}
train N 13 nonzero 13 both_nonzero 12 Jass sign match 6 base match 6 ridge match 7 MAE base 0.14148587501528678 MAE ridge 0.12196892087614275 depth medians [20. 21. 20. 19.]
ID Jass_delta Scan_delta base pred
73 -0.05 0.01 -0.0401 -0.0155
65 -0.06 -0.04 -0.0482 -0.0956
79 0.08 -0.04 0.0642 -0.0362
169 0.0 -0.16 0.0 -0.0291
140 0.08 0.15 0.0642 -0.0039
114 0.05 0.03 0.0401 0.0229
69 0.11 -0.21 0.0883 0.0883
185 0.23 -0.05 0.1847 0.1847
76 -0.02 -0.08 -0.0161 -0.0405
160 -0.06 -0.01 -0.0482 -0.0533
192 -0.08 0.05 -0.0642 -0.0366
179 0.17 0.74 0.1365 0.2941
63 -0.01 0.06 -0.008 -0.0005
test N 16 nonzero 13 both_nonzero 13 Jass sign match 8 base match 8 ridge match 6 MAE base 0.15959459459459457 MAE ridge 0.23245204607851466 depth medians [21. 21. 20. 20.]
ID Jass_delta Scan_delta base pred
82 0.01 0.07 0.008 -0.0145
117 -0.13 0.28 -0.1044 -0.4458
127 -0.05 -0.02 -0.0401 0.0597
42 0.0 0.0 0.0 0.0586
15 -0.02 0.04 -0.0161 -0.2081
23 0.25 0.84 0.2007 0.2007
68 0.21 0.92 0.1686 0.1965
60 -0.05 0.06 -0.0401 -0.1181
147 0.03 0.0 0.0241 0.2274
49 0.01 -0.06 0.008 0.0964
74 0.05 0.14 0.0401 0.0468
103 -0.04 -0.09 -0.0321 0.0463
9 -0.03 0.02 -0.0241 0.0831
77 0.04 0.21 0.0321 0.0349
87 0.09 0.02 0.0723 0.031
22 0.02 0.0 0.0161 -0.1192
all N 29 nonzero 26 both_nonzero 25 Jass sign match 14 base match 14 ridge match 13 MAE base 0.15147689271421522 MAE ridge 0.18292512788434792 depth medians [21. 21. 20. 20.]
ID Jass_delta Scan_delta base pred
73 -0.05 0.01 -0.0401 -0.0155
65 -0.06 -0.04 -0.0482 -0.0956
79 0.08 -0.04 0.0642 -0.0362
169 0.0 -0.16 0.0 -0.0291
140 0.08 0.15 0.0642 -0.0039
114 0.05 0.03 0.0401 0.0229
69 0.11 -0.21 0.0883 0.0883
185 0.23 -0.05 0.1847 0.1847
76 -0.02 -0.08 -0.0161 -0.0405
160 -0.06 -0.01 -0.0482 -0.0533
192 -0.08 0.05 -0.0642 -0.0366
179 0.17 0.74 0.1365 0.2941
63 -0.01 0.06 -0.008 -0.0005
82 0.01 0.07 0.008 -0.0145
117 -0.13 0.28 -0.1044 -0.4458
127 -0.05 -0.02 -0.0401 0.0597
42 0.0 0.0 0.0 0.0586
15 -0.02 0.04 -0.0161 -0.2081
23 0.25 0.84 0.2007 0.2007
68 0.21 0.92 0.1686 0.1965
60 -0.05 0.06 -0.0401 -0.1181
147 0.03 0.0 0.0241 0.2274
49 0.01 -0.06 0.008 0.0964
74 0.05 0.14 0.0401 0.0468
103 -0.04 -0.09 -0.0321 0.0463
9 -0.03 0.02 -0.0241 0.0831
77 0.04 0.21 0.0321 0.0349
87 0.09 0.02 0.0723 0.031
22 0.02 0.0 0.0161 -0.1192
TEST PAIRED MAE DELTA ridge-base 0.07285745148392006 bootstrap95 [0.0294844  0.12370725]
---SCRIPTS---
----tactical_geometry.py
"""Finite material-threat features, independent Python international draughts generator."""
import json,pathlib,sys,random,functools,time
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scan_bench'))
import match as m
root=m.P
P=pathlib.Path(__file__).resolve().parent
pool={o['id']:o for o in json.loads((root/'openings.json').read_text())}
games={(g['id'],g['opt_white']):g for c in (2,3) for l in (root/f'games_{c}.jsonl').read_text().splitlines()[:125] for g in [json.loads(l)]}
coords=[(r,2*c+(1-r%2)) for r in range(10) for c in range(5)]
at={p:i for i,p in enumerate(coords)}
D=[(-1,-1),(-1,1),(1,-1),(1,1)]
rays=tuple(tuple(tuple(at[(r+dr*j,c+dc*j)] for j in range(1,10) if (r+dr*j,c+dc*j) in at) for dr,dc in D) for r,c in coords)
def parse(fen):return tuple(m.hubpos(fen)[1:]),fen[0].lower()
def promo(p,t):return p.islower() and coords[t][0]==(0 if p=='w' else 9)
def move_str(a):f,t,n,pr,mask=a;return f'{f+1} {t+1} {n} {int(pr)} {mask}'
def legal(b,s):
 caps=set()
 for f,p in enumerate(b):
  if p.lower()!=s:continue
  bb=list(b);bb[f]='e'
  def rec(i,mask,n):
   found=False
   for ray in rays[i]:
    if p.isupper():
     victim=None
     for j in ray:
      q=bb[j]
      if victim is None:
       if q=='e':continue
       if q.lower()==s or mask>>j&1:break
       victim=j
      elif q=='e':
       found=True;rec(j,mask|1<<victim,n+1)
      else:break
    elif len(ray)>=2:
     j,k=ray[:2]
     if bb[j]!='e' and bb[j].lower()!=s and not(mask>>j&1) and bb[k]=='e':
      found=True;rec(k,mask|1<<j,n+1)
   if not found and n:caps.add((f,i,n,promo(p,i),mask))
  rec(f,0,0)
 if caps:
  n=max(x[2] for x in caps);return tuple(sorted(z for z in caps if z[2]==n))
 quiet=[]
 for f,p in enumerate(b):
  if p.lower()!=s:continue
  for ray in rays[f]:
   for i in ray:
    if b[i]!='e':break
    if p.islower() and (coords[i][0]-coords[f][0])!=(-1 if s=='w' else 1):break
    quiet.append((f,i,0,promo(p,i),0))
    if p.islower():break
 return tuple(sorted(quiet))
def apply(b,a):
 f,t,n,pr,mask=a;p=b[f];bb=list(b);bb[f]='e'
 for j in range(50):
  if mask>>j&1:bb[j]='e'
 bb[t]=p.upper() if pr else p
 return tuple(bb)
def opp(s):return 'b' if s=='w' else 'w'
def material(b,s):return sum((1 if q.islower() else 3)*(1 if q.lower()==s else -1) for q in b if q!='e')
def replay(e,g,i,path):
 o=pool[g['id']];assert e.send(f"OPEN {o['seed']} {o['plies']}")==o['state']
 for x in g['moves'][:i]:e.send('MOVE '+x[1])
 state=None
 for z in path:state=e.send('MOVE '+z).split()
 return state
def unique_rows():
 for l in (P/'residual_pairs_jass.log').read_text().splitlines():
  if l.startswith('RESULT '):
   r=json.loads(l[7:])
   for z in r['moves']:
    q=r['q'][z]
    if 'fen' in q:yield r,z,q['fen']
# Check all actual child boards and random two-level continuations using native engine.
rng=random.Random(27418);checks=0
e=m.Jass(4)
try:
 for r,a,fen in unique_rows():
  g=games[r['id'],r['opt_white']];state=replay(e,g,r['ply'],[a]);assert state[6]==fen
  for h in range(5):
   b,s=parse(state[6]);our={move_str(z) for z in legal(b,s)};native=set(e.send('LEGAL').split(' ; ')[1:]);assert our==native,(state,our,native)
   checks+=1
   if not native or state[3]!='-':break
   z=rng.choice(sorted(native));state=e.send('MOVE '+z).split()
finally:e.close()
print('LEGAL_CHECKS',checks,flush=True)
# Exact finite-horizon minimax for material proxy, with capture quiescence.
# No history/draw claim: pure tactical material property, kings=3 by convention.
@functools.lru_cache(maxsize=200000)
def v(b,s,h):
 a=legal(b,s)
 if not a:return -100
 if h==0 and a[0][2]==0:return material(b,s)
 return max(-v(apply(b,z),opp(s),max(0,h-1)) for z in a)
for r,a,fen in unique_rows():
 b,s=parse(fen);own=opp(s);static=material(b,own);f=[]
 for h in range(4):f.append(-v(b,s,h)-static)
 # Replies which guarantee a material loss after one defender response + mandatory capture resolution.
 replies=legal(b,s)
 bad=[z for z in replies if v(apply(b,z),own,1)<static]
 print('RESULT '+json.dumps({'id':r['id'],'split':r['split'],'move':a,'static':static,'material_deltas':f,'threat_replies':len(bad),'reply_count':len(replies),'cache':v.cache_info().currsize}),flush=True)
----tactical_witness.py
from pathlib import Path
src=Path(__file__).with_name('tactical_geometry.py').read_text()
exec(src.split('# Check all actual child boards')[0]+src[src.index('@functools.lru_cache(maxsize=200000)'):src.rindex('for r,a,fen in unique_rows():')])
def pv(b,s,h):
 out=[]
 while True:
  actions=legal(b,s)
  if not actions or (h==0 and actions[0][2]==0):return out
  z=max(actions,key=lambda z:(-v(apply(b,z),opp(s),max(0,h-1)),z))
  out.append(move_str(z));b=apply(b,z);s=opp(s);h=max(0,h-1)
for r,a,fen in unique_rows():
 if r['id'] not in (23,68,179,176,193):continue
 b,s=parse(fen);own=opp(s)
 H=[]
 for h in range(5):
  d=-v(b,s,h)-material(b,own); H.append({'h':h,'delta':d,'pv':pv(b,s,h)})
 print('RESULT '+json.dumps({'id':r['id'],'move':a,'fen':fen,'horizons':H}),flush=True)
----tactical_stress.py
from pathlib import Path
src=Path(__file__).with_name('tactical_geometry.py').read_text()
exec(src.split('# Check all actual child boards')[0]+src[src.index('@functools.lru_cache(maxsize=200000)'):src.rindex('for r,a,fen in unique_rows():')])
e=m.Jass(4);checks=0
try:
 for ln in (P/'forced_q.log').read_text().splitlines():
  if not ln.startswith('RESULT '):continue
  r=json.loads(ln[7:]);g=games[r['id'],r['opt_white']]
  if r['jass']==r['scan']:continue
  out={'id':r['id'],'group':r['group'],'q':{}}
  for label in ('jass','scan'):
   state=replay(e,g,r['ply'],[r[label]])
   b,s=parse(state[6]);assert {move_str(z) for z in legal(b,s)}==set(e.send('LEGAL').split(' ; ')[1:]);checks+=1
   own=opp(s);static=material(b,own)
   out['q'][label]={'fen':state[6],'move':r[label],'static':static,'material_deltas':[-v(b,s,h)-static for h in range(5)]}
  if r['q'] and '1200' in r['q']:
   q=r['q']['1200']
   if all(z['nodes']>0 and z['depth']>0 for z in q.values()):out['scan_delta']=q['scan']['q']-q['jass']['q']
  print('RESULT '+json.dumps(out),flush=True)
finally:e.close()
print('CHECKS',checks,flush=True)
----tactical_fragility.py
from pathlib import Path
src=Path(__file__).with_name('tactical_geometry.py').read_text()
exec(src.split('# Check all actual child boards')[0]+src[src.index('@functools.lru_cache(maxsize=200000)'):src.rindex('for r,a,fen in unique_rows():')])
def fragility(fen):
 b,s=parse(fen);own=opp(s);out=[]
 for z in legal(b,s):
  c=apply(b,z);moves=legal(c,own)
  if not moves:out.append((1.,1.,0));continue
  vals=[-v(apply(c,a),s,0) for a in moves];best=max(vals)
  # Vulnerability to losing at least a material unit versus the best defender reply.
  bad=sum(u<=best-1 for u in vals)
  out.append((bad/len(vals),float(bad>0),len(vals)-bad))
 return {'max_bad_fraction':max(x[0] for x in out),'mean_bad_fraction':sum(x[0] for x in out)/len(out),'min_safe_count':min(x[2] for x in out),'opponent_trap_fraction':sum(x[1] for x in out)/len(out)}
for r,a,fen in unique_rows():print('RESULT '+json.dumps({'id':r['id'],'split':r['split'],'move':a,'features':fragility(fen)}),flush=True)
----tactical_fragility_report.py
import json,numpy as np
from pathlib import Path
def load(n):return {r['id']:r for l in Path(n).read_text().splitlines() if l.startswith('RESULT ') for r in [json.loads(l[7:])]}
J=load('residual_pairs_jass.log');S=load('residual_pairs_scan_combined.log')
assert set(J)==set(S)
F={(r['id'],r['move']):r['features'] for l in Path('tactical_fragility.log').read_text().splitlines() if l.startswith('RESULT ') for r in [json.loads(l[7:])]}
names=list(next(iter(F.values())))
rows=[]
excluded=[]
for k,j in J.items():
 s=S[k];assert j['moves']==s['moves'] and j['split']==s['split']
 a,b=j['moves'];ja,jb=j['q'][a],j['q'][b];sa,sb=s['q'][a],s['q'][b]
 if any(z.get('nodes',0)<=0 or z.get('depth',0)<=0 for z in [ja,jb,sa,sb]) or any(abs(z['q'])>=lim for z,lim in [(ja,10000),(jb,10000),(sa,100),(sb,100)]):
  excluded.append(k);continue
 rows.append((k,j['split'],(ja['q']-jb['q'])/100,sa['q']-sb['q'],[F[k,a][n]-F[k,b][n] for n in names],ja['depth'],jb['depth'],sa['depth'],sb['depth']))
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
---LOGS---
----tactical_geometry.log
H4sIAAAAAAAAA8WZTWsbMRCG7/0VwucGJM1oJPVWSmihOfXjVEowjiGG9IN4Wyil/73aNgVtRzti
Xc+WJAfLG/tB0vvqndHV5fOnV9fPXlw+e/nagLePXl2+fnv1xnzfHG42T0yEx2Zz/Hx3GMqLzXC/
PXzclJEPn77uxwEXjLfm1884fBy2w2FX3rDjM9thf3/Y3l3f7O+G7bGMvivDD7/vywPD7f1+O1zf
78vH748P/zW++na9+/Tl4/iNzpeh3XZ3O36bS5Z+LOPzJq5FBzaGv+koiHQIBrImH1V85JNdyBes
QVyLL2FKbHWzvPuscap8k91nEfNCwGicW43PIbAJ9J0J9EVUqwFCDksBPZQnNAFrPrSeKdiRDAix
mGYD0KnMYEiESwmLgpsmo0MYg/WMEK1MaA2EtWzGZY/LCfOKRuhtWWZG6FAmJIMtq7k42zKnGtET
LUeMBltSUULE1nl32nlyPsJaKz5AiCcQtqSiREjBc79JcmgoZgPQQPSzhBf+z18T0jPIWDNGZ2Ep
4xi8WueeGmNAnm1IXmksVqVpOVADZsxsK3YAlaN1jQfORu7Z1PHsmTU+GyHWhBACC4ddwhlD1CEM
LjpG2NuEM/lQtpvx3QvXhHSdhaZIXMw9yGx8y3DO54kTwuQ4Ye5UyU2pqFg2JGd5iO3w+RJiW+Fh
hvD3+p4+hQl4oVJiWTdnq5ZSk22YKHOtdAjVi/mJmnPGhlA6xVQRyoIU+2eZF8m53otoLbEI1oOc
iw9nm8Z6K6Kznk0jdcQMyjWzrQG98+xc6QCSctNhykfEgkOaCmV/HFbVSa1kRHLMazp8sV1J6fCR
RTZ/zkUJcK5KOdt5EmrAZC036w7gTGpQAQwWLDcZLwICGlDtWk8Afc48vMqA6hqZAAZCVsyjqBF1
D6xNOlDi2VrmS2WCV8OLpUpm6xvE/ZdWPONCSsATocinboETvpwcazJ4ELdfaid+lSOuODQPgzJf
KJ9wAt5MyOrxOcvvJSidYtDz7Y9/OOLIYyNjiXzYnj8RT0ipvDkzBQRA3im0EiCQcjVSx2jCnJjB
yHxFvbDaxScFavQ+UI4IzYr4fBV7XSuVir1xryPzzWRoHcBoQ2YbELO4AcF41YhVO3R0MTAFy3wY
SvW3Vs8jAnIBRxT5ZpqD51vgyQSWMoQpuAM4c+OkBBjA8QxjxUPO23Y3QQeQGpfvHcBcbH41vhiB
TaCsYOUaxE/pIps9Wb9rtqZLiUn8eqRzftBa5VFykbc4OnSgfHcz4QNMbHHTf61/c42Hzi3Em7vL
Von3CYlbnxery7F8W08clPnhJvMV5eqmvwlfKc6LeH8CO2yw7kcoAAA=

----tactical_witness.log
H4sIAAAAAAAAA81YyU4cMRC95yusOVck1+Jtjki55UQScYg4RIIIpASiJOIQxL+n7PbQ7pnpZWAg
gQO0l2q73vOr5z599+HT+4/mfnV9sVobDB7M6vvt3aU+rJAMRmPz70qbv17e5Naz9Rl5oAjMwALs
gD2wPiYQBCEQBhEQBxJA4voEgUCbwEOEBGgBGVAAHWAETEAhR7+6/Xn95/bml77i8/3qSv9Ybb24
/Pb7S/3/x13uO38A0/Xj3v6VOCO2rrofTM3gt9iPpmiI+j1SMNw8svYGg/pIKEEie4lNUH6JoHK8
oNqOyZA8ZuP84c3pFOA6mF8CcOoxJz4Q8LxxXVjemmAStlL2JXmpZb9edyyrWV4cGoaOE4afE0bb
9tNZjhg1D3GG7ARLErcsMWGMI6lwRNkRNgSxDUF8YceGG6FjR0cNDxheSA685mJSDkYGw/A8zCI6
MTcn3Bp2zellw1IxicJOnC+nOBm2pTm6mBKLSzSP+nZsVYZmIew3yoA2cBCM1NEiDhZIKYv9NnU4
h8oy4wOxLsjP02Pr9YcTZEs+dgjCOE+QVjj3JmA/bw6YNsKg0WwHFeYm216ltw6T6EJBX+utMihj
4mOI3jtELh1KLd6MTkmbPYUQ/Dwn/9FqRnj6yqvZU+xSy9OmMvY8PVmfKddIQNlaK11H0scal7KE
VfHCwk1XZMsCuUXiNSjqKgCdYEeO0du4gJhTc8ZsDvbCUudkZXA5A7nRsWbVJqSS/4n4Y47nWPHH
6trOlCqWQwHjKmCUJKlgpY4gnNmVNQw5OOutJx7RsQE/tsIP+fEoZYUix+XHAcWtNYHzzmXoGEWM
bnFhcZuYm5GgfAaXepTFoXJvMjJhX2ngS+KYe6Uu9cXDWmAqsJUKlA1sAmfXJwyuuZj4AhkWtyod
3EcFzilL3VLg2sE7Zm0GuIm5O+mdAW55KH10KscLcWuGPgW2wYXSb0wk/oe4xTk3OVB5ylWwVzc0
+Tqe659zXeWjId+z4dwxcFmUQymbkZMEN+YmX+fNOzzwEZZ8bgjl3llcY7liFpHNFjFUkXXVHXI8
7t1h7/EYuzsMD8A82svm5qMVtaRNntKBb92y/zq5jdVXSU7RSjZSaHcuBHNYydiZHYEq1A8BWPx8
gevVsWqTJMOscJPhnKSwSRJhSpaYnP7QglP73LhjoD4tbvXWw69G9ZZHNgWsY2jzgQBZnXk9qX8B
CB5LlhoUAAA=

----tactical_stress.log
H4sIAAAAAAAAA7VZyW4cNxC9+yuIOdMGi6wm2XOUYSCAc7IT6BAEwUBSAgWyxpGUXAz/e7h1N6vJ
8Qy7W1oAqbW9V8urV6VPHz7/+vMv7Nvu/na3Z6AEZ7u/no7/fnWf7W6fjl937sE/7pNvu78Pz8/h
gz/vHv1Xr/fX0nBpuZJcKa6Qq56j4ogcO46ao+FoOfb7K+CKG95zEBwUB+TQcdAcLIeey44r7f/M
l+N/d/4XW4eDCf/qnz6/HF7ub9xzD+3L4eXu6f7w8Mft3cPLwcP5zT2e3n7/7n/i5vC4AqhNQOVZ
oIaBXAx0QBq/w//YOwBBXuD7m080P7a/PD9X++uJsObKBtqCI3CUA2H3DRwDV0W5ApeSS0IXNUOo
8H0LSzNzEqIMyXGZsY0Qe4a4HGItJ/JcSqApJakSISvGzhOfEqMCa1+J2tWir0QY2LswmIE9unrM
qSvN1ObZ8QG2FKreBK00TNZ65xRa/5y+u2zNc6EaU9ENhEzgFNnokRBGSjJUXaTRk4gLJrvN+0GE
cI+BbgZlmGoJ7PkOkF1R8y5gTWOic23KU+WP/GKzpxIKYjRpLwwFNDa7cjWU83TKC3bT4C8FKjOs
sdJJQqRist80IVr25GWens62ZUf6yUZIj80+Noabk2Z/ZU6yFkGOVaBPFBk6JsXW03wR4tx4mGGA
1BC7yjJNiAthKnOmgKQMi5YSDS3ltUtTSTZDgUba0tMesxTzIwNbQ8TCMrWp1UrIkAhr6p4mZKiY
qnXNVt6qmOOqzVm54ovVlsI+WqlQXK6mFFErtAxrgV43nE1W8fY8BsnUCsWsxNRSb6TmMZVNIXWt
OWvjZNOTQd9fYVwiRumxQ+noefU4qm0tfD7aHp4ICGcjoR2eQqaWa2KRCHini9ADNgyByM7boWhL
bTB3KvQrxHrCpJkfsXAbm5vOiMVXt2nCIpmsJX15fQtLRNvqeZStyoN8c3x8eTo+nN2Y+2JijUvP
iaU0trXJV9NyjRazOSaBSd1aZRDffrRHvwL8ZB+oweuZrK1yiyeAKGdu35S+JAL56mZqO6uZmfWe
Gqa0EF2ytq7sopNQ4+pGrh4XQz1xBFjeZPO0YHNTeZB6YDsu1DC4jjElMmypZuA4WMFUfZJUn23b
Ty/yrZfj1KFbZjiHRiGix7Yd6dBRm1QMFm2aJa8Pg3Osxa449VRlI4pGl0KRu/jZDag4LZxYy1dt
HGs5FPviTLnn6rfutFgqnW3OGvLk5GfCEVkmirwTUeAjy3I77GLhvvZ5dwlYmhJMBxXaXm4RlDW1
W5oHja0TZ1Lvnl7dxmobqclcxkXNH/h7BhFzw3BblZsQ6wx0pTmWIgamaqZmhcmjiiew3M2hrXvi
aXE6T8BwSMqLU/sr0nTMy28p9bPE69x3yzNKfhFdhLOv3xRW3Lvwx/cuUG1dlR/6fHI03eeIZgz2
VefmNRvIPg7UOEDr9ajhLHke7WBxqLjlTUXRsuVYi0y9dc1ELwICbCmBujlZ0TPl6g6D3Z4nqEvH
YqoagAyWX5NOJOUyVP00XQpYdtP/H7rwQ6ldXduO44nZzJ/ObnhYDlPq0HJzE5013R5YLQ2rTvZt
aCdHOd9CK2hBMFi+llX7Y/YfXuHE7P1PH95//MxQvPkfLfhjg40fAAA=

----tactical_fragility.log
H4sIAAAAAAAAA8WbTW8bNxCG7/0VhM5FwJnhZ++99ZSmZ0FJZEBAIxm2UhQI8t9D1bG15O4Od8ar
mjQIe70Q+HjIdz5Iv//9z7/++GC+bQ6fN7+ZSL+azeP934dz+WFzftgdjpvy5Mvpn/3lAXiD1vzX
L4/v9rvz14f9Y/nVt82X3b/bj7vP27uH3afz4XQsD+27jMlHcM9juHzWfnccv4hokZLN/nm8vHk4
bh93d/vtp9PX42VCUB6e7u9Px/3xvC2Tu68/I/rv3395L+FBE0U0EKo2SwMp+nUAgmcBHBnKEgRX
I0TGIA2tgicBiom8Nc6JjDKPoLHB5Jxj5reFNSCas5+fc6x2QdIQUNWclCYagHUMQKpd0J0/dqyB
BpIIwFYd5o2TCdKga+hC06R0SOWNddaafPrwzo7mC4GfMEVDKJkwxrrPq6xL5NO1ayRqQnJ7QEWe
ZJrbmnweyCO6gpTj07iSEwRneSBryEuAKNSdkTPrw3DHrGWiHlEWOhHH7HlfCZJbiQAcTxCME6nw
4l2DUHcNT92SnC4aJ9IEmsehxl3cgqejCGL/P48D0dthQwVOvWAnHOgCHJkevC0OJD6kLGpNJOFh
XE6Vzvg4yYOd+Kb+CBDzXIJ+UYDzxjwx8MvNGVgpoiGbQkxlyeUUIJPGfyYXwNN1lNLcKqUk62zM
6F/GW7BB6PhV6cqbNxVQyNbFYqanUYPT3Ug9HKkbYnBsPReVG2qAxjy9nSTOfJauPvTBgb2OGrx6
7fkJHe/hZYMiHbezPFahcxOpT+6Uy4RagGRjeBnn81CyISCVZPTnqLJGLw/twWHJ62R1gqWLberF
16epGbtpqggnNW1+rYVEMQxGhbWG6+IykphPXClsw655bYjBw6BrqiITCVKnSoVFDEQxd+stZnlc
XbP+n3jEQeryqhUBYC5O1idnsWTkGh5X93FK0VFCupVncpAyDbrK8UpxgrBEulgrHNRtFZhUK8P+
8fwqYWi2B5NcoE0xX0dNMTs0TlEKF4VllKaawGS2Lg5LdSoX3GMDiBzciscOJSirmiZPT/WOnQhf
Ozg3i16nXNnqcMjCkTMkOjld7K7IDs+LbNaEF7FZ9VI6sYYsLokj+BTJvoyqA7ERjmNFQ+yslouG
H/ts8flk1VHIloopRWI/H9ZOBSBrw4BnN1USxkyMZaCZi4Km/YMIacS+CpvGZCB1n2KLPFt7vDA+
tiR2SyVh6u7rxghEU7tfJVjnYbwBkZS/LUtI6zrdxUUK76wjyuity2RVgXk3QuLhnNBQgpQqxoCD
UWMpqsuxYzbLsVEQ1iuYQ9pc95WOnfn5F6kjUXVs8S4iD2n4pTFOvzrm+FhWVvmDtuYwL+XOJgiE
wZMNgKjZVW0CJ4WTZr/Pt+GmgVJ9R1BzENDeMhzHRJndSmTwNhqIlGOw11FTemkqL34sgjyd88bJ
3BWTalSZhl/rkqZj5y89c2LuCjRBnipVquOgsTU6NNKbKQxNE4FrwoUuDVg2FEIrrMIiU4PAFKv+
BjzZgChMhcaLMzrXVvBvkS7xMictQQiPz3pHGLLZis9mF5cUIIe6a9ZZz4XGTngQbhKXQnJVV5X6
e7WgDhoJb3O0f0rGbvV/CGjUuwuX1q3iMYEPYqLsSxAXn75RxQZNE+KILxm2F+XmI4XXn2NMZOVs
ZetSDBIJxuIoDnJMFq+jRrl7V1V4tqKEsmRpcWl8jfB7Ip/4Aet+IaRWNAAA


```
