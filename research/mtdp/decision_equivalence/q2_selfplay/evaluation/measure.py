import argparse, hashlib, json, math, random, statistics
from collections import Counter,defaultdict
from itertools import combinations
from pathlib import Path
from rank import METHODS,BASE,canon,read,scoremap
from research.mtdp.decision_equivalence.topk_tie_bounds import topk_tie_bounds
CTR=('L','LCB','legal','random')
SEED=20261205
NBOOT=5000
def avg(x):
    return statistics.mean(x) if x else None
def qtl(s,q):
    return s[math.floor(q*(len(s)-1))] if s else None
def groups(rows):
    c=Counter(r['opening_family_sha256'] for r in rows)
    n=sum(c.values())
    return {'families':len(c),'effective_families':n*n/sum(v*v for v in c.values()) if n else 0,
            'max_family_share':max(c.values())/n if n else None}
def score_health(rows):
    depth=Counter(d for r in rows for _,_,d in r['actions'])
    return {'positions':len(rows),'actions':sum(depth.values()),
            'missing_positions':sum(any(v is None for _,v,_ in r['actions']) for r in rows),
            'action_depth_counts':{str(k):v for k,v in sorted(depth.items(),key=lambda x:str(x[0]))}}
def coverage(ranks):
    eligible=[r for r in ranks if not r['fallback']]
    res={}
    for m in BASE+('partial_A','partial_R1','partial_R2','partial_R3'):
        anymatch=[r for r in eligible if r['matches'][m]]
        full=[r for r in anymatch if r['matches'][m]==len(r['actions'])]
        res[m]={'any_positions':len(anymatch),'all_positions':len(full),
                 'matched_actions':sum(r['matches'][m] for r in anymatch),
                 'n_actions':sum(len(r['actions']) for r in eligible),**groups(anymatch)}
    return res
def metrics(v,p):
    assert len(v)==len(p) and len(v)>1
    k=min(3,len(v)); opt=max(v)
    pick=sorted(range(len(v)),key=lambda i:(-p[i],i))
    first=v[pick[0]]
    b=topk_tie_bounds(dict(enumerate(v)),dict(enumerate(p)),k)
    pairs=[]
    for i,j in combinations(range(len(v)),2):
        if v[i]!=v[j]:
            pairs.append(0.5 if p[i]==p[j] else float((v[i]>v[j])==(p[i]>p[j])))
    return dict(top1=float(first==opt),best_in_top3=float(any(v[i]==opt for i in pick[:k])),
                recall_lo=b['recall_lower'],recall_hi=b['recall_upper'],
                regret=opt-first,ordinary_regret=opt-first if -8000<=first<=opt<=8000 else None,
                severe=float(opt>=-8000 and first < -8000),concordance=avg(pairs))
def aggregate(rows):
    if not rows:return None
    d={k:avg([x[k] for x in rows if x[k] is not None]) for k in rows[0]}
    d['ordinary_n']=sum(x['ordinary_regret'] is not None for x in rows)
    d['regret_p95']=qtl(sorted(x['regret'] for x in rows),0.95)
    return d
def interval(data,a,b,key):
    acc=defaultdict(list)
    for r,row in data:
        i,j=row[a][key],row[b][key]
        if i is not None and j is not None:acc[r['opening_family_sha256']].append(i-j)
    blocks=[(sum(acc[g]),len(acc[g])) for g in sorted(acc)]
    if not blocks:return None
    rng=random.Random(SEED)
    values=[]
    for _ in range(NBOOT):
        draw=rng.choices(blocks,k=len(blocks))
        values.append(sum(s for s,_ in draw)/sum(n for _,n in draw))
    values.sort()
    return {'delta':sum(s for s,_ in blocks)/sum(n for _,n in blocks),
            'ci95':[qtl(values,0.025),qtl(values,0.975)]}
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('predictions',type=Path);p.add_argument('receipt',type=Path)
    p.add_argument('test');p.add_argument('reference'); p.add_argument('output',type=Path)
    a=p.parse_args()
    assert hashlib.sha256(a.predictions.read_bytes()).hexdigest()==a.receipt.read_text().split()[0]
    ranks=read(a.predictions);test=read(a.test);ref=read(a.reference)
    v=scoremap(ranks,test)
    eligibility=[r for r in ranks if not r['fallback']]
    all_data=[]
    for r in eligibility:
        scores=v[r['fen']]
        if None not in scores:
            row={m:metrics(scores,r['predictions'][m]) for m in METHODS}
            all_data.append((r,row))
    primary=[(r,row) for r,row in all_data if len(r['actions'])>3]
    primary_r1=[(r,row) for r,row in primary if r['matches']['R1']]
    primary_partial=[(r,row) for r,row in primary if r['matches']['partial_R1']]
    def panel(data):
        return {'n':len(data),**groups([r for r,_ in data]),
                'methods':{m:aggregate([row[m] for _,row in data]) for m in METHODS}}
    P=panel(primary); PR=panel(primary_r1); PP=panel(primary_partial)
    assert primary
    strongest=max(CTR,key=lambda m:P['methods'][m]['recall_lo'])
    comparisons={m:{k:interval(primary,'R1',m,k) for k in ('recall_lo','top1','regret')} for m in CTR}
    diagnostic={n:{m:{k:interval(data,'partial_R1',m,k) for k in ('recall_lo','top1','regret')}
                   for m in ('legal','random','partial_A')}
                  for n,data in [('all_primary',primary),('R1_partial_matched_primary',primary_partial)]}
    result=dict(reference_scores=score_health(ref),test_scores=score_health(test),
       coverage=coverage(ranks),all_eligible=panel(all_data),primary=P,primary_R1_full=PR,primary_R1_partial=PP,
       strongest_baseline=strongest,primary_comparisons=comparisons,partial_diagnostic=diagnostic)
    a.output.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
