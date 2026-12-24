# Valeur estimée des coups concurrents RC2/Scan – diagnostic de regret

Suite de budget-sensitivity-rc2-scan.md. Les 24 mêmes positions (12 chutes, 12 témoins) et les deux coups choisis à 800 ms sont fixés. Pour chaque désaccord, on force le coup de Jass puis celui de Scan, reconstitue exactement l'historique, et demande à Scan frais une recherche depuis chacun des successeurs à 400 et 1200 ms nominales. Q du joueur racine = opposé du score au trait dans le successeur. Un seul cœur, CPU Intel Xeon Platinum 8573C, distinct du précédent benchmark AMD : ne pas agréger les temps. Aucun changement de poids ou de moteur.

Exclure de l'estimation les trois désaccords sans score exploitable (profondeur/nœuds 0, ids 181, 67, 108); un seul coup légal peut être renvoyé sans score. 4 accords exacts, 17 désaccords évaluables à deux budgets. Delta = Q(choix Scan) − Q(choix Jass), unités de score Scan, pas regret exact.

| Groupe | Cas comparables | Budget | Delta médian | Delta > 0 | Delta ≥ 0,1 |
|---|---:|---:|---:|---:|---:|
| Chutes | 9 | 400 ms | +0,34 | 8 | 7 |
| Chutes | 9 | 1200 ms | +0,25 | 9 | 8 |
| Témoins | 8 | 400 ms | +0,025 | 5 | 1 |
| Témoins | 8 | 1200 ms | 0,00 | 3 | 2 |

Résultat exploratoire : les désaccords dans les cas de bascule correspondent plus souvent à une différence de score *selon Scan*, même quand Jass cherche davantage. Les témoins incluent plusieurs quasi-équivalences. Attention à la sélection par chute et à l'auto-préférence potentielle de Scan pour son propre coup, petit échantillon, pas de causalité; il faut reproduire sur échantillon indépendant, avec référence profonde et un autre évaluateur/solution exacte lorsque disponible. Ceci motive une cible d'entraînement portant sur la marge entre coups et un échantillonnage préférentiel des écarts persistants, plutôt qu'une simple imitation de coups.

## Script et traces brutes
```
"""Exploratory paired forced-successor Scan Q diagnostic, separate CPU from prior tournament."""
import sys,json,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scan_bench'))
import match as m
root=m.P
pool={o['id']:o for o in json.loads((root/'openings.json').read_text())}
games={(g['id'],g['opt_white']):g for c in (2,3) for l in (root/f'games_{c}.jsonl').read_text().splitlines()[:125] for g in [json.loads(l)]}
log=pathlib.Path(__file__).resolve().with_name('budget_sensitivity.log')
for ln in log.read_text().splitlines():
 if not ln.startswith('RESULT '):continue
 r=json.loads(ln[7:]);g=games[r['id'],r['opt_white']];o=pool[r['id']]
 a=r['searches']['800']['move'];b=r['scan']['move']
 out={k:r[k] for k in ('group','id','opt_white','ply','drop')};out['jass']=a;out['scan']=b;out['q']={}
 if a==b:
  print('RESULT '+json.dumps(out),flush=True);continue
 h=[m.hubmove(x[1]) for x in g['moves'][:r['ply']]]
 initial=m.hubpos(o['state'].split()[6])
 checker=m.Jass(4)
 try:
  assert checker.send(f"OPEN {o['seed']} {o['plies']}")==o['state']
  for x in g['moves'][:r['ply']]:checker.send('MOVE '+x[1])
  legal=checker.send('LEGAL').split(' ; ')[1:];assert a in legal and b in legal
 finally:checker.close()
 for budget in (400,1200):
  out['q'][str(budget)]={}
  for k,move in [('jass',a),('scan',b)]:
   s=m.Scan(4)
   try:
    m.MS=budget
    hm,n,d,sc,wall,cpu,extra=s.search(initial,h+[m.hubmove(move)])
    out['q'][str(budget)][k]={'q':-sc,'depth':d,'nodes':n,'wall':wall}
   finally:s.close()
 print('RESULT '+json.dumps(out),flush=True)
---RESULTS---
RESULT {"group": "drop", "id": 130, "opt_white": false, "ply": 37, "drop": 444, "jass": "8 13 0 0 0", "scan": "7 12 0 0 0", "q": {"400": {"jass": {"q": -0.24, "depth": 18, "nodes": 2527896, "wall": 402.22678899999664}, "scan": {"q": -0.17, "depth": 17, "nodes": 2191863, "wall": 400.86111300001903}}, "1200": {"jass": {"q": -0.27, "depth": 21, "nodes": 8390910, "wall": 1201.1142329999984}, "scan": {"q": -0.16, "depth": 19, "nodes": 9692823, "wall": 1202.5983170000245}}}}
RESULT {"group": "drop", "id": 189, "opt_white": true, "ply": 50, "drop": 245, "jass": "46 41 0 0 0", "scan": "49 44 0 0 0", "q": {"400": {"jass": {"q": -2.12, "depth": 17, "nodes": 1513962, "wall": 401.41066799992586}, "scan": {"q": -1.98, "depth": 18, "nodes": 2190521, "wall": 401.0073319999492}}, "1200": {"jass": {"q": -2.13, "depth": 20, "nodes": 6579064, "wall": 1200.8749079999461}, "scan": {"q": -2.01, "depth": 20, "nodes": 5812911, "wall": 1204.7034439999607}}}}
RESULT {"group": "drop", "id": 181, "opt_white": true, "ply": 40, "drop": 213, "jass": "36 31 0 0 0", "scan": "27 22 0 0 0", "q": {"400": {"jass": {"q": -5.3, "depth": 19, "nodes": 2134417, "wall": 401.7888089999815}, "scan": {"q": -0.0, "depth": 0, "nodes": 0, "wall": 0.4604550001658936}}, "1200": {"jass": {"q": -5.68, "depth": 21, "nodes": 6224006, "wall": 1200.9833980000622}, "scan": {"q": -0.0, "depth": 0, "nodes": 0, "wall": 0.49721300001692725}}}}
RESULT {"group": "drop", "id": 31, "opt_white": true, "ply": 62, "drop": 184, "jass": "30 25 0 0 0", "scan": "37 32 0 0 0", "q": {"400": {"jass": {"q": -1.68, "depth": 19, "nodes": 2320622, "wall": 401.1801359999936}, "scan": {"q": -1.34, "depth": 19, "nodes": 2750510, "wall": 401.91561500000716}}, "1200": {"jass": {"q": -1.7, "depth": 22, "nodes": 8066149, "wall": 1201.1590060001254}, "scan": {"q": -1.45, "depth": 20, "nodes": 5600838, "wall": 1202.01021999992}}}}
RESULT {"group": "drop", "id": 57, "opt_white": false, "ply": 35, "drop": 158, "jass": "24 30 0 0 0", "scan": "24 30 0 0 0", "q": {}}
RESULT {"group": "drop", "id": 137, "opt_white": false, "ply": 49, "drop": 147, "jass": "12 18 0 0 0", "scan": "23 29 0 0 0", "q": {"400": {"jass": {"q": -2.09, "depth": 20, "nodes": 2373484, "wall": 400.82843699997284}, "scan": {"q": -1.68, "depth": 20, "nodes": 2497671, "wall": 401.17748700004086}}, "1200": {"jass": {"q": -2.28, "depth": 23, "nodes": 8737762, "wall": 1201.1443339999914}, "scan": {"q": -1.65, "depth": 22, "nodes": 9597546, "wall": 1200.985325000147}}}}
RESULT {"group": "drop", "id": 58, "opt_white": false, "ply": 57, "drop": 145, "jass": "15 20 0 0 0", "scan": "12 17 0 0 0", "q": {"400": {"jass": {"q": -4.39, "depth": 23, "nodes": 1989969, "wall": 401.8420749998768}, "scan": {"q": -3.92, "depth": 22, "nodes": 2516999, "wall": 402.2681960000227}}, "1200": {"jass": {"q": -4.77, "depth": 25, "nodes": 5433262, "wall": 1201.3838380000834}, "scan": {"q": -4.45, "depth": 23, "nodes": 7043245, "wall": 1200.9575380000115}}}}
RESULT {"group": "drop", "id": 107, "opt_white": true, "ply": 60, "drop": 145, "jass": "38 33 0 0 0", "scan": "43 39 0 0 0", "q": {"400": {"jass": {"q": -0.85, "depth": 19, "nodes": 2616124, "wall": 401.48006200001873}, "scan": {"q": -0.99, "depth": 19, "nodes": 2588296, "wall": 401.07863699995505}}, "1200": {"jass": {"q": -1.12, "depth": 21, "nodes": 7515381, "wall": 1201.4852419999897}, "scan": {"q": -1.01, "depth": 21, "nodes": 7442380, "wall": 1200.9577169999375}}}}
RESULT {"group": "drop", "id": 39, "opt_white": true, "ply": 60, "drop": 138, "jass": "48 43 0 0 0", "scan": "42 38 0 0 0", "q": {"400": {"jass": {"q": -3.8, "depth": 20, "nodes": 2684030, "wall": 400.78545500000473}, "scan": {"q": -3.08, "depth": 20, "nodes": 2240708, "wall": 400.90384199993423}}, "1200": {"jass": {"q": -4.11, "depth": 22, "nodes": 7248909, "wall": 1201.5045339999233}, "scan": {"q": -3.29, "depth": 23, "nodes": 8045751, "wall": 1201.0908929999005}}}}
RESULT {"group": "drop", "id": 2, "opt_white": true, "ply": 64, "drop": 125, "jass": "42 37 0 0 0", "scan": "34 30 0 0 0", "q": {"400": {"jass": {"q": -1.77, "depth": 21, "nodes": 1948651, "wall": 401.2384079999265}, "scan": {"q": -0.29, "depth": 18, "nodes": 2413341, "wall": 401.1779429999933}}, "1200": {"jass": {"q": -2.05, "depth": 23, "nodes": 6258843, "wall": 1201.6538469999887}, "scan": {"q": -0.42, "depth": 20, "nodes": 8669798, "wall": 1201.1702429999787}}}}
RESULT {"group": "drop", "id": 148, "opt_white": true, "ply": 62, "drop": 118, "jass": "37 31 0 0 0", "scan": "32 27 0 0 0", "q": {"400": {"jass": {"q": -3.84, "depth": 21, "nodes": 2567182, "wall": 401.70861000001423}, "scan": {"q": -3.62, "depth": 19, "nodes": 2325315, "wall": 401.0367410000981}}, "1200": {"jass": {"q": -4.16, "depth": 23, "nodes": 7819320, "wall": 1202.0727320000333}, "scan": {"q": -4.07, "depth": 21, "nodes": 7775332, "wall": 1201.5077500000189}}}}
RESULT {"group": "drop", "id": 165, "opt_white": true, "ply": 42, "drop": 112, "jass": "41 37 0 0 0", "scan": "41 37 0 0 0", "q": {}}
RESULT {"group": "control", "id": 83, "opt_white": false, "ply": 15, "drop": 2, "jass": "21 26 0 0 0", "scan": "19 24 0 0 0", "q": {"400": {"jass": {"q": 0.05, "depth": 17, "nodes": 3158549, "wall": 400.9911870000451}, "scan": {"q": 0.11, "depth": 18, "nodes": 2218072, "wall": 401.2246730001152}}, "1200": {"jass": {"q": 0.08, "depth": 19, "nodes": 7038240, "wall": 1200.8229149998897}, "scan": {"q": 0.08, "depth": 20, "nodes": 8251571, "wall": 1201.2329980000231}}}}
RESULT {"group": "control", "id": 109, "opt_white": true, "ply": 32, "drop": -5, "jass": "49 44 0 0 0", "scan": "46 41 0 0 0", "q": {"400": {"jass": {"q": 1.08, "depth": 18, "nodes": 2044753, "wall": 400.97011200009547}, "scan": {"q": 1.09, "depth": 17, "nodes": 2245859, "wall": 401.7767290001757}}, "1200": {"jass": {"q": 1.09, "depth": 21, "nodes": 9095085, "wall": 1201.105360000156}, "scan": {"q": 1.09, "depth": 19, "nodes": 6706990, "wall": 1201.0369089998676}}}}
RESULT {"group": "control", "id": 43, "opt_white": false, "ply": 47, "drop": -1, "jass": "18 22 0 0 0", "scan": "3 8 0 0 0", "q": {"400": {"jass": {"q": -2.0, "depth": 19, "nodes": 2423259, "wall": 401.11169100009647}, "scan": {"q": -1.94, "depth": 19, "nodes": 2347265, "wall": 401.0471169999619}}, "1200": {"jass": {"q": -2.06, "depth": 21, "nodes": 7897368, "wall": 1201.1735030000636}, "scan": {"q": -1.91, "depth": 22, "nodes": 7896296, "wall": 1201.5390510000543}}}}
RESULT {"group": "control", "id": 122, "opt_white": true, "ply": 52, "drop": -2, "jass": "41 36 0 0 0", "scan": "41 36 0 0 0", "q": {}}
RESULT {"group": "control", "id": 67, "opt_white": false, "ply": 13, "drop": 1, "jass": "20 25 0 0 0", "scan": "7 12 0 0 0", "q": {"400": {"jass": {"q": -0.0, "depth": 0, "nodes": 0, "wall": 0.43032799999309646}, "scan": {"q": -0.02, "depth": 19, "nodes": 3495610, "wall": 401.7181829999572}}, "1200": {"jass": {"q": -0.0, "depth": 0, "nodes": 0, "wall": 0.4823729998406634}, "scan": {"q": -0.01, "depth": 21, "nodes": 8140035, "wall": 1201.1151839999457}}}}
RESULT {"group": "control", "id": 96, "opt_white": true, "ply": 20, "drop": 1, "jass": "44 39 0 0 0", "scan": "44 39 0 0 0", "q": {}}
RESULT {"group": "control", "id": 108, "opt_white": false, "ply": 19, "drop": -3, "jass": "8 13 0 0 0", "scan": "17 21 0 0 0", "q": {"400": {"jass": {"q": -0.03, "depth": 16, "nodes": 2276883, "wall": 401.1947890001011}, "scan": {"q": -0.0, "depth": 0, "nodes": 0, "wall": 0.458734999938315}}, "1200": {"jass": {"q": -0.03, "depth": 19, "nodes": 8814130, "wall": 1200.755240999797}, "scan": {"q": -0.0, "depth": 0, "nodes": 0, "wall": 0.46978399996078224}}}}
RESULT {"group": "control", "id": 164, "opt_white": true, "ply": 22, "drop": 0, "jass": "47 42 0 0 0", "scan": "41 36 0 0 0", "q": {"400": {"jass": {"q": -1.28, "depth": 18, "nodes": 3241443, "wall": 400.85309599999164}, "scan": {"q": -1.28, "depth": 17, "nodes": 2596175, "wall": 400.8715150000626}}, "1200": {"jass": {"q": -1.33, "depth": 20, "nodes": 7778108, "wall": 1201.0677739999664}, "scan": {"q": -1.28, "depth": 19, "nodes": 6542448, "wall": 1201.5134490000037}}}}
RESULT {"group": "control", "id": 118, "opt_white": true, "ply": 56, "drop": 3, "jass": "36 31 0 0 0", "scan": "39 33 0 0 0", "q": {"400": {"jass": {"q": -3.54, "depth": 23, "nodes": 2548221, "wall": 400.97915799992734}, "scan": {"q": -3.05, "depth": 24, "nodes": 2663543, "wall": 401.0741480001343}}, "1200": {"jass": {"q": -4.18, "depth": 26, "nodes": 7874089, "wall": 1200.8828630000608}, "scan": {"q": -3.53, "depth": 26, "nodes": 7165659, "wall": 1200.9103529999265}}}}
RESULT {"group": "control", "id": 134, "opt_white": false, "ply": 29, "drop": 10, "jass": "11 17 0 0 0", "scan": "1 7 0 0 0", "q": {"400": {"jass": {"q": -0.38, "depth": 18, "nodes": 3453932, "wall": 400.60930200002076}, "scan": {"q": -0.44, "depth": 16, "nodes": 1359645, "wall": 401.01063999986764}}, "1200": {"jass": {"q": -0.35, "depth": 20, "nodes": 7279257, "wall": 1200.827949000086}, "scan": {"q": -0.37, "depth": 20, "nodes": 8391708, "wall": 1200.7743930000743}}}}
RESULT {"group": "control", "id": 166, "opt_white": false, "ply": 51, "drop": 5, "jass": "14 19 0 0 0", "scan": "8 12 0 0 0", "q": {"400": {"jass": {"q": -0.21, "depth": 18, "nodes": 2538452, "wall": 400.9746389999691}, "scan": {"q": -0.24, "depth": 18, "nodes": 2410273, "wall": 400.89413599980617}}, "1200": {"jass": {"q": -0.13, "depth": 20, "nodes": 7513270, "wall": 1201.524180999968}, "scan": {"q": -0.27, "depth": 20, "nodes": 7742458, "wall": 1201.022967999961}}}}
RESULT {"group": "control", "id": 159, "opt_white": false, "ply": 21, "drop": -2, "jass": "4 9 0 0 0", "scan": "10 14 0 0 0", "q": {"400": {"jass": {"q": 0.87, "depth": 16, "nodes": 2744578, "wall": 400.9788920000119}, "scan": {"q": 0.91, "depth": 17, "nodes": 2641011, "wall": 401.2636019999718}}, "1200": {"jass": {"q": 0.92, "depth": 19, "nodes": 8761205, "wall": 1201.04726999989}, "scan": {"q": 0.91, "depth": 19, "nodes": 6523070, "wall": 1201.075510999999}}}}

```
