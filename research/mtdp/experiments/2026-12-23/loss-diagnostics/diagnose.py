"""Descriptive diagnostic, not counterfactual evaluation. Original completed 100ms tournament only."""
import json,collections,statistics,math,sys
from pathlib import Path
P=Path(__file__).resolve().parent
src=P.parent/'elo_400'
pool=json.loads((src/'openings.json').read_text())
games=[json.loads(line) for p in sorted(src.glob('games_*.jsonl')) for line in p.read_text().splitlines()]
assert len(games)==400==len({(g['id'],g['opt_white']) for g in games})
def parse(fen):
    trait,*s=fen.split(':')
    board={}
    for side in s:
        for v in side[1:].split(','):
            if not v: continue
            k=v.startswith('K')
            sq=int(v[1:] if k else v)
            assert sq not in board and 1<=sq<=50
            board[sq]=(side[0],k)
    return trait,board
def fen(trait,b):
    return trait+':'+':'.join(c+','.join(('K' if k else '')+str(s) for s,(x,k) in sorted(b.items()) if x==c) for c in ('W','B'))
def norm(s): return max(-300,min(300,s))
def phase(n):return 'early>24' if n>24 else 'mid13-24' if n>12 else 'end<=12'
def scores(g):
    trait,b=parse(pool[g['id']]['state'].split()[-1])
    seq={'opt':[],'base':[]}
    allmoves=[]
    for j,m in enumerate(g['moves']):
        arm,move,n,d,sc,wall,cpu,stop=m
        f,t,ncap,prom,mask=map(int,move.split())
        assert arm==('opt' if (trait=='W')==g['opt_white'] else 'base')
        assert b[f][0]==trait
        caps=[sq for sq in range(1,51) if mask>>(sq-1)&1]
        assert len(caps)==ncap and all(sq in b and b[sq][0]!=trait for sq in caps)
        assert f==t or t not in b
        own=sum(c==trait for c,k in b.values())
        own_k=sum(c==trait and k for c,k in b.values())
        opp_k=sum(c!=trait and k for c,k in b.values())
        item=dict(ply=j,fen=fen(trait,b),move=move,score=sc,depth=d,nodes=n,wall=wall,stop=stop,
                  phase=phase(len(b)),pieces=len(b),own=own,opp=len(b)-own,own_k=own_k,opp_k=opp_k,
                  cap=ncap,prom=prom,king=b[f][1])
        seq[arm].append(item);allmoves.append(item)
        c,k=b.pop(f)
        for sq in caps:del b[sq]
        b[t]=(c,k or bool(prom))
        trait='B' if trait=='W' else 'W'
    assert (trait,b)==parse(g['final_state'].split()[-1]), (g['id'],g['opt_white'])
    return seq,allmoves
def analyze(g,arm,rows,allmoves):
    result=g['score'] if arm=='opt' else 1-g['score']
    # two consecutive assessments below threshold, not an asserted blunder.
    bad=next((i for i in range(len(rows)-1) if rows[i]['score']<=-150 and rows[i+1]['score']<=-150),None)
    lastok=None
    if bad is not None:
        lastok=next((i for i in range(bad-1,-1,-1) if rows[i]['score']>=-50),None)
    flash=next((i for i in range(1,len(rows)-1) if rows[i-1]['score']>=-50 and rows[i]['score']<=-150 and rows[i+1]['score']<=-150),None)
    # candidate position is last competitive turn before the first sustained deficit.
    pivot=None
    if lastok is not None:
        p=rows[lastok];q=rows[bad]
        reply=allmoves[p['ply']+1] if p['ply']+1<len(allmoves) else None
        pivot=dict(id=g['id'],opt_white=g['opt_white'],arm=arm,result=result,
                   pre=p,crisis=q,turn_gap=bad-lastok,reply=reply)
    return dict(result=result,first_score=rows[0]['score'],bad=bad is not None,flash=flash is not None,
                healthy=lastok is not None,lead=any(x['score']>=100 and x['score']<29936 for x in rows[:bad] if True) if bad is not None else False,
                first_deficit_phase=rows[bad]['phase'] if bad is not None else None,
                first_deficit_ply=rows[bad]['ply'] if bad is not None else None,
                late=any(x['wall']>150 for x in rows),
                pivot_late=pivot is not None and pivot['pre']['wall']>150,
                crisis_mate=bad is not None and rows[bad]['score']<-29936,
                recovered=bad is not None and any(x['score']>=-50 for x in rows[bad+2:]),
                pivot=pivot)
summ={a:collections.defaultdict(list) for a in ('opt','base')}
allpiv=[]
for g in games:
    seq,allmoves=scores(g)
    for arm,rows in seq.items():
        a=analyze(g,arm,rows,allmoves)
        summ[arm][a['result']].append(a)
        if a['pivot']:allpiv.append(a['pivot'])
print('VALIDATED',len(games),'games',sum(g['plies'] for g in games),'plies; FEN replay matches final board and turn')
for arm in ('opt','base'):
    for result,arr in sorted(summ[arm].items()):
        count=collections.Counter()
        for a in arr:
            for k in ('bad','flash','healthy','lead','late','pivot_late','crisis_mate','recovered'):
                count[k]+=a[k]
            count['initial<=-150']+=a['first_score']<=-150
            if a['first_deficit_phase']:count['phase:'+a['first_deficit_phase']]+=1
            if a['pivot']:
                p=a['pivot']['pre'];rep=a['pivot']['reply'];count['pivotphase:'+p['phase']]+=1
                count['pivot_has_king']+=p['own_k']>0
                count['pivot_opponent_has_king']+=p['opp_k']>0
                count['pivot_capture']+=p['cap']>0
                count['reply_multi_capture']+=rep is not None and rep['cap']>=2
                count['reply_promotion']+=rep is not None and bool(rep['prom'])
                count['gap1']+=a['pivot']['turn_gap']==1
                count['gap1_reply_multi']+=a['pivot']['turn_gap']==1 and rep is not None and rep['cap']>=2
        print(arm,result,len(arr),dict(count))
        if count['bad']:print('median first deficit ply',statistics.median(a['first_deficit_ply'] for a in arr if a['bad']))
byid=collections.defaultdict(list)
for g in games:byid[g['id']].append(g)
print('opening paired composite',dict(collections.Counter(tuple(sorted(x['score'] for x in v)) for v in byid.values())))
# Preserve every candidate + controls. Discovery only; freeze criterion before independent tournament analysis.
(P/'pivots.json').write_text(json.dumps(allpiv,indent=2))
# Prioritize isolated sudden transitions with an actual previously competitive turn.
cand=[a for a in allpiv if a['arm']=='opt' and a['result']==0 and a['turn_gap']==1]
cand.sort(key=lambda a:(- (norm(a['pre']['score'])-norm(a['crisis']['score'])),a['id']))
# one opening per sample, diversify phases before any deeper search
initial=[]
for ph in ('early>24','mid13-24','end<=12'):
    initial.extend([a for a in cand if a['pre']['phase']==ph][:8])
(P/'shortlist.json').write_text(json.dumps(initial,indent=2))
print('shortlist n',len(initial))
for a in initial:
    p=a['pre'];q=a['crisis'];r=a['reply'];print(a['id'],a['opt_white'],p['ply'],p['phase'],p['score'],q['score'],'move',p['move'],'reply',r['move'],'depth',p['depth'],'time',round(p['wall'],2))
