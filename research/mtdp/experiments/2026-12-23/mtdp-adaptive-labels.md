# MTDP — sélection conformale de labels de regret à horizon profond
25 décembre 2026. **Pilote : le calcul sélectif des labels H8 conserve tous les coups à regret ≤10 dans 20/20 positions inédites, avec −30,74 % de nœuds.** Gain de temps mur réel, faible (−4,79 %) sur une seule passe appariée incluant le replay ; à optimiser. Ce n'est pas une promotion ni un résultat Elo.

## Théorème
Soit r_h(a)=max_b Q_h(b)−Q_h(a), et G_H(ε)={a:r_H(a)≤ε}. On définit le score de non-conformité par position S(s)=max_{a∈G_H(ε)}r_h(a). La liste C_t(s)={a:r_h(a)≤t} contient **tous** les coups ε-optimaux à H si et seulement si S(s)≤t. Cela ne requiert pas d'approximer les scores absolus à H. À l'inférence, on ne calcule que H pour les actions de C_t. Si G_H⊆C_t alors max des scores H dans C_t = max sur l'ensemble légal (G_H contient un optimum) ; par soustraction, les regrets H calculés des actions retenues sont exacts pour le modèle choisi. Les actions omises ne reçoivent pas de score inventé : elles sont censurées ; connaître leur regret numérique demanderait une évaluation ou un certificat distinct.

Si n positions de calibration et une future sont échangeables, avec h,H,ε et règle de sélection figés avant calibration, prendre t = k-ième statistique d'ordre des S_i, k=ceil((n+1)(1−α)), +∞ si k>n. Par symétrie du rang du nouveau S parmi n+1 (avec bris des ex æquo aléatoire pour la démonstration ; le seuil inclusif est conservateur), Pr[S_new≤t]≥k/(n+1)≥1−α. Garantie marginale par position sur l'ensemble calibration+nouveau, ni garantie conditionnelle au seuil réalisé, ni par phase, ni sous changement de distribution, ni preuve de force Elo. Éviter la sélection post hoc de h sur test ; si h adapté, calibrer à nouveau une règle figée ou contrôler simultanément les deux horizons. Quand un score shallow est invalide, garder tous les coups. Si shallow valide mais H non numérique/incomplet, utiliser S=∞ à la calibration, ne pas prétendre avoir calculé le label. Le test doit compter le cas comme non vérifié, pas succès. Ici aucun cas invalide.

## Protocole gelé
40 nouvelles trajectoires légales pseudo-aléatoires indépendantes (seed de tirage 20270108, une trajectoire par seed, longueur tirée 12..68 demi-coups, coups uniformes, choix fondé uniquement sur légalité et état non terminal calme avec ≥2 actions, FEN racine distincte). 20 calibration puis 20 test ; ne pas confondre avec parties de compétition. Toutes les actions légales, historique intégral rejoué, moteur Jass RC2 corrigé PR1098, mêmes poids CURRICULUM, driver_tt_cert mode20 (profondeur TT égale, prudence sans élagages sélectifs : voir mtdp-tt-exact-depth.md). Scores côté racine = opposé du score côté successeur à profondeur 3/5/7. 473 coups, 1419 recherches numériques complètes, aucune imputation, cap 8M. AMD EPYC 7763. α=.10, ε=10 unités natives (0,1 pion d'évaluation). Le 19e score sur 20 donne couverture marginale au moins 19/21=90,48% sous échangeabilité ; le petit échantillon ne démontre pas à lui seul la garantie sur self-play réel. Le rejet de FEN dupliquées et le pseudo-aléatoire sont des approximations au tirage échangeable.

## Contrôle indépendant
| Variante | Seuil t (calibration seule) | Coups retenus /230 | Positions préservant tous G_H /20 | Positions avec meilleur H conservé | Nœuds incl. shallow |
|---|---:|---:|---:|---:|---:|
| H8 complet | - |230|20|20|13 508 846|
| H4 puis H8 |44|138|20|20|9 356 801|
| H6 puis H8 |24|119|19|20|10 002 672|
| H4 top3 inclusif | - |62|6|non mesuré, regret ≤10 dans 20|4 343 584|
| H6 top3 inclusif | - |64|7| non mesuré, regret ≤10 dans 20|6 402 837|

Note : pour top3 l'analyse affiche regret ≤10 dans 20, pas strictement optimum ; le nombre exact d'optima conservés n'a pas été mesuré. Les optimums exacts des seuils calibrés sont vérifiés. Top3 écarte souvent des alternatives presque optimales, particulièrement dommageable pour la perte de regret. Les seuils calibrés ne doivent pas être considérés comme certains ; 0/20 échecs de couverture H4 donne une borne binomiale unilatérale 95% de 13,9% sur le risque, si test indépendant et iid.

## Replay effectif (pas simple estimation)
Sur les 20 racines test, nouvelle recherche indépendante : H8 tous coups vs H4 complet puis H8 uniquement pour r4≤44. Cœur 4, ordre alterné, mêmes historiques, vérification des traces de chaque évaluation. Les 20 meilleures valeurs et tous les coups à regret ≤10 restent conservés. Référence 13 508 846 nœuds, sélectif 9 356 801 = −30,7357%. Temps mur total 3,3762 s → 3,2146 s = −4,786% incluant le replay et IPC. Un seul round ; incertitude sur le temps. L'overhead de replay à chaque action réduit le gain ; avant d'étendre, tester réutilisation exacte du préfixe et contrôle de temps. La stratégie ne fournit pas de regrets exacts pour les actions exclues : à réserver à un entraînement de sélection/préférence avec censure explicite, non MSE complète.

Suite : geler H4→H8 (44) pour contrôle indépendant sur corpus de parties légales moins artificiel (self-play ou matchs), étendre H8→H10 sur petit lot pré-enregistré, vérifier coût d'extraction et repli ; conserver full labels sur échantillon et comparer apprentissage censuré vs complet au futur training PC. Aucun poids ni moteur de production changé.

## Code : run.py

```python
import os,sys,json,random,subprocess
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__).resolve().parent
BASE=P.parent.parent
SRC=BASE.parent.parent/'mtdp_rc2_source'
WEIGHT=BASE.parent/'curriculum.pjtw.raw'
sys.path.insert(0,str(BASE));import match as m
class Driver(m.Jass):
 def __init__(self,core):
    self.log=open(P/f'driver-{core}.stderr','a')
    self.p=subprocess.Popen(['taskset','-c',str(core),str(SRC/'driver_tt_cert'),str(WEIGHT)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,text=True,bufsize=1);assert self.read()=='READY'
def prep(j,seed,hist):
 s=j.send(f'OPEN {seed} 0')
 for a in hist:s=j.send('MOVE '+a)
 return s
# Freeze rule, seeds, split before evaluations. IID seeds via pseudorandom independent draws;
# draw one candidate per seed and condition on a nonterminal quiet root with >=2 choices.
def selection():
 rng=random.Random(20270108);j=Driver(2);out=[]
 try:
  seen=set()
  for candidate in range(500):
   seed=rng.randrange(1,2**32);length=rng.randrange(12,69);rr=random.Random(seed)
   s=j.send(f'OPEN {seed} 0');hist=[]
   for _ in range(length):
    if s.split()[3]!='-':break
    legal=j.send('LEGAL').split(' ; ')[1:];a=rr.choice(legal);hist.append(a);s=j.send('MOVE '+a)
   if len(hist)!=length or s.split()[3]!='-' or int(s.split()[4])<2:continue
   legal=j.send('LEGAL').split(' ; ')[1:]
   if legal[0].split()[2]!='0' or s.split()[6] in seen:continue
   seen.add(s.split()[6]);out.append(dict(seed=seed,hist=hist,state=s,moves=legal,split='cal' if len(out)<20 else 'test'))
   if len(out)==40:break
 finally:j.close()
 assert len(out)==40
 (P/'selection.json').write_text(json.dumps(out))
 return out
def worker(core,rows):
 j=Driver(core)
 try:
  with (P/f'labels_{core}.jsonl').open('w',buffering=1) as out:
   for r in rows:
    a=[]
    for move in r['moves']:
     arm={}
     for d in (4,6,8):
      assert prep(j,r['seed'],r['hist'])==r['state']
      ss=j.send('MOVE '+move)
      if ss.split()[3]!='-':arm[d]={'terminal':ss};continue
      v=j.send(f'HINT {d-1} 20').split();assert v[0]=='BEST';arm[d]=v
     a.append(arm)
    out.write(json.dumps(dict(r,arms=a))+'\n');out.flush();os.fsync(out.fileno())
    print(core,r['split'],r['seed'],len(a),flush=True)
 finally:j.close()
if __name__=='__main__':
 rows=selection()
 with ThreadPoolExecutor(4) as e:
  for f in [e.submit(worker,c,rows[i::4]) for i,c in enumerate([2,3,4,5])]:f.result()
 print('COMPLETE',flush=True)

```

## Code : analyze.py

```python
import json,glob,math,collections
import numpy as np
rows=[json.loads(l) for f in glob.glob('labels_*.jsonl') for l in open(f)]
print('roots',collections.Counter(r['split'] for r in rows),'moves',sum(len(r['moves']) for r in rows))
def data(r,d):
 vals=[a[str(d)] for a in r['arms']]
 if any(not isinstance(v,list) or int(v[7])!=d-1 or int(v[11])!=0 or abs(int(v[8]))>=29000 for v in vals):return None
 return np.array([-int(v[8]) for v in vals]),np.array([int(v[6]) for v in vals])
eps=10; alpha=.1
for d in (4,6):
 cal=[];complete=collections.Counter()
 for r in rows:
  a,b=data(r,d),data(r,8)
  if a is None:continue # observable failure -> full fallback
  if b is None:score=float('inf')
  else:
   v=a[0];w=b[0];score=max((v.max()-v)[w.max()-w<=eps]);complete[r['split']]+=1
  if r['split']=='cal':cal.append(score)
 n=len(cal);k=math.ceil((n+1)*(1-alpha));tau=sorted(cal)[k-1] if k<=n else float('inf')
 print('H',d,'valid complete',complete,'cal obs',n,'k',k,'tau',tau,'cal scores',sorted(cal))
 count=collections.Counter();cost=[0,0];ref_reg=[];topk=collections.Counter();cost_top=[0,0];evaluated=[]
 # Pilot estimate on complete numeric test roots. Compare cost to H8 alone, extra full H6 incurred.
 for r in rows:
  if r['split']!='test':continue
  a,b=data(r,d),data(r,8)
  if a is None:count['shallow fallback']+=1;continue
  v,c=a;keep=(v.max()-v)<=tau
  if b is None:
   count['deep invalid']+=1
   if not keep.all():count['invalid and selective']+=1
   continue
  w,z=b
  count['roots']+=1;count['actions']+=len(v);count['kept']+=sum(keep);count['full']+=int(keep.all())
  good=w.max()-w<=eps
  count['bad coverage']+=int(not keep[good].all())
  regret=int(w.max()-max(w[keep]));ref_reg.append(regret)
  count['best missed']+=int(regret>0)
  count['eps failure']+=int(regret>eps)
  cost[0]+=sum(z);cost[1]+=sum(c)+sum(z[keep])
  # Fixed top-3 baseline, tie-inclusive. Not optimized on test.
  cutoff=sorted(v,reverse=True)[min(3,len(v))-1];keep3=v>=cutoff
  topk['kept']+=sum(keep3);topk['bad coverage']+=int(not keep3[good].all());topk['eps failure']+=int(w.max()-max(w[keep3])>eps)
  cost_top[0]+=sum(z);cost_top[1]+=sum(c)+sum(z[keep3])
  evaluated.append((r['seed'],len(v),int(sum(keep)),regret, int(max((v.max()-v)[good]))))
 print('counts',count,'nodes',cost,'savings',1-cost[1]/cost[0] if cost[0] else None,'max regret',max(ref_reg,default=None),'mean',np.mean(ref_reg) if ref_reg else None)
 print('top3',topk,'cost',cost_top,'savings',1-cost_top[1]/cost_top[0] if cost_top[0] else None)
 print('details',evaluated)

```

## Code : replay.py

```python
import json,sys,time,os,glob
from pathlib import Path
from run import Driver,prep
P=Path(__file__).resolve().parent
r=[json.loads(l) for f in glob.glob(str(P/'labels_*.jsonl')) for l in open(f)]
rows=sorted([x for x in r if x['split']=='test'],key=lambda x:x['seed'])
j=Driver(4);tau=44
try:
 with (P/'replay.jsonl').open('w',buffering=1) as out:
  for i,s in enumerate(rows):
   results={}
   for stage in ([False,True] if i%2==0 else [True,False]):
    start=time.monotonic();nodes=0;selected=list(range(len(s['moves'])));sh=[]
    def ev(k,d):
     global nodes
     assert prep(j,s['seed'],s['hist'])==s['state']
     st=j.send('MOVE '+s['moves'][k]);assert st.split()[3]=='-'
     a=j.send(f'HINT {d-1} 20').split();assert int(a[7])==d-1 and a[11]=='0' and abs(int(a[8]))<29000
     assert a[:9]==s['arms'][k][str(d)][:9],(s['seed'],k,d,a)
     nodes+=int(a[6]);return -int(a[8])
    if stage:
     sh=[ev(k,4) for k in selected];selected=[k for k in selected if max(sh)-sh[k]<=tau]
    q={k:ev(k,8) for k in selected}
    results[str(stage)]={'nodes':nodes,'elapsed':time.monotonic()-start,'q':q,'selected':selected}
   assert max(results['True']['q'].values())==max(results['False']['q'].values())
   epsset={k for k,v in results['False']['q'].items() if max(results['False']['q'].values())-v<=10}
   assert epsset<=set(results['True']['selected'])
   out.write(json.dumps({'seed':s['seed'],'results':results})+'\n')
finally:j.close()

```

Données brutes : [mtdp-adaptive-labels-raw.json](mtdp-adaptive-labels-raw.json).
