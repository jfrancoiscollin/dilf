"""Denominators and matching controls, no new search; discovery cohort only."""
import diagnose as d
import json,collections,random
table=collections.defaultdict(lambda:[0,0,set(),set()])
controls=[]; basecases=[]
cases=json.loads((d.P/'shortlist.json').read_text())
for g in d.games:
    seq,moves=d.scores(g)
    for arm,a in seq.items():
        score=g['score'] if arm=='opt' else 1-g['score']
        for i in range(len(a)-2):
            p,q,r=a[i:i+3]
            if p['score']<-50 or p['score']>29936:continue
            reply=moves[p['ply']+1]
            kind='both quiet' if not p['cap'] and not reply['cap'] else 'capture in pair'
            isbad=q['score']<=-150 and r['score']<=-150
            for key in [(arm,kind),(arm,kind,p['phase'])]:
                x=table[key];x[0]+=1;x[1]+=isbad;x[2].add((g['id'],g['opt_white']))
                if isbad:x[3].add((g['id'],g['opt_white']))
            row=dict(id=g['id'],opt_white=g['opt_white'],arm=arm,result=score,pre=p,crisis=q,reply=reply,turn_gap=1)
            if arm=='opt' and score>=.5 and q['score']>=-50 and r['score']>=-50:controls.append(row)
            if arm=='base' and score==0 and isbad:basecases.append(row)
for key,x in sorted(table.items()):
    print('OPPORTUNITIES',key,'n',x[0],'alerts',x[1],'rate',round(x[1]/x[0]*100,3),'games',len(x[2]),'alert games',len(x[3]))
# Deterministically match controls on phase, material, score, depth, and ply,
# not the candidate move or subsequent evaluation. 1 opening per case/control.
used=set((x['id'] for x in cases))
matched=[]
def dist(a,b):
    p,q=a['pre'],b['pre']
    return (abs(p['pieces']-q['pieces'])*10+abs(p['depth']-q['depth'])*5+abs(p['ply']-q['ply'])*.1+abs(p['score']-q['score'])*.05
            +5*(p['king']!=q['king'])+5*((p['cap']>0)!=(q['cap']>0)))
for case in cases:
    avail=[c for c in controls if c['id'] not in used and c['pre']['phase']==case['pre']['phase']]
    c=min(avail,key=lambda t:(dist(case,t),t['id'],t['opt_white'],t['pre']['ply']))
    used.add(c['id']);matched.append(dict(case=case,control=c))
(d.P/'matched_controls.json').write_text(json.dumps(matched,indent=2))
print('MATCHED controls',len(matched),'unique control openings',len({x['control']['id'] for x in matched}))
