import hashlib, json, random, sys, types
from collections import Counter
from pathlib import Path
from research.mtdp.king_origin_correction import patch_source

SEED=20261205074714
HALF=64
MAX_PLY=160
RULES_SHA="4714fef6966f2433dba42b6be3981180b87d85f69a1c6825f38599711b16aa0d"
def digest(x):
    return hashlib.sha256(x).hexdigest()

def load(path):
    patched=patch_source(path.read_bytes())
    if digest(patched)!=RULES_SHA: raise ValueError("rules checksum")
    mod=types.ModuleType("q2_prospective_fmjd")
    sys.modules[mod.__name__]=mod
    exec(compile(patched,str(path),"exec"),mod.__dict__)
    return mod

def canon(x):
    return json.dumps(x,separators=(",",":"),sort_keys=True)

def stamp(state, g):
    return g.board_to_fen(state)

def key(m):
    return [list(m.path),sorted(m.captures)]
def sorted_moves(s,g):
    return sorted(g.get_legal_moves(s),key=key)

def heuristic(s,g,style,piece):
    out=0
    for sq,p in enumerate(s.board):
        if not p: continue
        r,c=g.sq_to_rc(sq)
        side=1 if p in (1,2) else -1
        king=p in (2,4)
        center=18-(abs(2*r-9)+abs(2*c-9))
        advance=9-r if side==1 else r
        out+=side*((330 if king else 100)+center*(2 if style else 1)+(0 if king else advance*(1 if style else 2)))
    return out if piece=="white" else -out

def choose(s,g,rng,style,moves):
    if len(moves)==1: return moves[0]
    if rng.randrange(5 if style==0 else 8)==0: return rng.choice(moves)
    cand=[]
    for mv in moves:
        q=g.apply_move(s,mv)
        qs=sorted_moves(q,g)
        value=100000 if not qs else heuristic(q,g,style,s.turn)
        if qs and qs[0].captures: value-=sum(320 if q.board[k] in (2,4) else 100 for k in qs[0].captures)
        # One-ply positional policy with finite noise; never used as Q2 labels.
        cand.append((value+rng.randrange(17),mv))
    return max(cand,key=lambda x:x[0])[1]

def one(g,state, opening_moves, fens0,seed0,side_style):
    rng=random.Random(seed0)
    fens=list(fens0)
    moves=list(opening_moves)
    repetition=Counter(fens)
    while True:
        m=sorted_moves(state,g)
        if not m: stop="no_legal_move"; break
        if repetition[fens[-1]]>=3: stop="threefold"; break
        if state.half_move_clock>=50: stop="quiet_king_clock_50";break
        if len(moves)>=MAX_PLY: stop="ply_cap"; break
        v=choose(state,g,rng,side_style[state.turn],m)
        moves.append(key(v))
        state=g.apply_move(state,v)
        fens.append(stamp(state,g))
        repetition[fens[-1]]+=1
    return dict(stop=stop,fens=fens, moves=moves, trajectory_sha256=digest("\n".join(fens).encode()))

def replay(g,r):
    s=g.initial_state()
    if stamp(s,g)!=r["fens"][0] or len(r["fens"])!=len(r["moves"])+1:
        raise ValueError("trajectory frame")
    for ply,(path,cap) in enumerate(r["moves"],1):
        m=[a for a in sorted_moves(s,g) if key(a)==[path,cap]]
        if len(m)!=1: raise ValueError(("illegal action",r["id"],ply))
        s=g.apply_move(s,m[0])
        if stamp(s,g)!=r["fens"][ply]: raise ValueError("changed FEN")
    if digest("\n".join(r["fens"]).encode())!=r["trajectory_sha256"]: raise ValueError("changed hash")

def make(g):
    counts=Counter()
    seed=SEED
    opening_seen=set()
    f2=set()
    raw=[]
    while min(counts.get("reference",0),counts.get("test",0))<HALF:
        seed+=1
        if seed-SEED>10000: raise ValueError("opening allocation exhausted")
        rr=random.Random(seed)
        state=g.initial_state()
        fens=[stamp(state,g)]
        choices=[]
        for _ in range(10):
            legal=sorted_moves(state,g)
            if not legal: break
            move=rr.choice(legal)
            choices.append(key(move))
            state=g.apply_move(state,move)
            fens.append(stamp(state,g))
        if len(choices)!=10 or fens[-1] in opening_seen or not sorted_moves(state,g):continue
        family=digest(fens[4].encode())
        part="test" if int(family[0],16)%2 else "reference"
        if counts[part]>=HALF: continue
        opening_seen.add(fens[-1])
        counts[part]+=1
        gid=f"q2-v1-{part}-{counts[part]:03d}"
        for leg in range(2):
            style={"white":leg,"black":1-leg}
            name=f"{gid}-{leg}"
            r=one(g,state,choices,fens,seed*10+leg,style)
            r.update(id=name,opening_id=gid,opening_family_sha256=family,partition=part,
                     opening_seed=seed,play_seed=seed*10+leg,policy_by_color=style)
            if r["trajectory_sha256"] in f2: raise ValueError("duplicate full trajectory")
            f2.add(r["trajectory_sha256"])
            replay(g,r)
            raw.append(r)
    return raw

def main():
    g=load(Path(sys.argv[1]))
    p=Path(sys.argv[2])
    games=make(g)
    with p.open("x") as f:
        for r in games:f.write(canon(r)+"\n")
    print(len(games),sum(len(x["moves"]) for x in games),
          dict(Counter(x["stop"] for x in games)),digest(p.read_bytes()))

if __name__=="__main__": main()
