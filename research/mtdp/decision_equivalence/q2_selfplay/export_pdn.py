"""Portable PDN view and strict round-trip against the full JSONL trajectories."""
import json
from pathlib import Path
import sys
from generate import load
from research.mtdp.draught_master_adapter import DraughtMasterRules
from research.mtdp.pdn import read_games,validated_trajectory
from pedagogy.game import state_to_fen
root=Path(sys.argv[1])
raw=[json.loads(line) for line in (root/"games.jsonl").read_text().splitlines()]
engine=DraughtMasterRules(load(Path(sys.argv[2])))
for part in ("reference","test"):
    games=[r for r in raw if r["partition"]==part]
    blocks=[]
    for r in games:
        tags={"Event":"MTDP-Q2 original self-play", "Site":"Local",
              "Date":"2026.12.05","White":"Policy-"+str(r["policy_by_color"]["white"]),
              "Black":"Policy-"+str(r["policy_by_color"]["black"]),"Result":"*",
              "GameType":"20","GameID":r["id"],"Termination":r["stop"]}
        line=[]
        for i,(path,cap) in enumerate(r["moves"]):
            if i%2==0:line.append(str(i//2+1)+".")
            line.append(("x" if cap else "-").join(map(str,path)))
        blocks.append("\n".join(f'[{k} "{v}"]' for k,v in tags.items())+"\n\n"+" ".join(line)+" *")
    p=root/(part+".pdn")
    p.write_text("\n\n".join(blocks)+"\n")
    parsed=read_games(p)
    assert len(parsed)==len(games)
    for pdn,r in zip(parsed,games):
        assert pdn.tags.get("GameID")==r["id"]
        fens=[state_to_fen(s) for _,_,s in validated_trajectory(pdn,engine)]
        if fens!=r["fens"]:raise ValueError((r["id"],"PDN mismatch"))
    print(part,len(parsed),"strict trajectories checked")
