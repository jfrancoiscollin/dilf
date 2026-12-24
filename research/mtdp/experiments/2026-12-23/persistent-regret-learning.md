# MTDP — cible d’apprentissage du regret persistant

## Proposition
Pour un état et les mêmes actions légales A, des valeurs de référence Q_h(a) à des horizons h=0,…,H (non nécessairement monotones), définir r_h(a)=max_b Q_h(b)−Q_h(a)≥0. Posons P_H(a)=min_{0≤h≤H} r_h(a) et L_λ(a)=r_H(a)+λP_H(a), λ≥0. Puisque P_H≤r_H, **r_H≤L_λ≤(1+λ)r_H**. L_λ=0 si et seulement si r_H=0. Un coup qui semble mauvais à faible profondeur mais devient optimal à H ne reçoit donc aucune pénalité, et un coup qui devient mauvais tard reste pénalisé. Un mauvais coup déjà inférieur à tous les horizons reçoit un poids supplémentaire, sans confondre persistance et vérité du jeu. Pour une politique probabiliste π, prendre l'espérance : Eπ r_H≤Eπ L_λ≤(1+λ)Eπ r_H ; la perte moyenne borne directement le regret de décision à l'horizon de référence. Une constante différente ajoutée à toutes les valeurs d'un horizon ne modifie aucun regret. Cette proposition est une cible possible pour un futur entraînement, pas une preuve de gain Elo.

Si Q_h(a) appartient à [l_h(a),u_h(a)], alors r_h∈[r_h^−,r_h^+] avec r_h^−=max(0,max_{b≠a} l_h(b)−u_h(a)) et r_h^+=max(0,max_{b≠a} u_h(b)−l_h(a)). La monotonie de min et de l'addition donne L_λ∈[r_H^−+λ min_h r_h^−, r_H^++λ min_h r_h^+]. Ces bornes requièrent des intervalles valides, pas des écarts bruts entre profondeurs. 10 000 cas synthétiques, 70 275 actions, zéro violation (y compris invariance par translation des scores). Aucune garantie que r_H représente le minimax exact au-delà de cet horizon.

## Mesure sur trajectoires légales indépendantes
64 nouvelles positions tirées de trajectoires aléatoires de 16/24/32/40 demi-coups, seed20261231, 16 par groupe, au moins deux coups calmes. Aucun état du duel RC2–Scan réutilisé : le dossier verification25 a en réalité le même pool de tournoi Scan, donc non utilisé ici. Toutes les actions comparées, matériau pion1/dame3, horizons 0..3 après le coup, prises forcées jusqu'à stabilisation, pas répétitions dans le proxy. 766 actions: 248 mauvaises au dernier horizon, 151 déjà mauvaises aux quatre horizons (60,9 %), 97 non persistantes; 89 bonnes au premier horizon et mauvaises au dernier; 9 mauvais au premier deviennent optimaux au dernier (9 positions sur 64). 518 meilleures au dernier, dont 509 toujours optimales. Pour λ=1, somme regret final 370, composante persistante 232, coût total 602; perte zéro conservée pour toutes les 518 bonnes décisions. Ce corpus artificiel légal ne représente pas une distribution de self-play réel. Vérification des décisions et des états intermédiaires avec Jass.

## Anomalie de métadonnée Jass découverte durant le contrôle
Dans l'état B:W35,39,40,41,42,44,45,49,50:B1,2,4,5,7,8,9,10,11,13,14,15,18,20,21,31,K19, le coup de dame noire 19→46, capture 41 (masque 1099511627776), est émis par Jass avec promotes=1 alors qu'elle était déjà dama. Python emits 0. Premier essai arrêté à 57/64; deuxième a isolé précisément la divergence. Code RC2 376bad580bf710944ecd14780c680dfa2629c9cc, src/movegen.cpp:91, emit_chain utilise is_promotion_square sans tester que la pièce est un pion, contrairement au commentaire. position.cpp:99 conserve déjà la dame (was_king || m.promotes) : transition identique. search.cpp:1464 utilise m.promotes pour l'extension si ext_promotion, défaut false dans search_params.hpp:130; aucun gain/bug de force actuel démontré. Troisième essai normalise uniquement la métadonnée promotes des dames avant comparaison (jamais celle des pions), choisit le coup natif pour rejouer, vérifie état exact après chaque mouvement. 64/64 positions; une divergence de métadonnée signalée, aucune divergence de position/légalité normalisée. Candidate de correction et test ciblé sur branche distincte, pas de modification production. 

Rapport, scripts, SHA et trace gz/base64 :
```text
all positions 64 actions 766 {'final_good': 518, 'transient_good': 9, 'final_bad': 248, 'persistent_bad': 151, 'emergent_bad': 97, 'initial_good_final_bad': 89, 'initial_bad_final_good': 9, 'always_good': 509, 'positions_transient': 9, 'positions_persistent': 57, 'positions_emergent': 29} {'final_regret': 370, 'persistent_component': 232, 'mean_early_regret_on_final_good': 9.666666666666666, 'max_early_regret_on_final_good': 12}
16 positions 16 actions 188 {'final_good': 146, 'transient_good': 4, 'final_bad': 42, 'persistent_bad': 24, 'emergent_bad': 18, 'initial_good_final_bad': 18, 'initial_bad_final_good': 4, 'always_good': 142, 'positions_transient': 4, 'positions_persistent': 15, 'positions_emergent': 7} {'final_regret': 55, 'persistent_component': 32, 'mean_early_regret_on_final_good': 3.6666666666666665, 'max_early_regret_on_final_good': 4}
24 positions 16 actions 200 {'final_good': 131, 'transient_good': 2, 'final_bad': 69, 'persistent_bad': 49, 'emergent_bad': 20, 'initial_good_final_bad': 20, 'initial_bad_final_good': 2, 'always_good': 129, 'positions_transient': 2, 'positions_persistent': 14, 'positions_emergent': 5} {'final_regret': 91, 'persistent_component': 66, 'mean_early_regret_on_final_good': 2.0, 'max_early_regret_on_final_good': 2}
32 positions 16 actions 206 {'final_good': 112, 'transient_good': 2, 'final_bad': 94, 'persistent_bad': 44, 'emergent_bad': 50, 'initial_good_final_bad': 42, 'initial_bad_final_good': 2, 'always_good': 110, 'positions_transient': 2, 'positions_persistent': 15, 'positions_emergent': 10} {'final_regret': 150, 'persistent_component': 76, 'mean_early_regret_on_final_good': 2.0, 'max_early_regret_on_final_good': 3}
40 positions 16 actions 172 {'final_good': 129, 'transient_good': 1, 'final_bad': 43, 'persistent_bad': 34, 'emergent_bad': 9, 'initial_good_final_bad': 9, 'initial_bad_final_good': 1, 'always_good': 128, 'positions_transient': 1, 'positions_persistent': 13, 'positions_emergent': 7} {'final_regret': 74, 'persistent_component': 58, 'mean_early_regret_on_final_good': 2.0, 'max_early_regret_on_final_good': 3}
CASE_COUNT 10000 ACTION_CHECKS 70275 VIOLATIONS 0
---SHA---
e67c1868155aac0855c771f52e25f5db2ed9bce057775406d40c1e8d98227e06  persistent_regret.py
d9bf282e497c0b919415a37bd8c31f869ff528b79983f8384e520a07c3bc8c73  persistent_regret.log
02e8af8a8bc4ca9a2b88d782850e30d3351c7f5c901b99da3ae970912a361135  persistent_regret_report.py
a645187fdf10937289d20ecab88166306e97377766f094d8bb4c3ba76d492b1d  persistent_regret_proofcheck.py
---SCRIPTS---
"""Fresh legal randomized trajectories; finite material proxy, no weight training."""
from pathlib import Path
src=Path(__file__).with_name('tactical_geometry.py').read_text()
exec(src.split('# Check all actual child boards')[0]+src[src.index('@functools.lru_cache(maxsize=200000)'):src.rindex('for r,a,fen in unique_rows():')])
rng=random.Random(20261231)
used=set();e=m.Jass(4);checks=0
def canonical(text,b):
 f,t,n,p,mask=map(int,text.split());return (f,t,n,0 if b[f-1].isupper() else p,mask)
start=tuple('b' if i<20 else 'w' if i>=30 else 'e' for i in range(50))
try:
 for plies in (16,24,32,40):
  count=0
  while count<16:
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
   print('RESULT '+json.dumps({'id':checks,'plies':plies,'fen':state[6],'path':[move_str(z) for z in path],'q':q,'regrets':regrets}),flush=True)
finally:e.close()
print('CHECKS',checks,flush=True)
import json,collections
rows=[json.loads(l[7:]) for l in open('persistent_regret.log') if l.startswith('RESULT ')]
assert len(rows)==64 and len({r['fen'] for r in rows})==64
for label,rs in [('all',rows)]+[(str(n),[r for r in rows if r['plies']==n]) for n in (16,24,32,40)]:
 C=collections.Counter();sums=collections.Counter();total=0
 for r in rs:
  RR=list(r['regrets'].values());ids=[]
  for R in RR:
   total+=1
   final=R[-1];persistent=min(R)
   C['final_good']+=final==0
   C['transient_good']+=final==0 and max(R[:-1])>0
   C['final_bad']+=final>0
   C['persistent_bad']+=persistent>0
   C['emergent_bad']+=final>0 and min(R)==0
   C['initial_good_final_bad']+=R[0]==0 and final>0
   C['initial_bad_final_good']+=R[0]>0 and final==0
   C['always_good']+=max(R)==0
   sums['final_regret']+=final
   sums['persistent_component']+=persistent
   sums['mean_early_regret_on_final_good']+=sum(R[:-1])*(final==0)/3
   sums['max_early_regret_on_final_good']+=max(R[:-1])*(final==0)
  C['positions_transient']+=any(R[-1]==0 and max(R[:-1])>0 for R in RR)
  C['positions_persistent']+=any(min(R)>0 for R in RR)
  C['positions_emergent']+=any(R[-1]>0 and min(R)==0 for R in RR)
 print(label,'positions',len(rs),'actions',total,dict(C),dict(sums))
import numpy as np
rng=np.random.default_rng(20261231)
checked=0
for i in range(10000):
 q=rng.integers(-300,301,size=(int(rng.integers(2,7)),int(rng.integers(2,13))))
 low=q-rng.integers(0,101,size=q.shape)
 high=q+rng.integers(0,101,size=q.shape)
 lam=float(rng.choice([0,.25,.5,1,2]))
 R=q.max(axis=1,keepdims=True)-q
 L=R[-1]+lam*R.min(axis=0)
 assert np.all(R[-1]<=L) and np.all(L<=(1+lam)*R[-1]+1e-8)
 assert np.array_equal(L==0,R[-1]==0)
 for a in range(q.shape[1]):
  l=np.maximum(0,np.delete(low,a,axis=1).max(axis=1)-high[:,a])
  u=np.maximum(0,np.delete(high,a,axis=1).max(axis=1)-low[:,a])
  assert np.all(l<=R[:,a]) and np.all(R[:,a]<=u)
  assert l[-1]+lam*l.min()<=L[a]<=u[-1]+lam*u.min()+1e-8
  checked+=1
 shift=rng.integers(-500,501,size=(q.shape[0],1))
 assert np.array_equal((q+shift).max(axis=1,keepdims=True)-(q+shift),R)
print('CASE_COUNT',10000,'ACTION_CHECKS',checked,'VIOLATIONS',0)
---GZIP---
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
gBBTAQA=

```
