# Analyse exhaustive des 300 défaites RC2–Scan

Protocole fixé le 25 décembre 2026 avant le balayage complet. Source : tournoi final 400/400, 300 défaites, 18 621 décisions Jass, [référence](rc2-scan-400-final.md). Mêmes moteurs, poids, ouvertures et historiques, empreintes vérifiées. CPU d'analyse AMD EPYC 7763 (distinct du tournoi). Pas de changement des poids ni de production.

1. Rejouer chaque partie avec le moteur gelé et contrôler la position finale. Identifier les coups forcés, puis rechercher chacun des autres états avec Scan 3.1 à 100 ms nominaux, book/bitbases désactivés, un thread et nouvelle partie avant chaque recherche.
2. Pour chaque désaccord, forcer le coup joué et le coup préféré par Scan : évaluer les deux enfants à 100 ms chacun et traiter la différence (du point de vue du joueur racine); ordre alterné déterministe. Une évaluation sans nœud/profondeur est non évaluable, jamais zéro. Un accord n'est pas preuve d'optimalité. Les scores Scan ne sont pas un oracle; un contraste à horizons différents n'est qu'un diagnostic.
3. Après les 300, sélectionner par partie le premier écart positif >=0,50 pion et le plus grand écart, et confirmer les contrastes en recherches plus longues (400 et 1200 ms), puis Jass profond pour distinguer erreurs d'horizon, d'évaluation et cas indéterminés. Inclure témoins tirés des 100 non-défaites pour mesurer exposition aux motifs, sans conclure causalement. Classer notamment phase, matériel, captures, promotion, mobilité/structure, risque de combinaison à plusieurs coups et gestion du temps. Compter aussi cas forcés, invalides, déjà compromis; normaliser par nombre d'occasions et par partie. Rapporter CI par ouverture et biais de sélection. Ne pas utiliser les nouvelles ouvertures pour retuner la calibration WDL gelée avant son test indépendant.

## Script stage 1
```python
"""Frozen first-pass benchmark: analyse every Jass decision in every loss.
Scan root and independent forced children (same nominal 100ms).
Forced single moves counted but not considered a choice. Exact history and legality via frozen engine.
"""
import json, os, sys, time, random, fcntl, traceback
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import match as m
P=Path(__file__).resolve().parent
MS=100
CORES=[2,3,6,7]
m.MS=MS
def load():
    gs=[json.loads(l) for f in ('games_2.jsonl','games_3.jsonl') for l in open(f)]
    assert len(gs)==400 and len({(g['id'],g['opt_white']) for g in gs})==400
    losses=[g for g in gs if g['score']==0]
    assert len(losses)==300
    random.Random(20261225).shuffle(losses)
    return losses,{o['id']:o for o in json.load(open('openings.json'))}
def eval_scan(b,initial,hist):
    b.send('new-game')
    a,n,d,s,wall,cpu,lines=b.search(initial,hist)
    return dict(move=a,nodes=n,depth=d,score=s,wall=wall,cpu=cpu,
                pv=next((x for x in reversed(lines) if ' pv=' in x),''))
def orient(e):
    return -e['score'] if e['nodes']>0 and e['depth']>0 else None
def scan_game(a,b,g,o):
    state=a.send(f"OPEN {o['seed']} {o['plies']}")
    assert state==o['state']
    h=[];initial=m.hubpos(state.split()[6]);res=[]
    for ply,move in enumerate(g['moves']):
        arm,played,n,d,sc,wall,cpu,extra=move
        assert state.split()[3]=='-'
        legal=a.send('LEGAL').split(' ; ')[1:]
        assert played in legal,(g['id'],ply,played,legal)
        if arm=='opt':
            fen=state.split()[6]
            row=dict(ply=ply,fen=fen,played=played,legal_count=len(legal),jass_score=sc,jass_depth=d,jass_nodes=n,
                     jass_wall=wall,jass_stop=extra['stop_reason'],status='forced' if len(legal)==1 else 'pending')
            if len(legal)>1:
                root=eval_scan(b,initial,h);row['root']=root
                try:
                    best=m.resolve(root['move'],legal)
                except RuntimeError as err:
                    row.update(status='unresolved',error=str(err))
                else:
                    row['best']=best
                    if best==played: row.update(status='agree',delta=0)
                    else:
                        # Independent child searches; identical move-time for both, exact same historical root.
                        ee={}
                        order=[('played',played),('best',best)]
                        if (g['id']+ply)%2:order.reverse()
                        for k,mm in order:ee[k]=eval_scan(b,initial,h+[m.hubmove(mm)])
                        row['children']=ee
                        q0,q1=orient(ee['played']),orient(ee['best'])
                        if q0 is None or q1 is None: row['status']='no_score'
                        else: row.update(status='compared',delta=q1-q0)
            res.append(row)
        h.append(m.hubmove(played))
        state=a.send('MOVE '+played)
    assert state==g['final_state'],(state,g['final_state'])
    return dict(id=g['id'],white=g['opt_white'],result=g['result'],plies=g['plies'],group=o['group'],rows=res)
def worker(core,gs,oo,smoke=False):
    a=m.Jass(core);b=m.Scan(core)
    try:
        if smoke:
            r=scan_game(a,b,gs[0],oo[gs[0]['id']]);print('SMOKE',core,r['id'],len(r['rows']),{s:sum(x['status']==s for x in r['rows']) for s in set(x['status'] for x in r['rows'])},flush=True);return
        path=P/f'losses_{core}.jsonl'
        done=set()
        if path.exists():
            for line in path.read_text().splitlines():
                r=json.loads(line);key=(r['id'],r['white']);assert key not in done;done.add(key)
        with path.open('a',buffering=1) as f:
            for g in gs:
                if (g['id'],g['opt_white']) in done: continue
                r=scan_game(a,b,g,oo[g['id']])
                f.write(json.dumps(r,separators=(',',':'))+'\n');f.flush();os.fsync(f.fileno())
                done.add((g['id'],g['opt_white']))
                print('GAME',core,len(done),len(gs),g['id'],g['opt_white'],len(r['rows']),flush=True)
    finally:a.close();b.close()
def main():
    losses,oo=load()
    if '--smoke' in sys.argv:worker(2,losses,oo,True);return
    lock=open(P/'analysis.lock','w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    with ThreadPoolExecutor(len(CORES)) as ex:
        fs=[ex.submit(worker,c,losses[i::len(CORES)],oo) for i,c in enumerate(CORES)]
        for f in fs:f.result()
    print('COMPLETE',flush=True)
if __name__=='__main__':main()
```
