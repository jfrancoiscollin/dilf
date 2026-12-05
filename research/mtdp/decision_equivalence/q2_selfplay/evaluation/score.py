import argparse, concurrent.futures, json, os, re, sys
from pathlib import Path
from decimal import Decimal
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'prospective'))
from generate import load, canon, digest
from pedagogy.game import parse_fen, state_to_fen
from research.mtdp.draught_master_adapter import DraughtMasterRules
from research.mtdp.best_move_audit import Scan
from research.mtdp.successor_audit import _action_key
BASE=Path(__file__).resolve().parents[1]
DEPTH=8
class Reference(Scan):
    def score_with_depth(self,state):
        board=['e']*50
        for p,ss in zip('wWbB',(state.white_men,state.white_kings,state.black_men,state.black_kings)):
            for s in ss: board[s-1]=p
        self.send('new-game',f"pos pos={state.turn[0].upper()}{''.join(board)}",
                  f'level depth={self.depth}', 'go analyze')
        values={}
        lines=list(self.until('done'))
        for line in lines:
            m=re.search(r'^info depth=(\d+)\b.*?\bscore=(-?\d+\.\d+)\b',line)
            if m: values[int(m[1])]=int(Decimal(m[2])*100)
        if self.depth in values: return values[self.depth],self.depth
        if values and abs(values[max(values)])>8000: return values[max(values)],max(values)
        return None,None
def engine():
    return DraughtMasterRules(load(BASE/'rules/backend/game_engine.py'))
def score_rows(rows):
    e=engine()
    with Reference(BASE/'scan/scan_linux',depth=DEPTH) as scan:
        for r in rows:
            s=parse_fen(r['fen'])
            assert state_to_fen(s)==r['fen']
            native=e._to_native(s)
            # Apply the independently enumerated native action; assert the
            # published identity aligns with the adapter catalogue.
            base=sorted(e.legal_moves(s),key=_action_key)
            lookup={(tuple(m.path),tuple(sorted(m.captures))):m for m in e._rules.get_legal_moves(native)}
            assert len(lookup)==len(base) and base
            actions=[]
            for m in base:
                k=_action_key(m)
                succ=e._rules.apply_move(native,lookup[k[:2]])
                if not e._rules.get_legal_moves(succ): v,d=-10000,0
                else: v,d=scan.score_with_depth(e._from_native(succ))
                actions.append([k,None if v is None else -v,d])
            yield {**r,'actions':actions}
def chunk(rows):
    return list(score_rows(rows))
def read_targets():
    p=BASE/'prospective/targets.jsonl'
    assert digest(p.read_bytes())=='d9f2fbfb1fc4905c81b1d5420d0e4cd5582562b3056d655e70d49aaeb85048d3'
    rows=[json.loads(l) for l in p.read_text().splitlines()]
    assert len(rows)==len({r['fen'] for r in rows})==2997
    return rows
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('partition',choices=['reference','test','fixture'])
    p.add_argument('output',type=Path)
    p.add_argument('--jobs',type=int,default=3)
    a=p.parse_args()
    for filename,h in [('scan_linux','a634cbb44c9528eab277cdf6cdf8d29d506318ce5fba3f9bc69c2025b5941864'),('scan.ini','dc201a7debaf98bb869fb3d6b641adb219df71b0ea22004b2d9b6f51cdb69538'),('data/eval','0e7161c38af605f5e367f3f8fe17525d1c40db722714c68921971b386e58abba')]:
        assert digest((BASE/'scan'/filename).read_bytes())==h
    rows=read_targets()
    if a.partition=='fixture':
        f=state_to_fen(engine()._from_native(engine()._rules.initial_state()))
        assert f not in {r['fen'] for r in rows}
        rows=[{'fen':f,'partition':'fixture'}]
    else: rows=[r for r in rows if r['partition']==a.partition]
    blocks=[rows[i:i+30] for i in range(0,len(rows),30)]
    with concurrent.futures.ProcessPoolExecutor(a.jobs) as ex, a.output.with_suffix('.tmp').open('w') as f:
        for block in ex.map(chunk,blocks):
            for r in block: f.write(canon(r)+'\n')
            f.flush()
    a.output.with_suffix('.tmp').replace(a.output)
