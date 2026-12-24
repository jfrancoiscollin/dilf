"""Scan 3.1 independent diagnostic. Run only after tournament completion except --smoke."""
import sys,json,subprocess,select,shlex,os
from pathlib import Path
P=Path(__file__).resolve().parent
src=P.parent/'elo_400'
pool=json.loads((src/'openings.json').read_text())
games={(g['id'],g['opt_white']):g for f in sorted(src.glob('games_*.jsonl')) for line in f.read_text().splitlines() for g in [json.loads(line)]}
def hubpos(fen):
    trait,*s=fen.split(':');b=['e']*50
    for side in s:
        for v in side[1:].split(','):
            if not v:continue
            k=v.startswith('K');b[int(v[1:] if k else v)-1]=side[0] if k else side[0].lower()
    return trait+''.join(b)
def hubmove(move):
    f,t,ncap,prom,mask=map(int,move.split())
    if not ncap:return f'{f}-{t}'
    caps=[i for i in range(1,51) if mask>>(i-1)&1]
    assert len(caps)==ncap
    return 'x'.join(map(str,[f,t]+caps))
class Scan:
    def __init__(self):
        # binary is the publicly released Scan 3.1 mirror, exact revision recorded in plan
        self.p=subprocess.Popen(['./scan_linux','hub'],cwd=P/'scan31',stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True,bufsize=1)
        self.send('hub');self.wait('wait')
        for k,v in [('variant','normal'),('book','false'),('threads','1'),('bb-size','0'),('tt-size','20')]:self.send(f'set-param name={k} value={v}')
        self.send('init');self.wait('ready')
    def send(self,s):self.p.stdin.write(s+'\n');self.p.stdin.flush()
    def wait(self,end):
        lines=[]
        while True:
            l=self.p.stdout.readline().strip()
            if not l or l.startswith('error'):raise RuntimeError('invalid Scan output '+l)
            lines.append(l)
            if l.split()[0]==end:return lines
    def search(self,pos,ms,nodes,depth):
        self.send('new-game')
        self.send('pos pos='+pos+(' moves="'+ ' '.join(ms)+'"' if ms else ''))
        self.send(f'level depth={depth} nodes={nodes}')
        self.send('go analyze');return self.wait('done')
    def close(self):
        try:self.send('quit');self.p.wait(5)
        except Exception:self.p.kill();self.p.wait()
def run():
    smoke='--smoke' in sys.argv
    candidates=json.loads((P/'matched_controls.json').read_text())
    ids=[52,68,195,47]
    if smoke: rows=[next(c['case'] for c in candidates if c['case']['id']==52)]
    else:
        n=sum(len(f.read_text().splitlines()) for f in (P.parent/'elo_confirm_400').glob('games_*.jsonl'))
        assert n==400,'Wait for completion of confirmation tournament'
        rows=[r[k] for r in candidates if r['case']['id'] in ids for k in ('case','control')]
    s=Scan()
    results=[]
    try:
        for row in rows:
            g=games[row['id'],row['opt_white']]
            p=row['pre'];initial=hubpos(pool[g['id']]['state'].split()[-1])
            history=[hubmove(m[1]) for m in g['moves'][:p['ply']]]
            action=hubmove(p['move'])
            for budget in ([1000] if smoke else [50000,200000,800000]):
                root=s.search(initial,history,budget,14 if smoke else 64)
                child=s.search(initial,history+[action],budget,13 if smoke else 63)
                r=dict(id=g['id'],opt_white=g['opt_white'],result=row['result'],ply=p['ply'],fen=p['fen'],action=action,budget=budget,root=root,played_child=child)
                results.append(r);print(json.dumps(r),flush=True)
            if not smoke:(P/'scan_results.json').write_text(json.dumps(results,indent=2))
    finally:s.close()
if __name__=='__main__':run()
