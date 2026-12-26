import json,hashlib,subprocess,sys,time,collections
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
root=Path.cwd();run=root/"run-mtdp"
out=run/"weight-duel-large-400";out.mkdir(exist_ok=False)
fit=run/"large-audited"/"fit-large-wdl"
report=json.loads((fit/"report.json").read_text());model=report["models"]
engine=root/"build-mtdp"/"jass";champion=run/"curriculum.pjtw"
def sha(p):
 h=hashlib.sha256()
 with p.open("rb") as f:
  for b in iter(lambda:f.read(1024*1024),b""):h.update(b)
 return h.hexdigest()
def key(f):
 side,w,b=f.split(":");bb=[0]*4
 for col,part in enumerate((w,b)):
  for x in part[1:].split(","):
   if not x:continue
   king=x[0]=="K";v=x[king:].split("-")
   for k in range(int(v[0]),int(v[-1])+1):bb[2*col+king]|=1<<(k-1)
 t=int(side=="B");a,c,d,e=bb
 def rot(x):return int(f"{x:050b}"[::-1],2)
 return min((*bb,t),(rot(d),rot(e),rot(a),rot(c),1-t))
assert sha(champion)=="319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1"
gate={}
for name,m in model.items():
 if name=="A":continue
 p=fit/(name+".pjtw");assert sha(p)==m["sha256"]
 # independent native load and legal evaluation, before tournament candidate selection
 r=subprocess.run([str(engine),"--eval-position",str(p),"B:W28,31-50:B1-20"],capture_output=True,check=True,text=True)
 gate[name]=int(r.stdout.strip().split()[0])
assert len(gate)==9
name=report["selected_by_validation"]
assert name=="MIX50-20270163" and name in model and len(gate)==9
assert all(report["test_locked"][name]["broad_wdl"][k]<report["test_locked"]["A"]["broad_wdl"][k] for k in ("nll",))
assert report["test_locked"][name]["regret_roots"]["greedy_regret_cp"]<report["test_locked"]["A"]["regret_roots"]["greedy_regret_cp"]
assert report["test_locked"][name]["regret_roots"]["clipped_regret_cp"]<report["test_locked"]["A"]["regret_roots"]["clipped_regret_cp"]
candidate=fit/(name+".pjtw")
seen=set()
for corpus in ("pilot-16000","pilot-64000","pilot-256000"):
 for f in (run/corpus).glob("shard-*/trace.jsonl"):
  for l in f.open():
   q=json.loads(l);fen=q.get("mtdp_fen") or (q.get("fen") if q["event"]=="mtdp_opening" else None)
   if fen:seen.add(key(fen))
for stage in ("pilot-audited","scale-audited","large-audited"):
 for f in (run/stage/"labels-h468").glob("labels-*.jsonl"):
  for l in f.open():
   q=json.loads(l);seen.add(key(q["state"]))
   for arm in q["labels"].values():
    for a in arm:seen.add(key(a["fen"]))
for duel in ("weight-duel-400","weight-duel-broad-400","weight-duel-blend-400"):
 for l in (run/duel/"openings.tsv").open():seen.add(key(l.split()[1]))
subprocess.run([str(engine),"--gen-opening-pool","1200",str(out/"pool.fen"),"12","24","24","20270171"],check=True)
chosen=[]
for l in (out/"pool.fen").open():
 f=l.split("#",1)[0].strip()
 if not f:continue
 k=key(f)
 if k in seen:continue
 chosen.append(f);seen.add(k)
 if len(chosen)==200:break
assert len(chosen)==200
(out/"openings.tsv").write_text("".join(f"{i} {f}\n" for i,f in enumerate(chosen)))
manifest=dict(status="running",candidate=name,candidate_sha=sha(candidate),champion_sha=sha(champion),engine_commit="037f8edd52c034edc7748bff5f0d65e63125bce4",duel_sha=sha(run/"weight_duel"),openings_sha=sha(out/"openings.tsv"),targets=400,pairs=200,seed=20270171,node_budget=80000,max_depth=12,max_plies=300,load_check=gate,selection="MIX50-20270163 selected on frozen validation rule, independently passed fresh test NLL/raw/clipped regret; not selected on test",workers=[])
def save():
 t=out/"manifest.tmp";t.write_text(json.dumps(manifest,indent=2));t.replace(out/"manifest.json")
save()
jobs=[]
for i in range(8):
 f=out/f"openings-{i}.tsv"
 f.write_text("".join(f"{j} {chosen[j]}\n" for j in range(i,len(chosen),8)))
 log=(out/f"games-{i}.tsv").open("w");err=(out/f"stderr-{i}.log").open("w")
 p=subprocess.Popen(["nice","-n","5",str(run/"weight_duel"),str(candidate),str(champion),str(f),"unused"],stdout=log,stderr=err,cwd=root)
 jobs.append((i,p,log,err));manifest["workers"].append({"shard":i,"pid":p.pid,"status":"running"});save()
while jobs:
 for j in jobs[:]:
  i,p,log,err=j
  rc=p.poll()
  if rc is None:continue
  log.close();err.close();jobs.remove(j)
  manifest["workers"][i].update(status="complete" if rc==0 else "failed",exit=rc);save()
 time.sleep(3)
rows=[]
for f in out.glob("games-*.tsv"):
 for l in f.open():
  i,color,result,n,reason,nodes,wall=l.split()
  rows.append(dict(id=int(i),color=color,result=result,plies=int(n),reason=reason,nodes=int(nodes),wall=float(wall)))
if all(w["status"]=="complete" for w in manifest["workers"]) and len(rows)==400 and len({(r["id"],r["color"]) for r in rows})==400:
 manifest.update(status="complete",wdl=dict(collections.Counter(r["result"] for r in rows)),reasons=dict(collections.Counter(r["reason"] for r in rows)),files={f.name:sha(f) for f in out.glob("games-*.tsv")})
else:manifest.update(status="failed",completed=len(rows))
save()
(out/"results.json").write_text(json.dumps(rows,indent=2))
