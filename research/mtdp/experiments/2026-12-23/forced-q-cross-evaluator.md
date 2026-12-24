# Diagnostic croisé de Q : Jass juge-t-il meilleur le coup de Scan ?

Même 24 positions, mêmes coups Jass800 et Scan800 fixés, suite de forced-q-regret-rc2-scan.md. Recherche Jass fraîche depuis chaque successeur forcé, historique de jeu exact, 400/1200 ms nominales par successeur, score Q=-score au trait, core4 Intel Xeon Platinum 8573C, RC2 et CURRICULUM inchangés. Comparaison conjointe avec les Q Scan calculés précédemment. Aucun apprentissage ni modification moteur. On exclut score non exploitable, profondeur/nœuds nuls, mat/terminal; 17 cas comparables aux deux budgets, 4 accords et 3 désaccords non évaluables par Scan.

| Groupe | Cas comparables | Budget | Scan préfère son coup | Jass préfère le coup Scan | Les deux préfèrent Scan | Scan préfère Scan, Jass préfère Jass |
|---|---:|---:|---:|---:|---:|---:|
| Chutes | 9 | 400 | 8 | 5 | 4 | 4 |
| Chutes | 9 | 1200 | 9 | 7 | 7 | 2 |
| Témoins | 8 | 400 | 5 | 4 | 3 | 2 |
| Témoins | 8 | 1200 | 3 | 5 | 1 | 2 |

Delta médian aux 1200ms : chutes +0,25 unités Scan, +11 unités Jass; témoins 0 unités Scan, +2,5 unités Jass. Ne pas comparer numériquement les deux échelles. Deux cas de chute persistent en opposition (ids130,189), sept sont désormais jugés préférables par les deux moteurs. Interprétation : la recherche séparée plus profonde corrige certaines préférences pour Jass lui-même. Ce n'est pas une attribution causale recherche/évaluation : budget total supérieur (2 recherches enfants vs 1 racine), ordonnancement, fenêtre, profondeur, TT et position changent; sélection conditionnée sur chute, petit échantillon, scores de référence approximatifs, pas une preuve d'optimalité. Les 2 cas persistants sont candidats pour extraire motifs/poids de la fonction d'évaluation ; les 7 autres pour étudier répartition du budget aux actions et mécanisme minimax MTDP. Contrôle futur : même budget total, distribution explicite, horizon commun, validation indépendante et test Elo.

## Script et traces brutes
```
"""Cross-evaluator check of same frozen positions and moves, Jass forced successor.
Each child replays full game, new engine; no change to weights. Core4 Intel.
"""
import json,pathlib,sys
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scan_bench'))
import match as m
root=m.P
pool={o['id']:o for o in json.loads((root/'openings.json').read_text())}
games={(g['id'],g['opt_white']):g for c in (2,3) for l in (root/f'games_{c}.jsonl').read_text().splitlines()[:125] for g in [json.loads(l)]}
log=pathlib.Path(__file__).resolve().with_name('forced_q.log')
for ln in log.read_text().splitlines():
 if not ln.startswith('RESULT '):continue
 r=json.loads(ln[7:]);g=games[r['id'],r['opt_white']];o=pool[r['id']]
 a=r['jass'];b=r['scan']
 out={k:r[k] for k in ('group','id','opt_white','ply','drop','jass','scan')};out['q']={}
 if a==b:
  print('RESULT '+json.dumps(out),flush=True);continue
 for budget in (400,1200):
  out['q'][str(budget)]={}
  for k,move in [('jass',a),('scan',b)]:
   e=m.Jass(4)
   try:
    assert e.send(f"OPEN {o['seed']} {o['plies']}")==o['state']
    for x in g['moves'][:r['ply']]:e.send('MOVE '+x[1])
    assert move in e.send('LEGAL').split(' ; ')[1:]
    state=e.send('MOVE '+move).split()
    if state[3]!='-':
     out['q'][str(budget)][k]={'terminal':state[3]};continue
    q=e.send(f'SEARCH {budget}').split()
    out['q'][str(budget)][k]={'q':-int(q[8]),'depth':int(q[7]),'nodes':int(q[6]),'wall':float(q[9])}
   finally:e.close()
 print('RESULT '+json.dumps(out),flush=True)
---RESULTS---
RESULT {"group": "drop", "id": 130, "opt_white": false, "ply": 37, "drop": 444, "jass": "8 13 0 0 0", "scan": "7 12 0 0 0", "q": {"400": {"jass": {"q": -3, "depth": 18, "nodes": 933376, "wall": 235.302}, "scan": {"q": -5, "depth": 19, "nodes": 965908, "wall": 251.782}}, "1200": {"jass": {"q": -7, "depth": 22, "nodes": 3056478, "wall": 832.189}, "scan": {"q": -9, "depth": 21, "nodes": 3347782, "wall": 903.442}}}}
RESULT {"group": "drop", "id": 189, "opt_white": true, "ply": 50, "drop": 245, "jass": "46 41 0 0 0", "scan": "49 44 0 0 0", "q": {"400": {"jass": {"q": -122, "depth": 19, "nodes": 1556480, "wall": 400.606}, "scan": {"q": -128, "depth": 20, "nodes": 1312883, "wall": 344.402}}, "1200": {"jass": {"q": -119, "depth": 23, "nodes": 4033844, "wall": 1107.36}, "scan": {"q": -133, "depth": 22, "nodes": 3568288, "wall": 995.025}}}}
RESULT {"group": "drop", "id": 181, "opt_white": true, "ply": 40, "drop": 213, "jass": "36 31 0 0 0", "scan": "27 22 0 0 0", "q": {"400": {"jass": {"q": -354, "depth": 18, "nodes": 811547, "wall": 230.868}, "scan": {"q": -207, "depth": 22, "nodes": 1486848, "wall": 400.785}}, "1200": {"jass": {"q": -354, "depth": 18, "nodes": 3486720, "wall": 1200.66}, "scan": {"q": -210, "depth": 25, "nodes": 3333659, "wall": 944.561}}}}
RESULT {"group": "drop", "id": 31, "opt_white": true, "ply": 62, "drop": 184, "jass": "30 25 0 0 0", "scan": "37 32 0 0 0", "q": {"400": {"jass": {"q": -100, "depth": 16, "nodes": 1111816, "wall": 273.097}, "scan": {"q": -101, "depth": 15, "nodes": 966915, "wall": 240.713}}, "1200": {"jass": {"q": -117, "depth": 19, "nodes": 3284282, "wall": 913.859}, "scan": {"q": -113, "depth": 20, "nodes": 3471149, "wall": 909.939}}}}
RESULT {"group": "drop", "id": 57, "opt_white": false, "ply": 35, "drop": 158, "jass": "24 30 0 0 0", "scan": "24 30 0 0 0", "q": {}}
RESULT {"group": "drop", "id": 137, "opt_white": false, "ply": 49, "drop": 147, "jass": "12 18 0 0 0", "scan": "23 29 0 0 0", "q": {"400": {"jass": {"q": -112, "depth": 20, "nodes": 1085216, "wall": 275.826}, "scan": {"q": -116, "depth": 20, "nodes": 1576960, "wall": 400.633}}, "1200": {"jass": {"q": -113, "depth": 23, "nodes": 2996748, "wall": 887.473}, "scan": {"q": -108, "depth": 22, "nodes": 3712116, "wall": 1003.0}}}}
RESULT {"group": "drop", "id": 58, "opt_white": false, "ply": 57, "drop": 145, "jass": "15 20 0 0 0", "scan": "12 17 0 0 0", "q": {"400": {"jass": {"q": -232, "depth": 22, "nodes": 1148122, "wall": 333.815}, "scan": {"q": -212, "depth": 21, "nodes": 869323, "wall": 229.258}}, "1200": {"jass": {"q": -232, "depth": 25, "nodes": 2815284, "wall": 890.318}, "scan": {"q": -221, "depth": 25, "nodes": 3839838, "wall": 1138.04}}}}
RESULT {"group": "drop", "id": 107, "opt_white": true, "ply": 60, "drop": 145, "jass": "38 33 0 0 0", "scan": "43 39 0 0 0", "q": {"400": {"jass": {"q": -40, "depth": 19, "nodes": 1276835, "wall": 348.044}, "scan": {"q": -30, "depth": 18, "nodes": 1047511, "wall": 265.385}}, "1200": {"jass": {"q": -43, "depth": 20, "nodes": 2662871, "wall": 731.003}, "scan": {"q": -28, "depth": 21, "nodes": 4317864, "wall": 1179.37}}}}
RESULT {"group": "drop", "id": 39, "opt_white": true, "ply": 60, "drop": 138, "jass": "48 43 0 0 0", "scan": "42 38 0 0 0", "q": {"400": {"jass": {"q": -271, "depth": 17, "nodes": 1149591, "wall": 348.953}, "scan": {"q": -203, "depth": 17, "nodes": 818125, "wall": 216.21}}, "1200": {"jass": {"q": -273, "depth": 19, "nodes": 2407881, "wall": 800.897}, "scan": {"q": -213, "depth": 21, "nodes": 3086124, "wall": 984.408}}}}
RESULT {"group": "drop", "id": 2, "opt_white": true, "ply": 64, "drop": 125, "jass": "42 37 0 0 0", "scan": "34 30 0 0 0", "q": {"400": {"jass": {"q": -119, "depth": 20, "nodes": 1043148, "wall": 345.352}, "scan": {"q": 2, "depth": 16, "nodes": 955950, "wall": 253.635}}, "1200": {"jass": {"q": -114, "depth": 22, "nodes": 2467776, "wall": 781.524}, "scan": {"q": -1, "depth": 21, "nodes": 3244190, "wall": 912.824}}}}
RESULT {"group": "drop", "id": 148, "opt_white": true, "ply": 62, "drop": 118, "jass": "37 31 0 0 0", "scan": "32 27 0 0 0", "q": {"400": {"jass": {"q": -252, "depth": 17, "nodes": 870379, "wall": 401.088}, "scan": {"q": -230, "depth": 16, "nodes": 851897, "wall": 310.199}}, "1200": {"jass": {"q": -274, "depth": 19, "nodes": 2568760, "wall": 968.297}, "scan": {"q": -224, "depth": 18, "nodes": 3103744, "wall": 1200.99}}}}
RESULT {"group": "drop", "id": 165, "opt_white": true, "ply": 42, "drop": 112, "jass": "41 37 0 0 0", "scan": "41 37 0 0 0", "q": {}}
RESULT {"group": "control", "id": 83, "opt_white": false, "ply": 15, "drop": 2, "jass": "21 26 0 0 0", "scan": "19 24 0 0 0", "q": {"400": {"jass": {"q": 15, "depth": 20, "nodes": 1332978, "wall": 324.28}, "scan": {"q": 17, "depth": 20, "nodes": 1273101, "wall": 312.084}}, "1200": {"jass": {"q": 9, "depth": 21, "nodes": 2593555, "wall": 646.821}, "scan": {"q": 18, "depth": 22, "nodes": 2818559, "wall": 717.603}}}}
RESULT {"group": "control", "id": 109, "opt_white": true, "ply": 32, "drop": -5, "jass": "49 44 0 0 0", "scan": "46 41 0 0 0", "q": {"400": {"jass": {"q": 100, "depth": 19, "nodes": 1555456, "wall": 400.701}, "scan": {"q": 98, "depth": 17, "nodes": 1423360, "wall": 400.667}}, "1200": {"jass": {"q": 99, "depth": 21, "nodes": 2904243, "wall": 762.945}, "scan": {"q": 105, "depth": 18, "nodes": 2108898, "wall": 529.591}}}}
RESULT {"group": "control", "id": 43, "opt_white": false, "ply": 47, "drop": -1, "jass": "18 22 0 0 0", "scan": "3 8 0 0 0", "q": {"400": {"jass": {"q": -116, "depth": 19, "nodes": 1194143, "wall": 302.028}, "scan": {"q": -123, "depth": 20, "nodes": 1292771, "wall": 331.467}}, "1200": {"jass": {"q": -116, "depth": 22, "nodes": 4260002, "wall": 1165.54}, "scan": {"q": -118, "depth": 22, "nodes": 4186469, "wall": 1133.38}}}}
RESULT {"group": "control", "id": 122, "opt_white": true, "ply": 52, "drop": -2, "jass": "41 36 0 0 0", "scan": "41 36 0 0 0", "q": {}}
RESULT {"group": "control", "id": 67, "opt_white": false, "ply": 13, "drop": 1, "jass": "20 25 0 0 0", "scan": "7 12 0 0 0", "q": {"400": {"jass": {"q": 0, "depth": 20, "nodes": 1714176, "wall": 400.763}, "scan": {"q": 2, "depth": 16, "nodes": 1085856, "wall": 244.307}}, "1200": {"jass": {"q": 3, "depth": 21, "nodes": 2696454, "wall": 653.93}, "scan": {"q": -4, "depth": 20, "nodes": 3120709, "wall": 751.212}}}}
RESULT {"group": "control", "id": 96, "opt_white": true, "ply": 20, "drop": 1, "jass": "44 39 0 0 0", "scan": "44 39 0 0 0", "q": {}}
RESULT {"group": "control", "id": 108, "opt_white": false, "ply": 19, "drop": -3, "jass": "8 13 0 0 0", "scan": "17 21 0 0 0", "q": {"400": {"jass": {"q": 22, "depth": 19, "nodes": 1220987, "wall": 304.248}, "scan": {"q": 4, "depth": 19, "nodes": 1251201, "wall": 305.785}}, "1200": {"jass": {"q": 21, "depth": 21, "nodes": 4613120, "wall": 1200.57}, "scan": {"q": 2, "depth": 22, "nodes": 3686217, "wall": 942.339}}}}
RESULT {"group": "control", "id": 164, "opt_white": true, "ply": 22, "drop": 0, "jass": "47 42 0 0 0", "scan": "41 36 0 0 0", "q": {"400": {"jass": {"q": -90, "depth": 16, "nodes": 873893, "wall": 201.495}, "scan": {"q": -95, "depth": 18, "nodes": 1064262, "wall": 271.929}}, "1200": {"jass": {"q": -94, "depth": 20, "nodes": 4690944, "wall": 1201.44}, "scan": {"q": -99, "depth": 20, "nodes": 3434691, "wall": 878.482}}}}
RESULT {"group": "control", "id": 118, "opt_white": true, "ply": 56, "drop": 3, "jass": "36 31 0 0 0", "scan": "39 33 0 0 0", "q": {"400": {"jass": {"q": -197, "depth": 21, "nodes": 1046777, "wall": 294.537}, "scan": {"q": -150, "depth": 22, "nodes": 1398064, "wall": 383.998}}, "1200": {"jass": {"q": -191, "depth": 24, "nodes": 2819841, "wall": 865.126}, "scan": {"q": -178, "depth": 23, "nodes": 2607298, "wall": 758.673}}}}
RESULT {"group": "control", "id": 134, "opt_white": false, "ply": 29, "drop": 10, "jass": "11 17 0 0 0", "scan": "1 7 0 0 0", "q": {"400": {"jass": {"q": -5, "depth": 18, "nodes": 1148960, "wall": 277.183}, "scan": {"q": -2, "depth": 18, "nodes": 749412, "wall": 271.538}}, "1200": {"jass": {"q": -3, "depth": 21, "nodes": 3577040, "wall": 931.31}, "scan": {"q": -9, "depth": 24, "nodes": 4264615, "wall": 1146.31}}}}
RESULT {"group": "control", "id": 166, "opt_white": false, "ply": 51, "drop": 5, "jass": "14 19 0 0 0", "scan": "8 12 0 0 0", "q": {"400": {"jass": {"q": 6, "depth": 17, "nodes": 1491105, "wall": 384.461}, "scan": {"q": 4, "depth": 17, "nodes": 1089091, "wall": 284.279}}, "1200": {"jass": {"q": 1, "depth": 20, "nodes": 3840231, "wall": 1047.75}, "scan": {"q": 3, "depth": 20, "nodes": 4152320, "wall": 1200.75}}}}
RESULT {"group": "control", "id": 159, "opt_white": false, "ply": 21, "drop": -2, "jass": "4 9 0 0 0", "scan": "10 14 0 0 0", "q": {"400": {"jass": {"q": 82, "depth": 18, "nodes": 1079212, "wall": 267.845}, "scan": {"q": 83, "depth": 18, "nodes": 1219125, "wall": 306.514}}, "1200": {"jass": {"q": 80, "depth": 19, "nodes": 2265987, "wall": 588.138}, "scan": {"q": 83, "depth": 18, "nodes": 4254720, "wall": 1200.87}}}}

```
