import json,math,random,statistics,collections
from pathlib import Path
pool=json.loads(Path('openings.json').read_text())
r=[]
for p in Path('.').glob('games_*.jsonl'):
 for line in p.read_text().splitlines():
  try:r.append(json.loads(line))
  except json.JSONDecodeError:print('WARNING: partial last line',p)
assert len(r)==len({(x['id'],x['opt_white']) for x in r})
groups=collections.defaultdict(list)
for x in r:groups[x['id']].append(x)
pairs=[xs for xs in groups.values() if len(xs)==2]
assert all({x['opt_white'] for x in xs}=={True,False} for xs in pairs)
print('GAMES',len(r),'PAIRS',len(pairs),'UNPAIRED',len(groups)-len(pairs))
def elo(s):
 if s==0:return -math.inf
 if s==1:return math.inf
 return 400*math.log10(s/(1-s))
if pairs:
 scores=[sum(x['score'] for x in xs)/2 for xs in pairs];paired=[x for xs in pairs for x in xs]
 sc=statistics.mean(scores);wdl=collections.Counter(x['score'] for x in paired)
 rng=random.Random(826431)
 bs=sorted(sum(rng.choices(scores,k=len(scores)))/len(scores) for _ in range(20000))
 print('PAIRED WDL',wdl[1.0],wdl[0.5],wdl[0.0],'score',sc,'elo',elo(sc),'pair boot95',elo(bs[500]),elo(bs[19499]))
 print('PENTANOMIAL',dict(sorted(collections.Counter(scores).items())))
 print('TERMINATION',dict(collections.Counter(x['result'] for x in paired)))
 print('COLOR OPT_W',statistics.mean(x['score'] for x in paired if x['opt_white']),'OPT_B',statistics.mean(x['score'] for x in paired if not x['opt_white']))
 for arm in ['base','opt']:
  keys=['nodes','depth','wall','cpu','plies','late_120','late_150']
  q={k:sum(x['stats'][arm][k] for x in paired) for k in keys}
  print(arm,q,'avg depth',q['depth']/max(1,q['plies']),'NPS',1000*q['nodes']/max(1,q['wall']),'avg wall',q['wall']/max(1,q['plies']),'max_wall',max(x['stats'][arm]['max_wall'] for x in paired))
 for g in range(4):
  s=[sum(x['score'] for x in xs)/2 for xs in pairs if pool[xs[0]['id']]['group']==g]
  if s:print('STRATUM',g,'pairs',len(s),'score',statistics.mean(s),'elo',elo(statistics.mean(s)))
 # Predeclared shadow referee: first engine wall-time overrun loses that game.
 # Strict 200ms plus tolerant 240ms/300ms are sensitivity estimands, not the
 # primary engine-playing outcome. No game is dropped.
 for limit in [200,240,300]:
  scorepairs=[];loss=collections.Counter();wdl=collections.Counter()
  terminalchanged=0
  for xs in pairs:
   pair=[]
   for x in xs:
    bad=next((m[0] for m in x['moves'] if m[5]>limit),None)
    y=x['score'] if bad is None else float(bad=='base')
    if bad:loss[bad]+=1
    terminalchanged+=y!=x['score'];wdl[y]+=1;pair.append(y)
   scorepairs.append(sum(pair)/2)
  rng=random.Random(826431)
  bs=sorted(sum(rng.choices(scorepairs,k=len(scorepairs)))/len(scorepairs) for _ in range(20000))
  s=statistics.mean(scorepairs)
  print('SHADOW first violation limit_ms',limit,'WDL',wdl[1.0],wdl[.5],wdl[0.0],'score',s,'elo',elo(s),'pair boot95',elo(bs[500]),elo(bs[19499]),'violations',dict(loss),'changed',terminalchanged)
 for arm in ['base','opt']:
  over=[m[5]-200 for x in paired for m in x['moves'] if m[0]==arm and m[5]>200]
  print('OVERSHOOT',arm,'over200 count',len(over),'excess_ms',sum(over),'over240',sum(z>40 for z in over),'over300',sum(z>100 for z in over))
