# Analyse Scan des 300 défaites : confirmation et témoins

Protocole fixé avant la fin du balayage des pertes, le 25 décembre à 09h00. Le premier écran de 100ms n'est pas une vérité terrain. Confirmer pour chaque partie le premier écart positif ≥0,50, le maximum positif (même inférieur à 0,50 si seul signal), et, en plus, le premier écart non mate ≥0,50 sur position dont le score racine Scan ≥−1,50 (pour ne pas limiter le diagnostic aux pertes déjà acquises). Dédoublonner par partie et demi-coup; rapporter chaque catégorie séparément, ne pas interpréter le maximum comme exemple typique. Avancer les réponses forcées des deux enfants, avec l'historique exact et la parité, jusqu'à la première bifurcation ou terminal; scores terminaux catégoriels seulement. Les cas sans profondeur/nœud ne sont pas assimilés à zéro. Scan 400 et 1200ms, Jass 1200ms à historique identique, score orienté à la racine; évidence comparative, pas vérité ni preuve causale. Comparer les 100 parties non perdues via protocole identique à 100ms. Rapport avec dénominateurs par type de coup et phase, scores mate séparés, bootstrap par ouverture et exemples contrastés. Pas de production ni poids. 

## deepen.py
```python
"""Stage 2: choose first >=0.5 and max positive contrast per game, plus first nonmate
contrast >=0.5 while Scan root >= -1.5, so mate-only maxima don't mask earlier choice.
Each child is reconstructed in the original history; forced moves advance until branching.
Compare cold Scan 400/1200ms and cold Jass 1200ms. Sign is root perspective.
No artificial numeric scores for terminal outcomes or missing values.
"""
import analyze as a
import match as m
import json, random, os, sys, fcntl
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P=a.P
def load():
    gs=[json.loads(l) for f in ('games_2.jsonl','games_3.jsonl') for l in open(f)]
    ds=[json.loads(l) for f in sorted(P.glob('losses_*.jsonl')) for l in open(f)]
    assert len(ds)==300 and len({(d['id'],d['white']) for d in ds})==300
    games={(g['id'],g['opt_white']):g for g in gs}
    pool={o['id']:o for o in json.load(open('openings.json'))}
    cases=[]
    for d in ds:
        rows=[r for r in d['rows'] if r['status']=='compared' and r['delta']>0]
        if not rows:continue
        selected={}
        def add(row,label):
            if row is not None:
                selected.setdefault(row['ply'],dict(row=row,labels=[]))['labels'].append(label)
        add(next((r for r in rows if r['delta']>=.5),None),'first_half_pawn')
        add(max(rows,key=lambda r:r['delta']),'maximum')
        add(next((r for r in rows if r['delta']>=.5 and r['root']['score']>=-1.5 and all(abs(e['score'])<90 for e in r['children'].values())),None),'first_nonmate_playable')
        for v in selected.values():
            cases.append(dict(id=d['id'],white=d['white'],group=d['group'],**v))
    cases.sort(key=lambda c:(c['id'],c['white'],c['row']['ply']))
    random.Random(20261226).shuffle(cases)
    return cases,games,pool
def prepare(j,g,o,row,mm):
    state=j.send(f"OPEN {o['seed']} {o['plies']}");assert state==o['state']
    h=[]
    for move in g['moves'][:row['ply']]:
        h.append(m.hubmove(move[1]));state=j.send('MOVE '+move[1])
    assert state.split()[6]==row['fen']
    assert mm in j.send('LEGAL').split(' ; ')[1:]
    state=j.send('MOVE '+mm);h.append(m.hubmove(mm));sign=-1;forced=0
    while state.split()[3]=='-' and int(state.split()[4])==1:
        mm2=j.send('LEGAL').split(' ; ')[1];state=j.send('MOVE '+mm2);h.append(m.hubmove(mm2));sign=-sign;forced+=1
    return state,h,sign,forced
def jass_search(j,ms,sign):
    r=j.send(f'SEARCH {ms}').split()
    assert r[0]=='BEST' and len(r)==12
    n,d,sc=int(r[6]),int(r[7]),int(r[8])
    return dict(move=' '.join(r[1:6]),nodes=n,depth=d,raw_score=sc,q=sign*sc/100 if n and d else None,wall=float(r[9]),cpu=float(r[10]),stop=int(r[11]))
def evaluate(j,s,c,g,o):
    row=c['row']; out=dict(id=c['id'],white=c['white'],group=c['group'],ply=row['ply'],labels=c['labels'],fen=row['fen'],delta100=row['delta'],root100=row['root']['score'],played=row['played'],best=row['best'],results={})
    keys=['played','best']; 
    if (c['id']+row['ply'])%2:keys.reverse()
    for k in keys:
        mm=row[k];state,h,sign,forced=prepare(j,g,o,row,mm)
        r=dict(state=state,forced=forced,sign=sign,terminal=state.split()[3]);out['results'][k]=r
        if r['terminal']!='-':continue
        initial=m.hubpos(o['state'].split()[6])
        for ms in (400,1200):
            # m.MS shared across threads; do not mutate global during calls.
            t=scan_search(s,initial,h,ms)
            t['q']=sign*t['score'] if t['nodes'] and t['depth'] else None
            r[f'scan{ms}']=t
        r['jass1200']=jass_search(j,1200,sign)
    return out
def scan_search(s,initial,h,ms):
    import time,shlex
    s.send('new-game');t0=time.monotonic();c0=s.cpu()
    s.send('pos pos='+initial+(' moves="'+ ' '.join(h)+'"' if h else ''))
    s.send(f'level depth=64 move-time={ms/1000}');s.send('go think');lines=s.wait('done')
    wall=1000*(time.monotonic()-t0);cpu=s.cpu()-c0
    final=dict(t.split('=',1) for t in shlex.split(lines[-1])[1:] if '=' in t);info={}
    for l in lines[:-1]:
        if l.startswith('info '):info.update(t.split('=',1) for t in shlex.split(l)[1:] if '=' in t)
    return dict(move=final.get('move'),nodes=int(info.get('nodes',0)),depth=int(info.get('depth',0)),score=float(info.get('score',0)),wall=wall,cpu=cpu,pv=info.get('pv',''))
def worker(core,cs,games,pool):
    j=m.Jass(core);s=m.Scan(core)
    try:
        path=P/f'deep_{core}.jsonl';done=set()
        if path.exists():
            for line in path.read_text().splitlines():
                r=json.loads(line);done.add((r['id'],r['white'],r['ply']))
        with path.open('a',buffering=1) as f:
            for c in cs:
                key=(c['id'],c['white'],c['row']['ply'])
                if key in done:continue
                r=evaluate(j,s,c,games[c['id'],c['white']],pool[c['id']])
                f.write(json.dumps(r,separators=(',',':'))+'\n');f.flush();os.fsync(f.fileno())
                done.add(key);print('DEEP',core,len(done),len(cs),key,flush=True)
    finally:j.close();s.close()
def main():
    cs,gs,oo=load()
    print('CASES',len(cs),'games',len({(c['id'],c['white']) for c in cs}),flush=True)
    lock=open(P/'deep.lock','w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    with ThreadPoolExecutor(4) as ex:
        fs=[ex.submit(worker,c,cs[i::4],gs,oo) for i,c in enumerate(a.CORES)]
        for f in fs:f.result()
    print('DEEP COMPLETE',flush=True)
if __name__=='__main__':main()
```
## controls.py
```python
"""Equivalent 100ms first-pass analysis of all 100 non-loss controls."""
import analyze as a
import match as m
import json,random,os,fcntl
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
P=a.P
def worker(core,gs,oo):
    j=m.Jass(core);s=m.Scan(core)
    try:
        path=P/f'controls_{core}.jsonl';done=set()
        if path.exists():
            for line in path.read_text().splitlines():
                r=json.loads(line);done.add((r['id'],r['white']))
        with path.open('a',buffering=1) as f:
            for g in gs:
                if (g['id'],g['opt_white']) in done:continue
                r=a.scan_game(j,s,g,oo[g['id']]);r['score']=g['score']
                f.write(json.dumps(r,separators=(',',':'))+'\n');f.flush();os.fsync(f.fileno())
                done.add((g['id'],g['opt_white']));print('CTRL',core,len(done),len(gs),g['id'],g['opt_white'],flush=True)
    finally:j.close();s.close()
if __name__=='__main__':
    gs=[json.loads(l) for f in ('games_2.jsonl','games_3.jsonl') for l in open(f)]
    gs=[g for g in gs if g['score']!=0];assert len(gs)==100
    random.Random(20261227).shuffle(gs)
    oo={o['id']:o for o in json.load(open('openings.json'))}
    lock=open(P/'controls.lock','w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    with ThreadPoolExecutor(4) as ex:
        fs=[ex.submit(worker,c,gs[i::4],oo) for i,c in enumerate(a.CORES)]
        for f in fs:f.result()
    print('CONTROL COMPLETE',flush=True)
```
