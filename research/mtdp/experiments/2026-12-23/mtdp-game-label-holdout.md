# MTDP — vérification sur 56 ouvertures de parties et perte tronquée exacte
25 décembre 2026, 21h03. Le prototype d'instantané confirme son exactitude sur **1199 recherches enfants inédites** (mêmes coups, scores, nœuds, profondeur et arrêt) et plusieurs phases/captures. La sélection des labels à seuil44 n'est **pas universellement sûre** : deux échecs de couverture en finale, dont un optimum manqué avec regret 57. En début et milieu, les 40 racines numériques ont conservé l'optimum. Nouveau résultat mathématique : si on choisit la perte de regret tronquée, les 448 labels sur ces 40 racines peuvent être reproduits exactement, même pour les actions non évaluées profondément.

## Théorème de la perte de regret tronquée
ε>0, Q(a) valeur profonde, M=max_a Q(a), r(a)=M−Q(a). Pour une liste non vide C, calculer uniquement les Q(a) des actions retenues, M_C=max_C Q. Définir la cible
- a∈C : c_C(a)=min(ε,M_C−Q(a)) ;
- a∉C : c_C(a)=ε (coût saturé, **pas** estimation d'un score/régret absolu).
Alors c_C(a)=min(ε,r(a)) pour **toutes** les actions si et seulement si C contient toutes celles de regret strictement inférieur à ε. Preuve : si cette inclusion tient, C contient au moins un optimum (r=0), donc M_C=M, et chaque action absente a r≥ε, d'où les deux égalités. Réciproquement, une action omise avec r<ε a c_C=ε≠r, impossible. Les coups avec regret exactement ε peuvent donc être omis, contrairement à la garantie de couverture inclusive précédente. Cela conserve toute espérance de perte tronquée (et gradient pour politique différentiable à cibles fixes), mais **pas** la classification de tous les coups ε-optimaux inclusifs, ni les regrets non tronqués, ni la gravité des erreurs au-delà de ε. Mélanger avec labels complets lors du futur entraînement. Pour une couverture conformale, remplacer le score S par max{r_h(a):r_H(a)<ε}; seuil choisi sur calibration indépendante, même preuve de rang. Sans cette couverture le label est approximatif, risque à mesurer ; si optimum omis, même les labels retenus peuvent différer.

## Protocole
Jass RC2 corrigé PR1098, CURRICULUM, driver_tt_cert et driver_label_snapshot, mode20, 1 thread, cap 8M, TT16 MiB froide pour chaque recherche. Pool de parties gate24 (tournoi terminé ; pas de nouvelles parties), 100 ouvertures; exclusion des états/seeds de la compétition RC2–Scan 200 ouvertures et trajectoires du pilote. Seed20270109, une racine/ ouverture, 10 calmes par phase (≤12,13–24,>24 pièces), 6 prises avec ≥2 actions légales. Choix sans score, historique rejoué depuis ouverture, numérotation complète des coups avec captures. 36 racines, 342 coups, H4/H8, H10 deux racines calmes par phase préfixées. Comparer snapshot et replay pour chaque enfant, sans contamination de TT. Aucun résultat de force ni training.

## Résultats lot 1
749/749 recherches concordantes, toutes recherches complètes, 5 racines finales exclues de la comparaison numérique car au moins un score mate-band (|score|≥29000). Pas d'imputation. H4→H8 seuil44 gelé (calibré sur trajectoires aléatoires), ε10 :
| Groupe | Racines numériques/total | Toutes alternatives r≤10 | Optimum conservé | Nœuds H8 | Nœuds H4 puis sélection H8 |
|---|---:|---:|---:|---:|---:|
| Finales |5/10|3|4|1 615 954|714 788|
| Milieu |10/10|10|10|1 811 838|1 503 647|
| Début |10/10|10|10|6 386 729|5 651 203|
| Captures |6/6|6|6|172 428|149 188|
| Total numérique |31/36|29|30|9 986 949|8 018 826|

Finale id68 : B:W25,27,28,31,37:B4,11,12,17,18,29,K48, le seuil nécessaire est77 et regret final de la meilleure action retenue 57. Id58 : seuil47, optimum conservé mais une alternative r≤10 omise. Ne pas promouvoir le seuil universel. L'échangeabilité entre trajectoires aléatoires et véritables parties n'a pas été établie. H10 exploratoire, 5/6 racines numériques : H4→H10 seuil44 préserve tous G_10 sur 5/5, −12,78 % nœuds; H8→H10 même seuil +5,73 % coût, donc pas de gain. Pas de calibration H10.

## Lot 2 indépendant après gate
Règle prédéfinie avant lot2 : utiliser la sélection uniquement pour positions calmes à >12 pièces; final/capture ou shallow invalide => calcul complet. Seed20270110, 20 autres ouvertures gate24 (10 début et 10 milieu), exclus les 36 du lot1. 225 actions, 450/450 traces d'instantané exactes. Seuil44 non modifié. 19/20 racines couvrent tous r≤10 ; 20/20 couvrent optimum; l'alternative omise id49 a précisément r=10. **Les 225/225 cibles tronquées sont exactes** d'après le théorème. Sur les 20 premières racines non-finales calmes également 223/223 cibles tronquées identiques ; au total 448/448, 40/40 racines, sans revendiquer garantie sur distribution générale. Les deux erreurs en finale du lot1 produisent 3 cibles tronquées inexactes sur 57, maximum 10. Les captures n'ont pas assez de support pour intégrer le gate.

Replay effectif du lot2 (instantané dans les deux bras, 3 rounds appariés cœur4, ordre alterné, AMD EPYC 7763) : 23 825 985 → 19 441 878 nœuds (−18,40 %); temps mur 5,873→5,830 s (−0,73 %, rounds −0,27/−0,27/−1,62%). Aucun gain temps robuste, effacement TT pour chaque évaluation peu profonde coûte cher. À ce stade, le gate et la perte tronquée sont des candidats d'apprentissage; la mesure réelle de temps est insuffisante, ne pas promouvoir. Les 40 racines non-finales cumulent −15,52 % de nœuds (estimation, pas un unique benchmark wall).

Suite : effacement logique de TT via epoch séparé de l'âge de remplacement, avec retour arrière à effacement matériel au débordement (entrée d'autre époque doit être ignorée en lecture ET considérée vide au store; tester collision, rollover, égalité des traces). Comparaison factorielle même architecture et sur nouveau lot. Mettre la perte tronquée en variante du training sans démarrer l'entraînement massif ni remplacer les labels complets.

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
 def __init__(self,core,kind):
    self.log=open(P/f'driver-{core}-{kind}.stderr','a')
    self.p=subprocess.Popen(['taskset','-c',str(core),str(SRC/kind),str(WEIGHT)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,text=True,bufsize=1);assert self.read()=='READY'
def prep(j,r):
 s=j.send(f'OPEN {r["seed"]} {r["open_plies"]}');assert s==r['open_state']
 for mv in r['hist']:s=j.send('MOVE '+mv)
 assert s==r['state']
 return s
def phase(s):
 fen=s.split()[6];n=sum(len([x for x in t[1:].split(',') if x]) for t in fen.split(':')[1:])
 return 0 if n<=12 else 1 if n<=24 else 2
def selection():
 rng=random.Random(20270109)
 source=BASE/'nmp_candidates'/'gate24'
 openings=json.loads((source/'openings.json').read_text())
 orig=json.loads((BASE/'openings.json').read_text())
 random_prev=json.loads((P.parent/'adaptive_labels'/'selection.json').read_text())
 blocked_seeds={r['seed'] for r in orig+random_prev}
 blocked_fens={r['state'].split()[6] for r in orig+random_prev}
 oo={r['id']:r for r in openings if r['seed'] not in blocked_seeds and r['state'].split()[6] not in blocked_fens}
 gs={(g['id'],g['opt_white']):g for f in sorted(source.glob('games_*.jsonl')) for l in f.open() for g in [json.loads(l)]}
 ids=sorted(oo);rng.shuffle(ids)
 count=[0,0,0,0];cs=[];seen=set(blocked_fens)
 j=Driver(2,'driver_tt_cert')
 try:
  for id in ids:
   g=gs[id,rng.choice([True,False])];o=oo[id]
   s=j.send(f'OPEN {o["seed"]} {o["plies"]}');assert s==o['state']
   hist=[];candidates=[]
   for ply,mm in enumerate(g['moves']):
    if s.split()[3]!='-':break
    if ply>=4 and int(s.split()[4])>=2 and s.split()[6] not in seen:
     ph=phase(s);tact=int(mm[1].split()[2])>0;group=3 if tact else ph
     if count[group]<(6 if group==3 else 10):
      legal=j.send('LEGAL').split(' ; ')[1:];assert mm[1] in legal
      candidates.append(dict(open_id=id,white=g['opt_white'],seed=o['seed'],open_plies=o['plies'],open_state=o['state'],hist=hist[:],state=s,moves=legal,phase=ph,group=group))
    if ply>=159:break
    s=j.send('MOVE '+mm[1]);hist.append(mm[1])
   if not candidates:continue
   # random from currently least-filled strata (capture target fraction normalized)
   best=min(count[x['group']]/(6 if x['group']==3 else 10) for x in candidates)
   r=rng.choice([x for x in candidates if count[x['group']]/(6 if x['group']==3 else 10)==best])
   cs.append(r);seen.add(r['state'].split()[6]);count[r['group']]+=1
   if count==[10,10,10,6]:break
 finally:j.close()
 assert count==[10,10,10,6],count
 # two H10 per quiet phase selection before scores
 for ph in range(3):
  for r in [x for x in cs if x['group']==ph][:2]:r['h10']=True
 (P/'selection.json').write_text(json.dumps(cs))
 return cs
def worker(core,rows):
 ref=Driver(core,'driver_tt_cert');snap=Driver(core,'driver_label_snapshot')
 try:
  with (P/f'labels_{core}.jsonl').open('w',buffering=1) as out:
   for r in rows:
    prep(snap,r);assert snap.send('LEGAL').split(' ; ')[1:]==r['moves']
    arms=[]
    for mv in r['moves']:
     a={}
     for d in ([4,8,10] if r.get('h10') else [4,8]):
      prep(ref,r);s=ref.send('MOVE '+mv)
      if s.split()[3]!='-':
       a[d]={'terminal':s};continue
      v=ref.send(f'HINT {d-1} 20').split()
      w=snap.send(f'CHILD {mv} {d-1}').split()
      assert v[0]==w[0]=='BEST'
      a[d]={'ref':v,'snap':w,'same':v[:9]==w[:9] and v[11]==w[11]}
     arms.append(a)
    out.write(json.dumps(dict(r,arms=arms))+'\n');out.flush();os.fsync(out.fileno())
    print(core,r['open_id'],r['group'],len(arms),r.get('h10',False),flush=True)
 finally:ref.close();snap.close()
if __name__=='__main__':
 rows=selection()
 with ThreadPoolExecutor(4) as e:
  for f in [e.submit(worker,c,rows[i::4]) for i,c in enumerate([2,3,4,5])]:f.result()
 print('COMPLETE',flush=True)

```

## Code : analyze.py

```python
import json,glob,collections,numpy as np
rows=[json.loads(l) for f in glob.glob('labels_*.jsonl') for l in open(f)]
print('roots',collections.Counter(r['group'] for r in rows),'moves',sum(len(r['moves']) for r in rows))
allarms=[a for r in rows for move in r['arms'] for a in move.values()]
print('trace',collections.Counter('terminal' if 'terminal' in a else 'same' if a['same'] else 'diff' for a in allarms))
def parse(r,d):
 vals=[a.get(str(d)) for a in r['arms']]
 if any(v is None or 'terminal' in v or int(v['ref'][7])!=d-1 or int(v['ref'][11])!=0 or abs(int(v['ref'][8]))>=29000 for v in vals):return None
 return np.array([-int(v['ref'][8]) for v in vals]),np.array([int(v['ref'][6]) for v in vals])
for low,high in [(4,8),(4,10),(8,10)]:
 by=collections.defaultdict(collections.Counter)
 samples=[]
 for r in rows:
  if high==10 and not r.get('h10'):continue
  group=r['group'];c=by[group];c['roots']+=1
  a,b=parse(r,low),parse(r,high)
  if a is None or b is None:c['invalid']+=1;continue
  v,z=a;w,cost=b;keep=(v.max()-v)<=44;good=w.max()-w<=10
  c['valid']+=1;c['moves']+=len(v);c['kept']+=sum(keep);c['all_covered']+=int(keep[good].all())
  c['optimal']+=int(w[keep].max()==w.max());c['within10']+=int(w.max()-w[keep].max()<=10)
  c['nodes_full']+=sum(cost);c['nodes_select']+=sum(z)+sum(cost[keep]);c['max_regret']=max(c['max_regret'],int(w.max()-w[keep].max()))
  threshold=int(max((v.max()-v)[good]));samples.append((r['open_id'],group,threshold,int(w.max()-w[keep].max()),len(v),int(sum(keep))))
  if not keep[good].all():print('MISS',low,high,r['open_id'],group,'threshold',threshold,'regret',w.max()-w[keep].max(),r['state'])
 print('horizons',low,high,'rows',[(k,dict(v)) for k,v in sorted(by.items())]);print('threshold samples',samples)
 for label,groups in [('quiet',[0,1,2]),('all',[0,1,2,3])]:
  total=collections.Counter()
  for g in groups:total.update(by[g])
  if total['valid']:print(label,dict(total),'node savings',1-total['nodes_select']/total['nodes_full'])

```

## Code : clipped.py

```python
import json,glob,numpy as np,collections
from pathlib import Path
for p in (Path(__file__).parent,Path(__file__).parent.parent/'labels_game_gate'):
 rs=[json.loads(l) for f in p.glob('labels_*.jsonl') for l in f.open()]
 stats=collections.defaultdict(collections.Counter)
 for r in rs:
  a=[m.get('4') for m in r['arms']];b=[m.get('8') for m in r['arms']]
  if any(v is None or 'terminal'in v or int(v['ref'][7])!=d-1 or int(v['ref'][11]) or abs(int(v['ref'][8]))>=29000 for vals,d in [(a,4),(b,8)] for v in vals):continue
  x=np.array([-int(v['ref'][8]) for v in a]);y=np.array([-int(v['ref'][8]) for v in b])
  keep=x.max()-x<=44; exact=np.minimum(10,y.max()-y); lab=np.where(keep,np.minimum(10,y[keep].max()-y),10); err=abs(lab-exact)
  assert bool(np.all(err==0))==bool(keep[y.max()-y<10].all())
  g=r['group'];s=stats[g];s['roots']+=1;s['actions']+=len(x);s['exact_roots']+=int(np.all(err==0));s['exact_labels']+=int(sum(err==0));s['max_err']=max(s['max_err'],int(max(err)));s['sum_err']+=int(sum(err))
 print(p.name,dict(stats))

```

## Code lot2 : run.py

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
 def __init__(self,core,kind):
    self.log=open(P/f'driver-{core}-{kind}.stderr','a')
    self.p=subprocess.Popen(['taskset','-c',str(core),str(SRC/kind),str(WEIGHT)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,text=True,bufsize=1);assert self.read()=='READY'
def prep(j,r):
 s=j.send(f'OPEN {r["seed"]} {r["open_plies"]}');assert s==r['open_state']
 for mv in r['hist']:s=j.send('MOVE '+mv)
 assert s==r['state']
 return s
def phase(s):
 fen=s.split()[6];n=sum(len([x for x in t[1:].split(',') if x]) for t in fen.split(':')[1:])
 return 0 if n<=12 else 1 if n<=24 else 2
def selection():
 rng=random.Random(20270110)
 source=BASE/'nmp_candidates'/'gate24'
 openings=json.loads((source/'openings.json').read_text())
 orig=json.loads((BASE/'openings.json').read_text())
 random_prev=json.loads((P.parent/'adaptive_labels'/'selection.json').read_text())
 blocked_seeds={r['seed'] for r in orig+random_prev}
 blocked_fens={r['state'].split()[6] for r in orig+random_prev}
 oo={r['id']:r for r in openings if r['seed'] not in blocked_seeds and r['state'].split()[6] not in blocked_fens}
 gs={(g['id'],g['opt_white']):g for f in sorted(source.glob('games_*.jsonl')) for l in f.open() for g in [json.loads(l)]}
 used={r['open_id'] for r in json.loads((P.parent/'labels_game_holdout'/'selection.json').read_text())}; ids=sorted(set(oo)-used);rng.shuffle(ids)
 count=[10,0,0,6];cs=[];seen=set(blocked_fens)
 j=Driver(2,'driver_tt_cert')
 try:
  for id in ids:
   g=gs[id,rng.choice([True,False])];o=oo[id]
   s=j.send(f'OPEN {o["seed"]} {o["plies"]}');assert s==o['state']
   hist=[];candidates=[]
   for ply,mm in enumerate(g['moves']):
    if s.split()[3]!='-':break
    if ply>=4 and int(s.split()[4])>=2 and s.split()[6] not in seen:
     ph=phase(s);tact=int(mm[1].split()[2])>0;group=3 if tact else ph
     if count[group]<(6 if group==3 else 10):
      legal=j.send('LEGAL').split(' ; ')[1:];assert mm[1] in legal
      candidates.append(dict(open_id=id,white=g['opt_white'],seed=o['seed'],open_plies=o['plies'],open_state=o['state'],hist=hist[:],state=s,moves=legal,phase=ph,group=group))
    if ply>=159:break
    s=j.send('MOVE '+mm[1]);hist.append(mm[1])
   if not candidates:continue
   # random from currently least-filled strata (capture target fraction normalized)
   best=min(count[x['group']]/(6 if x['group']==3 else 10) for x in candidates)
   r=rng.choice([x for x in candidates if count[x['group']]/(6 if x['group']==3 else 10)==best])
   cs.append(r);seen.add(r['state'].split()[6]);count[r['group']]+=1
   if count==[10,10,10,6]:break
 finally:j.close()
 assert count==[10,10,10,6],count
 # two H10 per quiet phase selection before scores
 for ph in []:
  pass
 (P/'selection.json').write_text(json.dumps(cs))
 return cs
def worker(core,rows):
 ref=Driver(core,'driver_tt_cert');snap=Driver(core,'driver_label_snapshot')
 try:
  with (P/f'labels_{core}.jsonl').open('w',buffering=1) as out:
   for r in rows:
    prep(snap,r);assert snap.send('LEGAL').split(' ; ')[1:]==r['moves']
    arms=[]
    for mv in r['moves']:
     a={}
     for d in ([4,8,10] if r.get('h10') else [4,8]):
      prep(ref,r);s=ref.send('MOVE '+mv)
      if s.split()[3]!='-':
       a[d]={'terminal':s};continue
      v=ref.send(f'HINT {d-1} 20').split()
      w=snap.send(f'CHILD {mv} {d-1}').split()
      assert v[0]==w[0]=='BEST'
      a[d]={'ref':v,'snap':w,'same':v[:9]==w[:9] and v[11]==w[11]}
     arms.append(a)
    out.write(json.dumps(dict(r,arms=arms))+'\n');out.flush();os.fsync(out.fileno())
    print(core,r['open_id'],r['group'],len(arms),r.get('h10',False),flush=True)
 finally:ref.close();snap.close()
if __name__=='__main__':
 rows=selection()
 with ThreadPoolExecutor(4) as e:
  for f in [e.submit(worker,c,rows[i::4]) for i,c in enumerate([2,3,4,5])]:f.result()
 print('COMPLETE',flush=True)

```

## Code lot2 : actual.py

```python
import os,sys,json,time,glob
from pathlib import Path
from run import Driver,prep
P=Path(__file__).resolve().parent
rows=sorted([json.loads(l) for f in glob.glob(str(P/'labels_*.jsonl')) for l in open(f)],key=lambda x:x['open_id'])
j=Driver(4,'driver_label_snapshot')
try:
 with (P/'actual.jsonl').open('w',buffering=1) as out:
  for round in range(3):
   for i,r in enumerate(rows):
    results={}
    for arm in ([0,1] if (i+round)%2==0 else [1,0]):
     start=time.monotonic();prep(j,r);nodes=0
     def ev(k,d):
      global nodes
      v=j.send(f'CHILD {r["moves"][k]} {d-1}').split()
      w=r['arms'][k][str(d)]['ref']
      assert v[:9]==w[:9] and v[11]==w[11]
      nodes+=int(v[6]);return -int(v[8])
     ids=list(range(len(r['moves'])))
     if arm:
      shallow=[ev(k,4) for k in ids];ids=[k for k in ids if max(shallow)-shallow[k]<=44]
     vals={k:ev(k,8) for k in ids}
     results[arm]={'nodes':nodes,'elapsed':time.monotonic()-start,'q':vals}
    assert max(results[1]['q'].values())==max(results[0]['q'].values())
    out.write(json.dumps(dict(id=r['open_id'],round=round,results=results))+'\n')
   print('ROUND',round,flush=True)
finally:j.close()

```

Données brutes : [mtdp-game-label-holdout-raw.json](mtdp-game-label-holdout-raw.json).
