import argparse, hashlib, json
from pathlib import Path
from collections import Counter, defaultdict
from fractions import Fraction
from score import engine, read_targets, canon
from pedagogy.game import parse_fen
from research.mtdp.decision_equivalence.fmjd_export import position_record
from research.mtdp.decision_equivalence.action_relative_archive import describe,coords
from research.mtdp.successor_audit import _action_key
BASE=('L','LCB','Q','R1','R2','R3')
LOCAL=('R1','R2','R3')
PART=('A','R1','R2','R3')
METHODS=('legal','random',*BASE,*('partial_'+m for m in PART))
def read(p):
    return [json.loads(x) for x in Path(p).read_text().splitlines()]
def write(p,rows):
    Path(p).write_text(''.join(canon(row)+'\n' for row in rows))
def structure(rows):
    e=engine()
    for row in rows:
        s=parse_fen(row['fen'])
        moves=sorted(e.legal_moves(s),key=_action_key)
        actions=[_action_key(m) for m in moves]
        assert actions and len(set(actions))==len(actions)
        flags=[]
        if len(actions)<2: flags.append('forced')
        if s.white_kings or s.black_kings: flags.append('king')
        if any(m.captures for m in moves): flags.append('capture')
        if any(m.promotion for m in moves): flags.append('promotion')
        keys={}
        if not flags:
            r=position_record(s,row['game_id'],e)
            t=s.turn
            norm=lambda a:a if t=='white' else 51-a
            board={coords(norm(a)):symbol for symbol,ss in (
                ('M',s.white_men if t=='white' else s.black_men),
                ('O',s.black_men if t=='white' else s.white_men)) for a in ss}
            moves_ab=[tuple(map(norm,m.path)) for m in moves]
            for m in ('L','LCB','Q'): keys[m]=[canon(r['signatures'][m]),*map(canon,actions)]
            for m in LOCAL:
                keys[m]=[canon(describe(board,a,b,int(m[-1]))) for a,b in moves_ab]
            keys['A']=list(map(canon,moves_ab))
        yield {**row,'actions':actions,'fallback':flags,'keys':keys}
def full(row,m):
    k=row['keys'][m]
    if m in LOCAL:
        if len(set(k))!=len(k):return None
        return ('local',tuple(sorted(k))),k
    return (k[0],tuple(k[1:])),k[1:]
def index(ref, scores):
    I={m:defaultdict(lambda:defaultdict(list)) for m in BASE}
    J={m:defaultdict(list) for m in PART}
    for r in ref:
        if r['fallback']:continue
        x=scores[r['fen']]
        if None in x:continue
        mx=max(x)
        avg=Fraction(sum(x),len(x))
        for m in BASE:
            f=full(r,m)
            if f:
                k,act=f
                for a,v in zip(act,x,strict=True): I[m][k][a].append(v-mx)
        for m in PART:
            act=r['keys'][m]
            c=Counter(act)
            for a,v in zip(act,x,strict=True):
                if c[a]==1:J[m][a].append((r['opening_family_sha256'],v-avg))
    return ({m:{k:{a:Fraction(sum(v),len(v)) for a,v in dic.items()}
             for k,dic in d.items()} for m,d in I.items()},
            {m:{k:sum(v for _,v in vals)/len(vals) for k,vals in d.items()
                if len({g for g,_ in vals})>=2} for m,d in J.items()})
def fens(rows):
    assert len({r['fen'] for r in rows})==len(rows)
    return {r['fen']:r for r in rows}
def scoremap(expected,actual):
    exp=fens(expected); got=fens(actual); assert set(exp)==set(got)
    outcome={}
    for fen,r in exp.items():
        s=got[fen]
        assert all(r[k]==s[k] for k in ('fen','game_id','partition','opening_family_sha256','opening_id','ply'))
        assert r['actions']==[a for a,_,_ in s['actions']]
        outcome[fen]=[v for _,v,_ in s['actions']]
    return outcome
def dense(vec):
    d={v:i for i,v in enumerate(sorted(set(vec)))}
    return [d[v] for v in vec]
def rank(test,I,J):
    for r in test:
        n=len(r['actions'])
        legal=list(range(n,0,-1))
        rand=[hashlib.sha256(canon(['q2-v1-control',r['fen'],a]).encode()).hexdigest() for a in r['actions']]
        preds={'legal':legal,'random':dense(rand)}
        matches={}
        for m in BASE:
            f=None if r['fallback'] else full(r,m)
            d={} if f is None else I[m].get(f[0],{})
            matches[m]=n if d else 0
            preds[m]=dense([d[a] for a in f[1]]) if d else legal
        for m in PART:
            act=r['keys'].get(m,[])
            c=Counter(act)
            hits=[c[a]==1 and a in J[m] for a in act]
            k='partial_'+m
            matches[k]=sum(hits)
            preds[k]=dense([J[m][a] if h else 0 for a,h in zip(act,hits,strict=True)]) if any(hits) else legal
        yield {**{k:v for k,v in r.items() if k!='keys'},'predictions':preds,'matches':matches}
def stats(rows):
    outcome={}
    for part in ('reference','test'):
        rr=[r for r in rows if r['partition']==part]
        elig=[r for r in rr if not r['fallback']]
        outcome[part]={'positions':len(rr),'actions':sum(len(r['actions']) for r in rr),
             'eligible':len(elig),'eligible_gt3':sum(len(r['actions'])>3 for r in elig),
             'flags':dict(Counter(x for r in rr for x in r['fallback'])),
             'fallback':len(rr)-len(elig),'compressed':{}}
        for m in BASE:
            f=[full(r,m) for r in elig]
            keys={v[0] for v in f if v}
            outcome[part]['compressed'][m]={'full_indexable':sum(v is not None for v in f),
                                           'distinct_indexable':len(keys),
                                           'identities_saved':sum(v is not None for v in f)-len(keys)}
    ref=[r for r in rows if r['partition']=='reference' and not r['fallback']]
    test=[r for r in rows if r['partition']=='test' and not r['fallback']]
    outcome['potential_match']={}
    for m in BASE:
        ix={f[0] for r in ref if (f:=full(r,m))}
        matches=[r for r in test if (f:=full(r,m)) and f[0] in ix]
        outcome['potential_match'][m]={'positions':len(matches),'gt3':sum(len(r['actions'])>3 for r in matches),
           'families':len({r['opening_family_sha256'] for r in matches})}
    return outcome
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('stage',choices=['structure','rank'])
    p.add_argument('structure')
    p.add_argument('scores',nargs='?')
    p.add_argument('predictions',nargs='?')
    a=p.parse_args()
    if a.stage=='structure':
        rows=list(structure(read_targets()))
        write(a.structure,rows)
        print(canon(stats(json.loads(canon(rows)))))
    else:
        rows=read(a.structure)
        ref=[r for r in rows if r['partition']=='reference']
        test=[r for r in rows if r['partition']=='test']
        assert len(ref)==1500 and len(test)==1497
        assert {r['opening_family_sha256'] for r in ref}.isdisjoint(r['opening_family_sha256'] for r in test)
        write(a.predictions,rank(test,*index(ref,scoremap(ref,read(a.scores)))))
