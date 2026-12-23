import subprocess, statistics as st, json
from pathlib import Path
arms=['base','d','all','alld']
# balanced Williams order for each of the four cohorts
orders=[[0,1,3,2],[1,2,0,3],[2,3,1,0],[3,0,2,1]]
allrows=[]
for core in [4,5]:
    ps=[subprocess.Popen(['taskset','-c',str(core),'./probe_'+arm,'../curriculum.pjtw.raw'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1) for arm in arms]
    def preamble(p):
        r=[]
        while True:
            l=p.stdout.readline()
            if not l: raise RuntimeError(f'exit {p.poll()}')
            r.append(l)
            if l.startswith('READY '): return r
    try:
        receipts=[preamble(p) for p in ps]
        for arm,r in zip(arms,receipts):
            Path(f'receipts_{arm}_{core}.txt').write_text(''.join(r))
        assert all(r==receipts[0] for r in receipts)
        print('PARITY',core,receipts[0][0].strip(),receipts[0][-1].strip(),flush=True)
        for rep in range(4):
            for g in range(4):
                t=[None]*4
                order=orders[(rep+g+core)%4]
                for a in order:
                    p=ps[a];p.stdin.write(f'{g}\n');p.stdin.flush()
                    l=p.stdout.readline().split();assert l[:2]==['TIME',str(g)],l
                    t[a]=list(map(float,l[2:]))
                row={'core':core,'g':g,'rep':rep,'order':order,'times':t}
                allrows.append(row);print(json.dumps(row),flush=True)
        Path('times.json').write_text(json.dumps(allrows,indent=2))
    finally:
        for p in ps:
            try: p.stdin.write('-1\n');p.stdin.flush();p.wait(timeout=5)
            except Exception:p.kill()
def report(rows):
    for a in [1,2,3]:
        rr=[r['times'][a][0]/r['times'][0][0] for r in rows]
        wall=[r['times'][a][1]/r['times'][0][1] for r in rows]
        print(arms[a],len(rr),'cpu med',st.median(rr),'wall med',st.median(wall),'wins',sum(x<1 for x in rr),'total cpu',sum(r['times'][a][0] for r in rows)/sum(r['times'][0][0] for r in rows),flush=True)
    print('interaction',st.median(r['times'][3][0]*r['times'][0][0]/(r['times'][1][0]*r['times'][2][0]) for r in rows))
report(allrows)
for core in [4,5]:
    print('CORE',core);report([r for r in allrows if r['core']==core])
for g in range(4):
    print('GROUP',g);report([r for r in allrows if r['g']==g])
