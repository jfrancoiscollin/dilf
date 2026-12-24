# Diagnostic de la sensibilité au budget sur RC2 vs Scan (24 décembre)

24 positions exploratoires, issues exclusivement du lot initial 125 parties/core : 12 positions de défaites avant une baisse de score Jass >=65 (score initial |v|<=150, coup tranquille, ply12–65), 12 contrôles avec baisse absolue <=15 (mêmes contraintes sauf résultat non filtré). Une ouverture distincte par position, sélection déterministe. Aucun accès aux ouvertures restantes pour apprendre. Rejeu du FEN initial et historique exact, moteur frais à chaque mesure, poids CURRICULUM inchangés. Jass 25/100/400/800 ms nominaux et Scan 800 ms, un seul core4. Scan non oracle. Le temps réel peut être plus court à cause de l'arrêt anticipé ou plus long à cause des dépassements. Les budgets ne sont pas strictement des nœuds.

| Groupe | Budget ms | Accord Jass 800 | Accord Scan 800 | Accord coup original | Nœuds moyens |
|---|---:|---:|---:|---:|---:|
| Chute | 25 | 8/12 | 3/12 | 2/12 | 67 662 |
| Chute | 100 | 8/12 | 3/12 | 3/12 | 207 869 |
| Chute | 400 | 11/12 | 3/12 | 4/12 | 987 622 |
| Chute | 800 | 12/12 | 2/12 | 4/12 | 1 817 011 |
| Contrôle | 25 | 7/12 | 0/12 | 6/12 | 74 610 |
| Contrôle | 100 | 7/12 | 2/12 | 4/12 | 265 764 |
| Contrôle | 400 | 11/12 | 3/12 | 8/12 | 1 101 196 |
| Contrôle | 800 | 12/12 | 2/12 | 8/12 | 2 054 838 |

Constat : la stabilité interne augmente à 400ms, mais pas l'accord avec Scan à 800ms. Les ruptures de score ne montrent pas plus d'instabilité du choix que les témoins (4/12 contre 5/12 à 25 vs 800). L'échantillon est petit, sélectionné sur le résultat et les scores; ni causalité, ni preuve d'erreur, ni conclusion de plateau Elo. Plusieurs coups peuvent être équivalents, donc accord brut insuffisant. Les différences entre coup original (TT/historique de recherche pendant match) et replay froid ne prouvent pas non plus un bug. Prochaine mesure : estimation Q des deux coups (Jass et Scan) en forçant leurs successeurs et en prolongeant la recherche du même évaluateur de référence ; ne pas assimiler désaccord à regret.

## Script et traces brutes
```
"""Exploratory cold-start budget sensitivity, frozen 250 games (core2/3 first 125).
No weight changes. Use core4, never cores2/3. Score drops select cases, not labels.
"""
import json,sys,random, pathlib, time
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/'scan_bench'))
import match as m
root=m.P
pool={o['id']:o for o in json.loads((root/'openings.json').read_text())}
games=[json.loads(l) for c in (2,3) for l in (root/f'games_{c}.jsonl').read_text().splitlines()[:125]]
candidates=[];controls=[]
for g in games:
 own=[i for i,x in enumerate(g['moves']) if x[0]=='opt']
 for i,j in zip(own,own[1:]):
  a,b=g['moves'][i],g['moves'][j]
  if not(12<=i<=65 and abs(a[4])<=150 and abs(b[4])<10000 and int(a[1].split()[2])==0):continue
  drop=a[4]-b[4]
  if g['score']==0 and drop>=65:candidates.append((drop,g,i))
  if abs(drop)<=15:controls.append((drop,g,i))
rng=random.Random(20261224)
candidates.sort(key=lambda t:(-t[0],t[1]['id'],t[2])); rng.shuffle(controls)
selected=[]; used=set()
for group,rows in [('drop',candidates),('control',controls)]:
 for drop,g,i in rows:
  if g['id'] in used:continue
  selected.append((group,drop,g,i));used.add(g['id'])
  if sum(x[0]==group for x in selected)>=12:break
print('SELECT',[(a,g['id'],i,d) for a,d,g,i in selected],flush=True)
def reset(g,i):
 a=m.Jass(4); o=pool[g['id']]
 s=a.send(f"OPEN {o['seed']} {o['plies']}"); assert s==o['state']
 for x in g['moves'][:i]:s=a.send('MOVE '+x[1])
 assert s.split()[2]==('W' if g['opt_white'] else 'B')
 return a,s
for group,drop,g,i in selected:
 out={'group':group,'id':g['id'],'opt_white':g['opt_white'],'ply':i,'drop':drop,'recorded':g['moves'][i][1],'score':g['moves'][i][4],'searches':{}}
 for budget in (25,100,400,800):
  a,s=reset(g,i)
  try:
   leg=a.send('LEGAL').split(' ; ')[1:]; r=a.send(f'SEARCH {budget}').split()
   move=' '.join(r[1:6]);assert move in leg
   out['searches'][str(budget)]={'move':move,'score':int(r[8]),'nodes':int(r[6]),'depth':int(r[7]),'wall':float(r[9])}
  finally:a.close()
 a,s=reset(g,i)
 try:
  scan=m.Scan(4)
  try:
   # independent Scan search with original history, no tablebase
   m.MS=800
   hm,n,d,sc,wall,cpu,extra=scan.search(m.hubpos(pool[g['id']]['state'].split()[6]),[m.hubmove(x[1]) for x in g['moves'][:i]])
   out['scan']={'move':m.resolve(hm,a.send('LEGAL').split(' ; ')[1:]),'score':sc,'nodes':n,'depth':d,'wall':wall}
  finally:scan.close()
 finally:a.close()
 print('RESULT '+json.dumps(out,separators=(',',':')),flush=True)
---RESULTS---
SELECT [('drop', 130, 37, 444), ('drop', 189, 50, 245), ('drop', 181, 40, 213), ('drop', 31, 62, 184), ('drop', 57, 35, 158), ('drop', 137, 49, 147), ('drop', 58, 57, 145), ('drop', 107, 60, 145), ('drop', 39, 60, 138), ('drop', 2, 64, 125), ('drop', 148, 62, 118), ('drop', 165, 42, 112), ('control', 83, 15, 2), ('control', 109, 32, -5), ('control', 43, 47, -1), ('control', 122, 52, -2), ('control', 67, 13, 1), ('control', 96, 20, 1), ('control', 108, 19, -3), ('control', 164, 22, 0), ('control', 118, 56, 3), ('control', 134, 29, 10), ('control', 166, 51, 5), ('control', 159, 21, -2)]
RESULT {"group":"drop","id":130,"opt_white":false,"ply":37,"drop":444,"recorded":"15 20 0 0 0","score":-3,"searches":{"25":{"move":"7 11 0 0 0","score":-9,"nodes":30253,"depth":9,"wall":17.0516},"100":{"move":"7 12 0 0 0","score":-2,"nodes":179143,"depth":13,"wall":73.7638},"400":{"move":"8 13 0 0 0","score":-8,"nodes":1253376,"depth":17,"wall":400.61},"800":{"move":"8 13 0 0 0","score":-13,"nodes":1274221,"depth":18,"wall":487.125}},"scan":{"move":"7 12 0 0 0","score":-0.19,"nodes":2537405,"depth":17,"wall":800.659085999996}}
RESULT {"group":"drop","id":189,"opt_white":true,"ply":50,"drop":245,"recorded":"49 43 0 0 0","score":-105,"searches":{"25":{"move":"46 41 0 0 0","score":-111,"nodes":79907,"depth":12,"wall":16.0809},"100":{"move":"46 41 0 0 0","score":-109,"nodes":249429,"depth":16,"wall":64.8722},"400":{"move":"46 41 0 0 0","score":-105,"nodes":1380352,"depth":18,"wall":400.588},"800":{"move":"46 41 0 0 0","score":-117,"nodes":1437982,"depth":19,"wall":394.424}},"scan":{"move":"49 44 0 0 0","score":-1.95,"nodes":3257122,"depth":19,"wall":801.1733879999952}}
RESULT {"group":"drop","id":181,"opt_white":true,"ply":40,"drop":213,"recorded":"36 31 0 0 0","score":-130,"searches":{"25":{"move":"36 31 0 0 0","score":-109,"nodes":78941,"depth":11,"wall":14.3987},"100":{"move":"36 31 0 0 0","score":-112,"nodes":188767,"depth":15,"wall":70.6767},"400":{"move":"36 31 0 0 0","score":-123,"nodes":1057112,"depth":20,"wall":318.11},"800":{"move":"36 31 0 0 0","score":-123,"nodes":2740224,"depth":20,"wall":800.515}},"scan":{"move":"27 22 0 0 0","score":-2.4,"nodes":4382670,"depth":21,"wall":800.9135690000448}}
RESULT {"group":"drop","id":31,"opt_white":true,"ply":62,"drop":184,"recorded":"43 39 0 0 0","score":-32,"searches":{"25":{"move":"30 25 0 0 0","score":-106,"nodes":76945,"depth":11,"wall":16.6876},"100":{"move":"30 25 0 0 0","score":-105,"nodes":271750,"depth":15,"wall":69.2982},"400":{"move":"30 25 0 0 0","score":-99,"nodes":969104,"depth":17,"wall":270.814},"800":{"move":"30 25 0 0 0","score":-107,"nodes":1959432,"depth":19,"wall":556.584}},"scan":{"move":"37 32 0 0 0","score":-1.43,"nodes":4231530,"depth":20,"wall":800.7087669999464}}
RESULT {"group":"drop","id":57,"opt_white":false,"ply":35,"drop":158,"recorded":"3 9 0 0 0","score":-125,"searches":{"25":{"move":"24 30 0 0 0","score":-118,"nodes":57280,"depth":11,"wall":15.3358},"100":{"move":"24 30 0 0 0","score":-112,"nodes":298885,"depth":15,"wall":76.9992},"400":{"move":"24 30 0 0 0","score":-119,"nodes":971012,"depth":18,"wall":286.882},"800":{"move":"24 30 0 0 0","score":-120,"nodes":2143436,"depth":20,"wall":564.48}},"scan":{"move":"24 30 0 0 0","score":-1.77,"nodes":3109008,"depth":19,"wall":803.2409199999506}}
RESULT {"group":"drop","id":137,"opt_white":false,"ply":49,"drop":147,"recorded":"13 18 0 0 0","score":-90,"searches":{"25":{"move":"23 29 0 0 0","score":-89,"nodes":117760,"depth":12,"wall":25.6556},"100":{"move":"12 18 0 0 0","score":-97,"nodes":118771,"depth":13,"wall":43.2202},"400":{"move":"12 18 0 0 0","score":-93,"nodes":404611,"depth":16,"wall":245.364},"800":{"move":"12 18 0 0 0","score":-104,"nodes":902223,"depth":19,"wall":673.655}},"scan":{"move":"23 29 0 0 0","score":-1.7,"nodes":3463203,"depth":20,"wall":801.2042540000266}}
RESULT {"group":"drop","id":58,"opt_white":false,"ply":57,"drop":145,"recorded":"15 20 0 0 0","score":-57,"searches":{"25":{"move":"15 20 0 0 0","score":-34,"nodes":75776,"depth":12,"wall":25.8843},"100":{"move":"15 20 0 0 0","score":-189,"nodes":196991,"depth":16,"wall":65.4002},"400":{"move":"15 20 0 0 0","score":-211,"nodes":869456,"depth":20,"wall":288.533},"800":{"move":"15 20 0 0 0","score":-206,"nodes":2403328,"depth":23,"wall":800.52}},"scan":{"move":"12 17 0 0 0","score":-4.55,"nodes":4336489,"depth":23,"wall":800.8853200000203}}
RESULT {"group":"drop","id":107,"opt_white":true,"ply":60,"drop":145,"recorded":"37 32 0 0 0","score":-19,"searches":{"25":{"move":"38 33 0 0 0","score":-30,"nodes":67282,"depth":11,"wall":18.846},"100":{"move":"38 33 0 0 0","score":-35,"nodes":182127,"depth":13,"wall":75.554},"400":{"move":"38 33 0 0 0","score":-18,"nodes":766982,"depth":16,"wall":249.53},"800":{"move":"38 33 0 0 0","score":-30,"nodes":2024733,"depth":20,"wall":706.653}},"scan":{"move":"43 39 0 0 0","score":-0.95,"nodes":3614942,"depth":20,"wall":802.0604999999819}}
RESULT {"group":"drop","id":39,"opt_white":true,"ply":60,"drop":138,"recorded":"48 43 0 0 0","score":-114,"searches":{"25":{"move":"49 43 0 0 0","score":-104,"nodes":47197,"depth":11,"wall":15.6492},"100":{"move":"49 43 0 0 0","score":-107,"nodes":207096,"depth":15,"wall":73.2314},"400":{"move":"48 43 0 0 0","score":-111,"nodes":898839,"depth":19,"wall":319.966},"800":{"move":"48 43 0 0 0","score":-116,"nodes":1603706,"depth":20,"wall":526.122}},"scan":{"move":"42 38 0 0 0","score":-3.15,"nodes":3338204,"depth":21,"wall":800.820983000051}}
RESULT {"group":"drop","id":2,"opt_white":true,"ply":64,"drop":125,"recorded":"42 37 0 0 0","score":8,"searches":{"25":{"move":"47 41 0 0 0","score":13,"nodes":60153,"depth":12,"wall":18.6691},"100":{"move":"47 41 0 0 0","score":13,"nodes":217396,"depth":14,"wall":70.0191},"400":{"move":"42 37 0 0 0","score":9,"nodes":1168384,"depth":17,"wall":400.464},"800":{"move":"42 37 0 0 0","score":8,"nodes":2156662,"depth":19,"wall":619.996}},"scan":{"move":"34 30 0 0 0","score":-0.45,"nodes":4336262,"depth":20,"wall":800.9612630000333}}
RESULT {"group":"drop","id":148,"opt_white":true,"ply":62,"drop":118,"recorded":"41 36 0 0 0","score":-149,"searches":{"25":{"move":"37 31 0 0 0","score":-124,"nodes":45155,"depth":11,"wall":20.0637},"100":{"move":"41 36 0 0 0","score":-124,"nodes":119428,"depth":12,"wall":47.4212},"400":{"move":"32 27 0 0 0","score":-211,"nodes":745218,"depth":14,"wall":302.341},"800":{"move":"37 31 0 0 0","score":-222,"nodes":1176597,"depth":15,"wall":477.804}},"scan":{"move":"32 27 0 0 0","score":-3.65,"nodes":4204863,"depth":20,"wall":801.1697419999564}}
RESULT {"group":"drop","id":165,"opt_white":true,"ply":42,"drop":112,"recorded":"32 27 0 0 0","score":8,"searches":{"25":{"move":"41 37 0 0 0","score":-17,"nodes":75289,"depth":11,"wall":19.7428},"100":{"move":"41 37 0 0 0","score":-20,"nodes":264645,"depth":15,"wall":72.9967},"400":{"move":"41 37 0 0 0","score":-28,"nodes":1367021,"depth":19,"wall":394.855},"800":{"move":"41 37 0 0 0","score":-23,"nodes":1981585,"depth":20,"wall":579.085}},"scan":{"move":"41 37 0 0 0","score":-0.54,"nodes":3965856,"depth":21,"wall":800.7330489999731}}
RESULT {"group":"control","id":83,"opt_white":false,"ply":15,"drop":2,"recorded":"21 26 0 0 0","score":21,"searches":{"25":{"move":"21 26 0 0 0","score":24,"nodes":49677,"depth":11,"wall":20.203},"100":{"move":"21 26 0 0 0","score":27,"nodes":360843,"depth":16,"wall":99.0723},"400":{"move":"21 26 0 0 0","score":17,"nodes":1369088,"depth":18,"wall":400.644},"800":{"move":"21 26 0 0 0","score":15,"nodes":1478160,"depth":19,"wall":443.155}},"scan":{"move":"19 24 0 0 0","score":0.11,"nodes":4189209,"depth":18,"wall":800.7205430000113}}
RESULT {"group":"control","id":109,"opt_white":true,"ply":32,"drop":-5,"recorded":"49 44 0 0 0","score":101,"searches":{"25":{"move":"49 44 0 0 0","score":110,"nodes":78723,"depth":12,"wall":22.3614},"100":{"move":"49 44 0 0 0","score":114,"nodes":266032,"depth":16,"wall":72.9877},"400":{"move":"49 44 0 0 0","score":101,"nodes":1134850,"depth":17,"wall":315.515},"800":{"move":"49 44 0 0 0","score":101,"nodes":1134850,"depth":17,"wall":324.868}},"scan":{"move":"46 41 0 0 0","score":1.04,"nodes":5511355,"depth":19,"wall":800.9753380000006}}
RESULT {"group":"control","id":43,"opt_white":false,"ply":47,"drop":-1,"recorded":"2 8 0 0 0","score":-104,"searches":{"25":{"move":"2 8 0 0 0","score":-93,"nodes":47037,"depth":10,"wall":14.5752},"100":{"move":"18 22 0 0 0","score":-99,"nodes":156316,"depth":13,"wall":65.0689},"400":{"move":"18 22 0 0 0","score":-108,"nodes":756582,"depth":16,"wall":337.268},"800":{"move":"18 22 0 0 0","score":-107,"nodes":1571616,"depth":18,"wall":656.556}},"scan":{"move":"3 8 0 0 0","score":-1.84,"nodes":3854008,"depth":20,"wall":801.8510429999992}}
RESULT {"group":"control","id":122,"opt_white":true,"ply":52,"drop":-2,"recorded":"41 36 0 0 0","score":-9,"searches":{"25":{"move":"31 26 0 0 0","score":4,"nodes":96256,"depth":12,"wall":25.9766},"100":{"move":"31 26 0 0 0","score":-7,"nodes":298725,"depth":15,"wall":79.8315},"400":{"move":"41 36 0 0 0","score":-5,"nodes":1395712,"depth":18,"wall":400.75},"800":{"move":"41 36 0 0 0","score":-6,"nodes":2798592,"depth":20,"wall":800.76}},"scan":{"move":"41 36 0 0 0","score":-0.18,"nodes":4348207,"depth":20,"wall":800.9662339999863}}
RESULT {"group":"control","id":67,"opt_white":false,"ply":13,"drop":1,"recorded":"7 12 0 0 0","score":6,"searches":{"25":{"move":"20 25 0 0 0","score":7,"nodes":66315,"depth":11,"wall":20.861},"100":{"move":"20 25 0 0 0","score":5,"nodes":364761,"depth":14,"wall":81.7767},"400":{"move":"20 25 0 0 0","score":-1,"nodes":1480738,"depth":19,"wall":350.785},"800":{"move":"20 25 0 0 0","score":5,"nodes":2273214,"depth":20,"wall":685.869}},"scan":{"move":"7 12 0 0 0","score":-0.02,"nodes":5047759,"depth":19,"wall":800.8643960000086}}
RESULT {"group":"control","id":96,"opt_white":true,"ply":20,"drop":1,"recorded":"44 39 0 0 0","score":1,"searches":{"25":{"move":"46 41 0 0 0","score":5,"nodes":75652,"depth":12,"wall":18.311},"100":{"move":"40 34 0 0 0","score":4,"nodes":386048,"depth":14,"wall":100.736},"400":{"move":"44 39 0 0 0","score":-3,"nodes":965809,"depth":17,"wall":268.358},"800":{"move":"44 39 0 0 0","score":-3,"nodes":2178185,"depth":20,"wall":589.385}},"scan":{"move":"44 39 0 0 0","score":-0.1,"nodes":5567393,"depth":18,"wall":801.0063419999938}}
RESULT {"group":"control","id":108,"opt_white":false,"ply":19,"drop":-3,"recorded":"8 13 0 0 0","score":26,"searches":{"25":{"move":"9 13 0 0 0","score":33,"nodes":95187,"depth":11,"wall":24.4895},"100":{"move":"9 13 0 0 0","score":24,"nodes":223306,"depth":13,"wall":57.7607},"400":{"move":"8 13 0 0 0","score":31,"nodes":1404350,"depth":19,"wall":384.947},"800":{"move":"8 13 0 0 0","score":31,"nodes":2919424,"depth":19,"wall":800.561}},"scan":{"move":"17 21 0 0 0","score":0.09,"nodes":3745864,"depth":18,"wall":800.7987880000087}}
RESULT {"group":"control","id":164,"opt_white":true,"ply":22,"drop":0,"recorded":"47 42 0 0 0","score":-93,"searches":{"25":{"move":"47 42 0 0 0","score":-100,"nodes":63377,"depth":11,"wall":18.1925},"100":{"move":"47 42 0 0 0","score":-97,"nodes":183406,"depth":14,"wall":63.9184},"400":{"move":"47 42 0 0 0","score":-95,"nodes":793241,"depth":18,"wall":256.343},"800":{"move":"47 42 0 0 0","score":-93,"nodes":2429795,"depth":21,"wall":679.43}},"scan":{"move":"41 36 0 0 0","score":-1.29,"nodes":4798745,"depth":18,"wall":800.5371020000212}}
RESULT {"group":"control","id":118,"opt_white":true,"ply":56,"drop":3,"recorded":"46 41 0 0 0","score":-137,"searches":{"25":{"move":"40 34 0 0 0","score":-129,"nodes":80340,"depth":13,"wall":19.8101},"100":{"move":"39 33 0 0 0","score":-125,"nodes":187142,"depth":14,"wall":54.1249},"400":{"move":"39 33 0 0 0","score":-143,"nodes":1288090,"depth":20,"wall":342.859},"800":{"move":"36 31 0 0 0","score":-144,"nodes":2018348,"depth":21,"wall":579.868}},"scan":{"move":"39 33 0 0 0","score":-2.88,"nodes":4729167,"depth":25,"wall":801.0724970000069}}
RESULT {"group":"control","id":134,"opt_white":false,"ply":29,"drop":10,"recorded":"8 13 0 0 0","score":5,"searches":{"25":{"move":"11 17 0 0 0","score":5,"nodes":70878,"depth":12,"wall":20.322},"100":{"move":"11 17 0 0 0","score":9,"nodes":370688,"depth":15,"wall":100.775},"400":{"move":"11 17 0 0 0","score":2,"nodes":821819,"depth":16,"wall":227.159},"800":{"move":"11 17 0 0 0","score":0,"nodes":2001144,"depth":18,"wall":561.849}},"scan":{"move":"1 7 0 0 0","score":-0.36,"nodes":4309003,"depth":18,"wall":800.6511199999977}}
RESULT {"group":"control","id":166,"opt_white":false,"ply":51,"drop":5,"recorded":"14 19 0 0 0","score":8,"searches":{"25":{"move":"14 19 0 0 0","score":18,"nodes":70528,"depth":12,"wall":25.5408},"100":{"move":"14 19 0 0 0","score":15,"nodes":158343,"depth":13,"wall":75.7376},"400":{"move":"14 19 0 0 0","score":9,"nodes":590348,"depth":15,"wall":227.55},"800":{"move":"14 19 0 0 0","score":2,"nodes":2130154,"depth":16,"wall":733.47}},"scan":{"move":"8 12 0 0 0","score":-0.25,"nodes":5118232,"depth":19,"wall":801.0409909999794}}
RESULT {"group":"control","id":159,"opt_white":false,"ply":21,"drop":-2,"recorded":"4 9 0 0 0","score":81,"searches":{"25":{"move":"4 9 0 0 0","score":88,"nodes":101354,"depth":11,"wall":21.7019},"100":{"move":"10 14 0 0 0","score":84,"nodes":233554,"depth":12,"wall":72.9334},"400":{"move":"4 9 0 0 0","score":82,"nodes":1213731,"depth":17,"wall":343.509},"800":{"move":"4 9 0 0 0","score":86,"nodes":1724573,"depth":18,"wall":497.589}},"scan":{"move":"10 14 0 0 0","score":0.91,"nodes":4662882,"depth":18,"wall":801.7186129999914}}

```
