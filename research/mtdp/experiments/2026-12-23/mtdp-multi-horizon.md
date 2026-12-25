# MTDP — labels de regret multi-horizon sur les coups légaux de Jass
25 décembre 2026. **Pilote indépendant : 654 valeurs de coups à profondeur égale, toutes identiques à la recherche prudente sans coupures TT ; 33,5 % de nœuds économisés.** Les poids CURRICULUM n'ont pas changé.

## Protocole
RC2 corrigé PR1098, driver_tt_cert documenté dans mtdp-tt-exact-depth.md. Seed 20270107, 24 ouvertures distinctes (8 par phase, tirage avant analyse, exclusions des 120 + 36 + 12 ouvertures utilisées pour les probes précédents) issues de parties RC2-Scan. Chaque coup légal est évalué en rejouant l'historique exact et en recherchant le successeur séparément à profondeur 3, 5 et 7, soit les horizons racine 4, 6, 8. Q = moins le score côté successeur. Trois branches, 0 (TT >=), 20 (TT =), 6 (sans cutoff TT, tri conservé) ; heuristiques sélectives désactivées comme dans le rapport précédent, quiescence originale. Aucun score terminal, hors bande |score|<29000, recherche incomplète ou arrêt non normal imputé. Exclusion de la racine entière si une branche est invalide pour maintenir le même ensemble de coups. Un thread par processus, TT16 MiB, AMD EPYC 7763. Quatre processus indépendants sur cœurs 2–5 ; CPU par processus, pas de mesure robuste de latence. Il s'agit de labels relatifs au modèle prudent, pas de valeurs théoriques du jeu ni de cibles Scan.

## Résultat
24 racines, 242 coups, 2178 recherches tentées (242×9). 22 positions complètes retenues, 218 coups, 6 finales, 8 milieux, 8 débuts. Deux positions exclues (terminal/mate/profondeur non atteinte). 1962 recherches retenues.
| Variante | Valeurs égales au modèle sans coupures | Nœuds | CPU ms |
|---|---:|---:|---:|
| TT profondeur >= | 654/654 | 7734817 | 2059,213 |
| TT profondeur = | 654/654 | 7754759 | 2043,978 |
| Sans coupures TT | 654/654 | 11662477 | 2912,284 |

Égalité de profondeur : −33,51 % de nœuds vs sans cutoff TT, +0,26 % vs >=. CPU indicatif −29,82 % vs sans cutoff TT. **Dans ce lot, le TT >= est également exact** ; aucune supériorité empirique du garde en précision ici, ce qui ne contredit pas les divergences antérieures. Le garde est une précaution pour les labels, non une optimisation du champion.

## Regret aux différents horizons
r_h(a)=max_b Q_h(b)−Q_h(a). Seuil ε en unités d'évaluation natives (100 points = un pion d'évaluation, pas une probabilité).
| ε | Coups sous-optimaux à H=8 | Sous-optimaux aux 3 horizons | Sous-optimaux à H mais pas aux 3 | Bons à H4 puis mauvais à H8 | Mauvais à H4 puis bons à H8 | Racines avec au moins un coup commun ε-optimal aux 3 horizons |
|---:|---:|---:|---:|---:|---:|---:|
|0|190|174|16|13|19|8/22|
|10|157|134|23|20|29|17/22|
|25|121|102|19|17|24|21/22|

À seuil 10, 29 coups sur 218 deviennent acceptables à H8 alors qu'ils ne l'étaient pas à H4 ; 20 font l'inverse. Cela justifie de distinguer difficulté persistante et erreur provisoire. Ne pas traiter le score peu profond comme une vérité. À égalité des meilleurs à H4/H6, regret final moyen (choix uniforme parmi ex-aequo) : 10 / 9,23 points, 13 / 9 racines non nulles ; maximum 58 / 147. Le H8 reste une référence imparfaite.

Prochain test : corpus de nouvelles trajectoires légales indépendantes (au-delà des 200 ouvertures du tournoi), profondeur 8–10 et validation croisée, comparer un échantillonnage adaptatif du regret avec un calcul fixe de tous les coups (stabilité et coût). Pour un entraînement réel, isoler les ouvertures de train/validation et réserver les poids/production inchangés jusqu'au self-play sur PC.

## Code de reproduction

```python
import sys,json,random,importlib.util,os
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'legal_hint'))
import run as old
spec=importlib.util.spec_from_file_location('ablation',P.parent.parent/'loss300'/'ablation'/'run.py')
ab=importlib.util.module_from_spec(spec);spec.loader.exec_module(ab);old.ab=ab
old.P=P.parent/'legal_hint'
prev,gs,oo=old.load()
used={r['id'] for r in prev}|{r['id'] for r in json.loads((P.parent/'selection.json').read_text())}|{r['id'] for r in json.loads((P.parent/'tt_cert'/'holdout_selection.json').read_text())}
idx=[]
for tag in ('losses','controls'):
 for f in sorted((P.parent.parent/'loss300').glob(tag+'_*.jsonl')):
  for l in f.open():
   g=json.loads(l)
   for r in g['rows']:
    if r['status'] in ('agree','compared') and r['played'].split()[2]=='0' and abs(r['root']['score'])<90:
     idx.append(dict(id=g['id'],white=g['white'],ply=r['ply'],fen=r['fen'],outcome=tag,phase=old.phase(r['fen'])))
rng=random.Random(20270107);rng.shuffle(idx)
cs=[]
for ph in range(3):
 n=0
 for r in idx:
  if r['phase']!=ph or r['id'] in used:continue
  cs.append(r);used.add(r['id']);n+=1
  if n==8:break
 print('phase',ph,n,flush=True)
rng.shuffle(cs)
(P/'selection.json').write_text(json.dumps(cs,sort_keys=True))
old.P=P
def worker(core,rows):
 j=old.Driver(core,'driver_tt_cert','labels')
 try:
  with (P/f'labels_{core}.jsonl').open('w',buffering=1) as out:
   for r in rows:
    def prep():old.prepare(j,r,gs[r['id'],r['white']],oo[r['id']])
    prep();moves=j.send('LEGAL').split(' ; ')[1:]
    table=[]
    for move in moves:
     entry={'move':move,'arms':{}}
     for d in (4,6,8):
      for mode in (0,20,6):
       prep();s=j.send('MOVE '+move)
       # A terminal or forced-only position requires special horizon semantics:
       # skip instead of inventing scores. Root search may stop early.
       if s.split()[3]!='-':
        entry['arms'][f'{d}:{mode}']={'terminal':s}
        continue
       v=j.send(f'HINT {d-1} {mode}').split()
       assert v[0]=='BEST'
       entry['arms'][f'{d}:{mode}']=v
     table.append(entry)
    out.write(json.dumps(dict(r,moves=table))+'\n');out.flush();os.fsync(out.fileno())
    print('done',core,r['id'],len(moves),flush=True)
 finally:j.close()
with ThreadPoolExecutor(4) as ex:
 fs=[ex.submit(worker,c,cs[i::4]) for i,c in enumerate([2,3,4,5])]
 for f in fs:f.result()
print('COMPLETE',flush=True)

```

```python
import json,glob,numpy as np,collections
rows=[json.loads(l) for f in glob.glob('labels_*.jsonl') for l in open(f)]
print('roots',len(rows),'actions',sum(len(r['moves']) for r in rows))
# All nine searches for every legal move must be complete, numeric nonmate; no imputations.
def valid(a,d):return isinstance(a,list) and int(a[7])==d-1 and abs(int(a[8]))<29000 and a[11]=='0'
ok=[]; reasons=collections.Counter()
for r in rows:
 if len(r['moves'])<2:reasons['forced root']+=1;continue
 if any(not valid(m['arms'][f'{d}:{mode}'],d) for m in r['moves'] for d in (4,6,8) for mode in (0,20,6)):reasons['terminal/mate/unfinished child']+=1;continue
 q={mode:np.array([[-int(m['arms'][f'{d}:{mode}'][8]) for m in r['moves']] for d in (4,6,8)]) for mode in (0,20,6)}
 cost={mode:sum(int(m['arms'][f'{d}:{mode}'][6]) for m in r['moves'] for d in (4,6,8)) for mode in (0,20,6)}
 cpu={mode:sum(float(m['arms'][f'{d}:{mode}'][10]) for m in r['moves'] for d in (4,6,8)) for mode in (0,20,6)}
 ok.append((r,q,cost,cpu))
print('complete roots',len(ok),'excluded',reasons,'phases',collections.Counter(r['phase'] for r,*_ in ok),'actions',sum(len(r['moves']) for r,*_ in ok))
for mode in (0,20,6):
 print('MODE',mode,'nodes',sum(c[mode] for r,q,c,t in ok),'cpu',round(sum(t[mode] for r,q,c,t in ok),3))
 for i,d in enumerate((4,6,8)):
  diff=np.concatenate([q[mode][i]-q[6][i] for r,q,c,t in ok])
  print(d,'scores equal',sum(diff==0),'of',len(diff),'max abs',max(abs(diff)), 'root best sets equal',sum(np.array_equal(q[mode][i]==q[mode][i].max(),q[6][i]==q[6][i].max()) for r,q,c,t in ok))
for t in (0,10,25):
 co=collections.Counter();agg=[]
 for r,q,c,_ in ok:
  a=q[6];reg=a.max(axis=1,keepdims=True)-a
  co['bad_final']+=sum(reg[-1]>t)
  co['bad_all']+=sum((reg>t).all(axis=0))
  co['bad_final_not_all']+=sum((reg[-1]>t)&~(reg>t).all(axis=0))
  co['good_4_bad_8']+=sum((reg[0]<=t)&(reg[-1]>t))
  co['bad_4_good_8']+=sum((reg[0]>t)&(reg[-1]<=t))
  co['same_optimal_all']+=int((reg<=t).all(axis=0).any())
 print('threshold',t,dict(co))
for i,d in enumerate((4,6)):
 final_regrets=[]
 for r,q,c,t in ok:
  a=q[6];ids=np.flatnonzero(a[i]==a[i].max());final_regrets.append(float(np.mean(a[-1].max()-a[-1,ids])))
 print('shallow best',d,'mean final regret',np.mean(final_regrets),'roots nonzero',sum(x>0 for x in final_regrets),'max',max(final_regrets))
for r,q,c,t in ok:
 if not np.array_equal(q[20],q[6]):print('DIVERGENCE',r['id'],r['phase'],'deltas',q[20]-q[6])

```

Données brutes : [mtdp-multi-horizon-raw.json](mtdp-multi-horizon-raw.json). Positions exclues : id 113 et 26 (mate).
