# MTDP — premier test comparatif de la fonction d'apprentissage du regret persistant

Expérience exploratoire sur **un petit modèle de décision de substitution**, pas réentraînement de CURRICULUM ni self-play de production. 128 nouvelles positions d'entraînement et 64 nouvelles positions de test, trajectoires légales aléatoires de 16/24/32/40 demi-coups, seeds distinctes 20270101 et 20270102, exclusion des 64 positions du test précédent; vérifier disjonction exacte des FEN et validation du replay natif (normaliser uniquement promotes d'une dame préexistante à cause du binaire RC2 original de diagnostic). Les labels sont les regrets de matériau (pion1/dame3) à h0..3 après le coup, prises forcées résolues, sans valeur positionnelle ni WDL de tablebase. Chaque état définit un groupe d'actions, tous les coups légaux gardés. C'est uniquement une preuve expérimentale du mécanisme sur un proxy.

Intrants identiques : représentation 200 bits position après coup orientée camp + 16 variables géométriques immédiates (matériel, avancée, connexions, isolés, centralité, mobilité et prises par camp); pas d'accès à la profondeur future. Centrage dans position et RMS calculé sur train uniquement. MLP 216→32 tanh→1, 600 mises à jour minibatch32 positions, Adam 0,003, L2 identique, 5 seeds appariées. Quatre fonctions : MSE valeur relative Q_H centrée; espérance regret final R_H (λ=0); espérance perte persistante (R_H+λ min_h R_h)/(1+λ), λ=.5 puis1. Même compute et poids initiaux, pas de test-tuning/early stopping. Le facteur constant normalise l'échelle de la perte; l'ordre des labels reste identique. Métrique primaire regret final greedy sur test, secondaire taux optimal, regret moyen probabiliste, proportion erreurs persistantes. Bootstrap conditionnel par position sur delta moyen 5 seeds. Les graines ne sont pas 5 corpus indépendants. On ne conclut ni architecture Jass ni Elo sur ce lot.

Scripts figés avant entraînement :
```python
"""Fresh legal randomized trajectories; finite material proxy, no weight training."""
from pathlib import Path
src=Path(__file__).with_name('tactical_geometry.py').read_text()
exec(src.split('# Check all actual child boards')[0]+src[src.index('@functools.lru_cache(maxsize=200000)'):src.rindex('for r,a,fen in unique_rows():')])
split=sys.argv[1];rng=random.Random(20270101 if split=='train' else 20270102)
used={parse(json.loads(l[7:])['fen']) for l in Path(__file__).with_name('persistent_regret.log').read_text().splitlines() if l.startswith('RESULT ')};e=m.Jass(4 if split=='train' else 5);checks=0
def canonical(text,b):
 f,t,n,p,mask=map(int,text.split());return (f,t,n,0 if b[f-1].isupper() else p,mask)
start=tuple('b' if i<20 else 'w' if i>=30 else 'e' for i in range(50))
try:
 for plies in (16,24,32,40):
  count=0
  while count<(32 if split=='train' else 16):
   b,s=start,'w';path=[]
   for i in range(plies):
    a=legal(b,s)
    if not a:break
    z=rng.choice(a);path.append(z);b=apply(b,z);s=opp(s)
   if len(path)!=plies or (b,s) in used:continue
   a=legal(b,s)
   if len(a)<2 or a[0][2]>0:continue
   state=e.send('OPEN 0 0').split();bb,ss=start,'w';ok=True
   for step,z in enumerate(path):
    if state[3]!='-':
     print('SKIP_TERMINAL',plies,step,state[3],flush=True);ok=False;break
    native={canonical(a,bb):a for a in e.send('LEGAL').split(' ; ')[1:]};ours={canonical(move_str(a),bb) for a in legal(bb,ss)}
    assert set(native)==ours,(plies,step,state,set(native)-ours,ours-set(native))
    actual=native[canonical(move_str(z),bb)]
    if actual!=move_str(z):print('KING_FLAG_METADATA',plies,step,actual,move_str(z),flush=True)
    state=e.send('MOVE '+actual).split();bb=apply(bb,z);ss=opp(ss)
    assert parse(state[6])==(bb,ss),(plies,step,state,bb,ss)
   if not ok or state[3]!='-':continue
   used.add((b,s));count+=1
   assert parse(state[6])==(b,s)
   assert {canonical(z,b) for z in e.send('LEGAL').split(' ; ')[1:]}=={canonical(move_str(z),b) for z in a}
   checks+=1
   # evaluate all candidate successors under common material proxy horizons 0..3 + forced captures.
   q={move_str(z):[-v(apply(b,z),opp(s),h) for h in range(4)] for z in a}
   best=[max(z[h] for z in q.values()) for h in range(4)]
   regrets={k:[best[h]-z[h] for h in range(4)] for k,z in q.items()}
   for R in regrets.values():
    loss=R[-1]+min(R)
    assert R[-1]<=loss<=2*R[-1] and (loss==0)==(R[-1]==0)
   print('RESULT '+json.dumps({'id':checks,'split':split,'plies':plies,'fen':state[6],'path':[move_str(z) for z in path],'q':q,'regrets':regrets}),flush=True)
finally:e.close()
print('CHECKS',checks,flush=True)
---TRAIN---
"""Small surrogate policy experiment, no production weights. Fixed split/budget."""
import numpy as np, json, pathlib
from pathlib import Path
src=Path(__file__).with_name('tactical_geometry.py').read_text()
exec(src.split('# Check all actual child boards')[0])
def load(f): return [json.loads(l[7:]) for l in Path(__file__).with_name(f).read_text().splitlines() if l.startswith('RESULT ')]
train=load('persistent_train_data_train.log');test=load('persistent_train_data_test.log')
assert len(train)==128 and len(test)==64 and len({r['fen'] for r in train+test})==192
# Features from the immediate successor only, side-relative board geometry and legal reply descriptors.
def features(b,own):
 # Rotate black's board to white perspective; same channels for all arms.
 bb=b if own=='w' else tuple(reversed(b))
 F=[]
 for typ in (own,own.upper(),opp(own),opp(own).upper()):
  F.extend(float(x==typ) for x in bb)
 for side in (own,opp(own)):
  occ={coords[i] for i,x in enumerate(b) if x.lower()==side}
  ps=[coords[i] for i,x in enumerate(b) if x==side];ks=[coords[i] for i,x in enumerate(b) if x==side.upper()]
  adv=sum(9-r if side=='w' else r for r,c in ps)
  links=sum((r+dr,c+dc) in occ for r,c in occ for dr,dc in D)/2
  isolated=sum(not any((r+dr,c+dc) in occ for dr,dc in D) for r,c in occ)
  center=sum(4.5-abs(c-4.5) for r,c in occ)
  mv=legal(b,side)
  F.extend([len(ps),len(ks),adv/9,links,isolated,center/4.5,len(mv)/20,(mv[0][2] if mv else 0)])
 return np.asarray(F,dtype=np.float64)
def board_arrays(rows,A):
 D=216;X=np.zeros((len(rows),A,D));R=np.zeros((len(rows),A,4));mask=np.zeros((len(rows),A),bool)
 for i,r in enumerate(rows):
  b,s=parse(r['fen']);a=legal(b,s)
  for j,z in enumerate(a):
   k=move_str(z);assert k in r['regrets']
   X[i,j]=features(apply(b,z),s);R[i,j]=r['regrets'][k];mask[i,j]=True
 return X,R,mask
A=max(len(r['regrets']) for r in train+test);X,R,M=board_arrays(train,A);Xt,Rt,Mt=board_arrays(test,A)
# Remove constant within-position components, retaining relative action effects.
def center(X,M):return (X-(X*M[...,None]).sum(1,keepdims=True)/M.sum(1)[:,None,None])*M[...,None]
X=center(X,M);Xt=center(Xt,Mt)
scale=np.sqrt((X**2).sum((0,1))/M.sum());scale=np.where(scale<.05,1,scale);X/=scale;Xt/=scale
# Train-only fixed architecture and optimization. No early stopping/test tuning.
def init(seed,D,H=32):
 rng=np.random.default_rng(seed)
 return [rng.normal(0,.1,(D,H)),np.zeros(H),rng.normal(0,.1,H)]
def fwd(x,m,W):
 h=np.tanh(x@W[0]+W[1]);z=h@W[2]
 zz=np.where(m,z,-1e9);p=np.exp(zz-zz.max(1,keepdims=True))*m;p/=p.sum(1,keepdims=True)
 return h,z,p
def run(seed,arm,lam=0):
 rng=np.random.default_rng(seed+10000);W=init(seed,X.shape[2]);vm=[np.zeros_like(w) for w in W];vv=[np.zeros_like(w) for w in W]
 for t in range(1,601):
  ids=rng.choice(len(X),32,replace=False);x,r,m=X[ids],R[ids],M[ids]
  h,z,p=fwd(x,m,W)
  if arm=='value':
   target=-r[:,:,-1];target=(target-(target*m).sum(1,keepdims=True)/m.sum(1,keepdims=True))*m
   zz=(z-(z*m).sum(1,keepdims=True)/m.sum(1,keepdims=True))*m
   dz=2*(zz-target)*m/m.sum(1,keepdims=True)/len(ids)
  else:
   cost=(r[:,:,-1]+lam*r.min(2))/(1+lam)
   dz=p*(cost-(p*cost).sum(1,keepdims=True))/len(ids)
  g2=np.einsum('nah,na->h',h,dz)
  dh=dz[...,None]*W[2]*(1-h*h)
  g0=np.einsum('nad,nah->dh',x,dh);g1=dh.sum((0,1))
  for j,g in enumerate((g0,g1,g2)):
   g=g+1e-4*W[j];vm[j]=.9*vm[j]+.1*g;vv[j]=.999*vv[j]+.001*g*g
   W[j]-=.003*(vm[j]/(1-.9**t))/(np.sqrt(vv[j]/(1-.999**t))+1e-8)
 def evaluate(x,r,m):
  h,z,p=fwd(x,m,W);idx=np.argmax(np.where(m,z,-1e9),axis=1);rr=r[np.arange(len(x)),idx];final=rr[:,-1]
  return {'greedy_regret':float(final.mean()),'optimal_rate':float(np.mean(final==0)),'expected_regret':float(np.mean((p*r[:,:,-1]).sum(1))),'persistent_bad_rate':float(np.mean(rr.min(1)>0)),'regrets':final.tolist()}
 return evaluate(X,R,M),evaluate(Xt,Rt,Mt)
arms=[('value',0),('regret',0),('regret',.5),('regret',1)]
allr=[]
for seed in range(5):
 for arm,lam in arms:
  t,e=run(seed,arm,lam);r={'seed':seed,'arm':arm,'lambda':lam,'train':t,'test':e}
  allr.append(r);print('RESULT '+json.dumps(r),flush=True)
for arm,lam in arms:
 rr=[r for r in allr if r['arm']==arm and r['lambda']==lam]
 print('SUMMARY',arm,lam, {k:float(np.mean([r['test'][k] for r in rr])) for k in ('greedy_regret','optimal_rate','expected_regret','persistent_bad_rate')})
# Primary comparisons paired across held-out positions, averages over same five seeds.
ref=np.mean([r['test']['regrets'] for r in allr if r['arm']=='regret' and r['lambda']==0],axis=0);rng=np.random.default_rng(20270103)
for lam in (.5,1):
 alt=np.mean([r['test']['regrets'] for r in allr if r['arm']=='regret' and r['lambda']==lam],axis=0);d=alt-ref
 ci=np.quantile(rng.choice(d,(20000,len(d)),replace=True).mean(1),[.025,.975])
 print('PAIRED',lam,'delta',float(d.mean()),'CI95',ci.tolist(),'favorable positions',int((d<0).sum()),'unfavorable',int((d>0).sum()))

```
