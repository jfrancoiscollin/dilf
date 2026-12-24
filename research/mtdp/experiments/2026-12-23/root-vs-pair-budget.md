# Même budget nominal : recherche racine complète contre deux évaluations ciblées

Suite de forced-q-cross-evaluator.md. Pour chaque désaccord évaluable, nouvelle Jass froide à la racine sur 2400ms nominaux, historique exact, même CPU Intel/core4/poids RC2. Comparer aux deux recherches forcées précédentes de 1200ms nominales chacune. La recherche racine considère tous les coups (9–15 dans les cas de bascule et témoins communs), tandis que les enfants fixent deux candidats connus après coup : ce dispositif ne constitue PAS une amélioration moteur prête à déployer, ni un protocole de force équitable. Aux 17 cas conjointement évaluables par Jass et Scan on rapporte :

| Groupe | Total | Racine choisit Scan800 | Racine choisit Jass800 | Autre coup | Paire forcée préfère Scan800 | Temps réel médian racine/pair |
|---|---:|---:|---:|---:|---:|---:|
| Chutes | 9 | 2 | 6 | 1 | 7 | 1843/1890 ms |
| Témoins | 8 | 0 | 6 | 2 | 5 | 1939/1933 ms |

Les 5 cas de bascule supplémentaires où la comparaison forcée préfère Scan (ids31,137,107,39,2) restent orientés vers Jass800 à la racine. Dans ces cas une inspection ciblée de deux candidats change le classement estimé selon Jass. Les budgets nominaux totaux sont égaux, les temps réels individuels diffèrent; pas de garantie que le résultat Jass forcé soit meilleur que celui de la racine; la paire a bénéficié d'un oracle partiel (choix Scan800), et un autre coup peut être meilleur. Critère MTDP à tester : sélection de candidats sans Scan ni résultat futur, pondération de budget selon regret/écart et incertitude, comparaison à budget réel/nœuds égaux, validation indépendante et Elo. Pour les deux cas de désaccord inter-évaluateur persistant, analyser motifs séparément.

## Script et traces
```
"""Fresh root 2400ms vs total 2x1200ms forced-child, identical history;
exploratory only, root has all legal moves, child pair is restricted.
"""
import json,pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scan_bench'))
import match as m
root=m.P
pool={o['id']:o for o in json.loads((root/'openings.json').read_text())}
games={(g['id'],g['opt_white']):g for c in (2,3) for l in (root/f'games_{c}.jsonl').read_text().splitlines()[:125] for g in [json.loads(l)]}
log=pathlib.Path(__file__).resolve().with_name('forced_q_jass.log')
for ln in log.read_text().splitlines():
 if not ln.startswith('RESULT '):continue
 r=json.loads(ln[7:]);g=games[r['id'],r['opt_white']];o=pool[r['id']]
 if not r['q'] or not all(x.get('depth',0)>0 and x.get('nodes',0)>0 and abs(x.get('q',99999))<10000 for q in r['q'].values() for x in q.values()):continue
 out={k:r[k] for k in ('group','id','opt_white','ply','jass','scan')};out['child_q1200']=r['q']['1200']
 e=m.Jass(4)
 try:
  assert e.send(f"OPEN {o['seed']} {o['plies']}")==o['state']
  for x in g['moves'][:r['ply']]:e.send('MOVE '+x[1])
  legal=e.send('LEGAL').split(' ; ')[1:];assert r['jass'] in legal and r['scan'] in legal;out['legal_count']=len(legal)
  q=e.send('SEARCH 2400').split();move=' '.join(q[1:6]);assert move in legal
  out['root']={'move':move,'score':int(q[8]),'depth':int(q[7]),'nodes':int(q[6]),'wall':float(q[9])}
 finally:e.close()
 print('RESULT '+json.dumps(out),flush=True)
---RESULTS---
RESULT {"group": "drop", "id": 130, "opt_white": false, "ply": 37, "jass": "8 13 0 0 0", "scan": "7 12 0 0 0", "child_q1200": {"jass": {"q": -7, "depth": 22, "nodes": 3056478, "wall": 832.189}, "scan": {"q": -9, "depth": 21, "nodes": 3347782, "wall": 903.442}}, "legal_count": 15, "root": {"move": "8 13 0 0 0", "score": -7, "depth": 22, "nodes": 5026921, "wall": 1404.16}}
RESULT {"group": "drop", "id": 189, "opt_white": true, "ply": 50, "jass": "46 41 0 0 0", "scan": "49 44 0 0 0", "child_q1200": {"jass": {"q": -119, "depth": 23, "nodes": 4033844, "wall": 1107.36}, "scan": {"q": -133, "depth": 22, "nodes": 3568288, "wall": 995.025}}, "legal_count": 13, "root": {"move": "40 35 0 0 0", "score": -121, "depth": 23, "nodes": 6695636, "wall": 1843.03}}
RESULT {"group": "drop", "id": 181, "opt_white": true, "ply": 40, "jass": "36 31 0 0 0", "scan": "27 22 0 0 0", "child_q1200": {"jass": {"q": -354, "depth": 18, "nodes": 3486720, "wall": 1200.66}, "scan": {"q": -210, "depth": 25, "nodes": 3333659, "wall": 944.561}}, "legal_count": 12, "root": {"move": "43 39 0 0 0", "score": -128, "depth": 24, "nodes": 5865663, "wall": 1798.02}}
RESULT {"group": "drop", "id": 31, "opt_white": true, "ply": 62, "jass": "30 25 0 0 0", "scan": "37 32 0 0 0", "child_q1200": {"jass": {"q": -117, "depth": 19, "nodes": 3284282, "wall": 913.859}, "scan": {"q": -113, "depth": 20, "nodes": 3471149, "wall": 909.939}}, "legal_count": 9, "root": {"move": "30 25 0 0 0", "score": -107, "depth": 22, "nodes": 8307712, "wall": 2400.69}}
RESULT {"group": "drop", "id": 137, "opt_white": false, "ply": 49, "jass": "12 18 0 0 0", "scan": "23 29 0 0 0", "child_q1200": {"jass": {"q": -113, "depth": 23, "nodes": 2996748, "wall": 887.473}, "scan": {"q": -108, "depth": 22, "nodes": 3712116, "wall": 1003.0}}, "legal_count": 9, "root": {"move": "12 18 0 0 0", "score": -111, "depth": 24, "nodes": 5719394, "wall": 1660.46}}
RESULT {"group": "drop", "id": 58, "opt_white": false, "ply": 57, "jass": "15 20 0 0 0", "scan": "12 17 0 0 0", "child_q1200": {"jass": {"q": -232, "depth": 25, "nodes": 2815284, "wall": 890.318}, "scan": {"q": -221, "depth": 25, "nodes": 3839838, "wall": 1138.04}}, "legal_count": 9, "root": {"move": "12 17 0 0 0", "score": -210, "depth": 25, "nodes": 5792219, "wall": 1844.64}}
RESULT {"group": "drop", "id": 107, "opt_white": true, "ply": 60, "jass": "38 33 0 0 0", "scan": "43 39 0 0 0", "child_q1200": {"jass": {"q": -43, "depth": 20, "nodes": 2662871, "wall": 731.003}, "scan": {"q": -28, "depth": 21, "nodes": 4317864, "wall": 1179.37}}, "legal_count": 12, "root": {"move": "38 33 0 0 0", "score": -39, "depth": 22, "nodes": 5979416, "wall": 1743.73}}
RESULT {"group": "drop", "id": 39, "opt_white": true, "ply": 60, "jass": "48 43 0 0 0", "scan": "42 38 0 0 0", "child_q1200": {"jass": {"q": -273, "depth": 19, "nodes": 2407881, "wall": 800.897}, "scan": {"q": -213, "depth": 21, "nodes": 3086124, "wall": 984.408}}, "legal_count": 9, "root": {"move": "48 43 0 0 0", "score": -117, "depth": 21, "nodes": 7955456, "wall": 2400.61}}
RESULT {"group": "drop", "id": 2, "opt_white": true, "ply": 64, "jass": "42 37 0 0 0", "scan": "34 30 0 0 0", "child_q1200": {"jass": {"q": -114, "depth": 22, "nodes": 2467776, "wall": 781.524}, "scan": {"q": -1, "depth": 21, "nodes": 3244190, "wall": 912.824}}, "legal_count": 10, "root": {"move": "42 37 0 0 0", "score": 4, "depth": 21, "nodes": 5009020, "wall": 1410.19}}
RESULT {"group": "drop", "id": 148, "opt_white": true, "ply": 62, "jass": "37 31 0 0 0", "scan": "32 27 0 0 0", "child_q1200": {"jass": {"q": -274, "depth": 19, "nodes": 2568760, "wall": 968.297}, "scan": {"q": -224, "depth": 18, "nodes": 3103744, "wall": 1200.99}}, "legal_count": 9, "root": {"move": "32 27 0 0 0", "score": -250, "depth": 18, "nodes": 4820720, "wall": 1883.61}}
RESULT {"group": "control", "id": 83, "opt_white": false, "ply": 15, "jass": "21 26 0 0 0", "scan": "19 24 0 0 0", "child_q1200": {"jass": {"q": 9, "depth": 21, "nodes": 2593555, "wall": 646.821}, "scan": {"q": 18, "depth": 22, "nodes": 2818559, "wall": 717.603}}, "legal_count": 10, "root": {"move": "21 26 0 0 0", "score": 19, "depth": 24, "nodes": 7394466, "wall": 1962.65}}
RESULT {"group": "control", "id": 109, "opt_white": true, "ply": 32, "jass": "49 44 0 0 0", "scan": "46 41 0 0 0", "child_q1200": {"jass": {"q": 99, "depth": 21, "nodes": 2904243, "wall": 762.945}, "scan": {"q": 105, "depth": 18, "nodes": 2108898, "wall": 529.591}}, "legal_count": 15, "root": {"move": "49 44 0 0 0", "score": 101, "depth": 21, "nodes": 5205525, "wall": 1445.68}}
RESULT {"group": "control", "id": 43, "opt_white": false, "ply": 47, "jass": "18 22 0 0 0", "scan": "3 8 0 0 0", "child_q1200": {"jass": {"q": -116, "depth": 22, "nodes": 4260002, "wall": 1165.54}, "scan": {"q": -118, "depth": 22, "nodes": 4186469, "wall": 1133.38}}, "legal_count": 9, "root": {"move": "2 8 0 0 0", "score": -104, "depth": 21, "nodes": 6927738, "wall": 1951.79}}
RESULT {"group": "control", "id": 67, "opt_white": false, "ply": 13, "jass": "20 25 0 0 0", "scan": "7 12 0 0 0", "child_q1200": {"jass": {"q": 3, "depth": 21, "nodes": 2696454, "wall": 653.93}, "scan": {"q": -4, "depth": 20, "nodes": 3120709, "wall": 751.212}}, "legal_count": 11, "root": {"move": "20 25 0 0 0", "score": 3, "depth": 25, "nodes": 7653317, "wall": 2050.59}}
RESULT {"group": "control", "id": 108, "opt_white": false, "ply": 19, "jass": "8 13 0 0 0", "scan": "17 21 0 0 0", "child_q1200": {"jass": {"q": 21, "depth": 21, "nodes": 4613120, "wall": 1200.57}, "scan": {"q": 2, "depth": 22, "nodes": 3686217, "wall": 942.339}}, "legal_count": 12, "root": {"move": "8 13 0 0 0", "score": 25, "depth": 21, "nodes": 5603823, "wall": 1528.59}}
RESULT {"group": "control", "id": 164, "opt_white": true, "ply": 22, "jass": "47 42 0 0 0", "scan": "41 36 0 0 0", "child_q1200": {"jass": {"q": -94, "depth": 20, "nodes": 4690944, "wall": 1201.44}, "scan": {"q": -99, "depth": 20, "nodes": 3434691, "wall": 878.482}}, "legal_count": 10, "root": {"move": "47 42 0 0 0", "score": -96, "depth": 23, "nodes": 6873731, "wall": 1926.23}}
RESULT {"group": "control", "id": 118, "opt_white": true, "ply": 56, "jass": "36 31 0 0 0", "scan": "39 33 0 0 0", "child_q1200": {"jass": {"q": -191, "depth": 24, "nodes": 2819841, "wall": 865.126}, "scan": {"q": -178, "depth": 23, "nodes": 2607298, "wall": 758.673}}, "legal_count": 10, "root": {"move": "40 34 0 0 0", "score": -144, "depth": 25, "nodes": 7469391, "wall": 2229.5}}
RESULT {"group": "control", "id": 134, "opt_white": false, "ply": 29, "jass": "11 17 0 0 0", "scan": "1 7 0 0 0", "child_q1200": {"jass": {"q": -3, "depth": 21, "nodes": 3577040, "wall": 931.31}, "scan": {"q": -9, "depth": 24, "nodes": 4264615, "wall": 1146.31}}, "legal_count": 14, "root": {"move": "11 17 0 0 0", "score": 1, "depth": 21, "nodes": 5258112, "wall": 1472.23}}
RESULT {"group": "control", "id": 166, "opt_white": false, "ply": 51, "jass": "14 19 0 0 0", "scan": "8 12 0 0 0", "child_q1200": {"jass": {"q": 1, "depth": 20, "nodes": 3840231, "wall": 1047.75}, "scan": {"q": 3, "depth": 20, "nodes": 4152320, "wall": 1200.75}}, "legal_count": 12, "root": {"move": "14 19 0 0 0", "score": 3, "depth": 21, "nodes": 5400610, "wall": 1557.61}}
RESULT {"group": "control", "id": 159, "opt_white": false, "ply": 21, "jass": "4 9 0 0 0", "scan": "10 14 0 0 0", "child_q1200": {"jass": {"q": 80, "depth": 19, "nodes": 2265987, "wall": 588.138}, "scan": {"q": 83, "depth": 18, "nodes": 4254720, "wall": 1200.87}}, "legal_count": 13, "root": {"move": "4 9 0 0 0", "score": 85, "depth": 22, "nodes": 8701952, "wall": 2400.77}}

```
