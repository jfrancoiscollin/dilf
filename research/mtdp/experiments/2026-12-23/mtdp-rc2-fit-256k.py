import sys,json,struct,hashlib,subprocess,collections,math
from pathlib import Path
import numpy as np, scipy.sparse as sp
from scipy.special import expit
root=Path.cwd()
run=root/"run-mtdp"/"large-audited"
out=run/"fit-large-wdl";out.mkdir(exist_ok=False)
sys.path.insert(0,str(root/"pattern_jass"/"tools"))
import patterns,train,train_stream as TS
from rank_finetune import _load_champion
engine=root/"build-mtdp"/"jass"; weight=root/"run-mtdp"/"curriculum.pjtw"
def fenbits(f):
 turn,w,b=f.split(":");bb=[0]*4
 for col,part in enumerate((w,b)):
  for x in part[1:].split(","):
   if not x:continue
   king=x[0]=="K";x=x[king:];p=x.split("-")
   for k in range(int(p[0]),int(p[-1])+1):bb[2*col+king]|=1<<(k-1)
 return (*bb,int(turn=="B"))
rows=sorted([json.loads(l) for f in (run/"labels-h468").glob("labels-*.jsonl") for l in f.open()],key=lambda r:(r["shard"],r["game"]))
groups=[];positions=[];fens=[]
for r in rows:
 arms=r["labels"]
 if len(arms["8"])<2 or any(a.get("terminal") or abs(a.get("score",0))>=29000 or a.get("depth")!=int(d)-1 or a.get("stop")!=0 for d,v in arms.items() for a in v):continue
 parent=len(positions);positions.append(fenbits(r["state"]));fens.append(r["state"])
 ids=[]
 for a in arms["8"]:ids.append(len(positions));positions.append(fenbits(a["fen"]));fens.append(a["fen"])
 q=np.array([a["score"] for a in arms["8"]],float);reg=q.max()-q
 groups.append(dict(split=r["split"],parent=parent,child=np.array(ids),wdl=(1+r["wdl"])/2,reg=reg,phase=r["phase"],shard=r["shard"],game=r["game"]))
# Use all audited WDL positions, but no test rows in model development.
broad={}
for split in ("train","validation","test"):
 data=(run/(split+".jnnw")).read_bytes();n=struct.unpack_from("<I",data,4)[0]
 assert data[:4]==b"JNNW" and len(data)==8+38*n
 ids=[];ys=[]
 for i in range(n):
  row=struct.unpack_from("<QQQQBib",data,8+38*i);assert row[5]==0 and row[6] in (-1,0,1)
  ids.append(len(positions));positions.append(tuple(row[:5]));fens.append("")
  ys.append((1+row[6])/2)
 broad[split]=(np.asarray(ids,dtype=int),np.asarray(ys,float))
N=len(positions);raw=b"JNNW"+struct.pack("<I",N)+b"".join(struct.pack("<QQQQBib",*p,0,0) for p in positions)
(out/"features.jnnw").write_bytes(raw)
subprocess.run([str(engine),"--dump-eval-features",str(out/"features.jnnw"),str(out/"features.feat")],check=True)
feat,k=TS.open_feat(str(out/"features.feat"),N);feat=np.asarray(feat,dtype=np.float32)
w0,scale,npat,ne,king=_load_champion(weight);assert not king and ne==k and npat==patterns.TOTAL_BUCKETS
a=np.array(positions,dtype=np.uint64);wm,wk,bm,bk,stm=a.T.copy()
wmg=TS._tempo_wmg_bb(wm,bm);weg=1-wmg
idx=patterns.extract_indices(bm,wm);cols=patterns.flat_feature_columns(idx)
Xraw=sp.hstack([train.build_sparse_X_phased(cols,wmg,weg,npat),train.build_extras_phased(feat,wmg,weg)],format="csr").astype(np.float64)
base=np.asarray(Xraw@w0).ravel()
# native drawish scaling, with exact integer rounding at inference; differentiable
# surrogate omits round/trunc but uses piecewise material factor.
wmn=np.array([int(x).bit_count() for x in wm]);wkn=np.array([int(x).bit_count() for x in wk]);bmn=np.array([int(x).bit_count() for x in bm]);bkn=np.array([int(x).bit_count() for x in bk])
near=(wkn==bkn)&(abs(wmn-bmn)<=1)
def factor(logit,ids):
 ba=(logit>0)&(wkn[ids]>0);wa=(logit<0)&(bkn[ids]>0)
 return np.where((ba&(bmn[ids]+bkn[ids]<=3))|(wa&(wmn[ids]+wkn[ids]<=3)),.125,np.where((ba|wa)&near[ids],.5,1.))
def native(logit,ids):
 white=np.floor(-100*logit+.5)
 # native division after rounding, factor based on rounded sign
 f=factor(-white,ids)
 white=np.trunc(white*f)
 return np.clip(np.where(stm[ids]==0,white,-white),-20000,20000)
# Exact feature/POV check on predetermined train positions + child rows.
train_groups=[g for g in groups if g["split"]=="train"]
guard=np.array([x for g in train_groups[:12] for x in (g["parent"],int(g["child"][0]))])
pred=native(base[guard],guard)
obs=[]
for i in guard:
 v=subprocess.run([str(engine),"--eval-position",str(weight),fens[i]],capture_output=True,check=True,text=True)
 obs.append(int(v.stdout.strip().split()[0]))
diff=np.abs(pred-np.asarray(obs));print("NATIVE_GATE",len(guard),int(diff.max()),int(np.sum(diff==0)),flush=True)
assert diff.max()<=1,(pred,obs)
folder=TS.Folder("exact")
canon=folder.rf_canon.ravel();sign=folder.rf_sign.ravel()
for off in (0,npat):
 assert np.max(np.abs(w0[off:off+npat]-sign*w0[off+canon]))<1e-10,"champion not exact-folded"
cols,sg=folder.cols_signs(bm,wm)
Xall=sp.hstack([train.build_sparse_X_phased(cols,wmg,weg,npat,sg),train.build_extras_phased(feat,wmg,weg)],format="csr").astype(np.float64)
train_ids=np.array([x for g in train_groups for x in [g["parent"],*g["child"]]])
used=np.unique(Xall[np.concatenate((train_ids,broad["train"][0]))].indices)
X=Xall[:,used].tocsr()
del Xall,Xraw
print("GROUPS",collections.Counter(g["split"] for g in groups),"rows",N,"active",len(used),flush=True)
# Same root minibatches, optimizer steps and regularization for B/C/D, fixed seeds.
# WDL root logit; clipped regret objective at H8 (eps=10 cp), static child
# policy with fixed temperature .25 piece units, parent viewpoint, draw shrink.

EPS=10.;TEMP=.25;LR=.0015;L2=.008;STEPS=1200;BATCH=32;VBATCH=256
splits={s:[g for g in groups if g["split"]==s] for s in ("train","validation")}
mix={"WDL":0.,"MIX25":.25,"MIX50":.5}
def objective(delta,wd,y,gs,mode,grad=False):
 lam=mix[mode]
 sg=np.where(stm[wd]==1,1.,-1.)
 Xw=X[wd]
 vals=sg*(base[wd]+np.asarray(Xw@delta).ravel())
 vl=float(np.mean(np.logaddexp(0.,vals)-y*vals))
 gg=np.asarray(Xw.T@((expit(vals)-y)*sg/len(wd))).ravel()*(1-lam) if grad else None
 rl=0.;indices=[];deriv=[]
 if lam:
  for g in gs:
   par=g["parent"];ids=g["child"];sgn=1. if stm[par]==1 else -1.
   raw=base[ids]+np.asarray(X[ids]@delta).ravel()
   fac=factor(raw,ids);v=sgn*raw*fac/TEMP
   p=np.exp(v-v.max());p/=p.sum();c=np.minimum(g["reg"],EPS)/EPS;L=float(p@c)
   rl+=L
   if grad:indices.extend(ids);deriv.extend(p*(c-L)*sgn*fac/TEMP)
  rl/=len(gs)
  if grad:gg+=np.asarray(X[np.asarray(indices)].T@np.asarray(deriv)).ravel()*lam/len(gs)
 obj=(1-lam)*vl+lam*rl+.5*L2*float(delta@delta)
 return (obj,gg+L2*delta) if grad else obj

def eval_model(full,gs):
 # full contains raw integer quantized values back in floating units
 # regenerate base and folded delta using caller's prediction for metrics.
 log=full
 v=[];r=[];ok=[];tr=[]
 for g in gs:
  pi=g["parent"];ids=g["child"];sgn=1 if stm[pi]==1 else -1
  z=sgn*log[pi];v.append(float(np.logaddexp(0,z)-g["wdl"]*z))
  # child STM opposite parent; native score lower is better for parent.
  f=-native(log[ids],ids);best=np.flatnonzero(f==f.max())
  rr=g["reg"][best];r.append(float(rr.mean()));ok.append(float((rr==0).mean()));tr.append(float(np.minimum(rr,EPS).mean()))
 return dict(roots=len(gs),wdl_nll=float(np.mean(v)),greedy_regret_cp=float(np.mean(r)),optimal=float(np.mean(ok)),clipped_regret_cp=float(np.mean(tr)))
def broad_metrics(pred,split):
 wd,y=broad[split];sg=np.where(stm[wd]==1,1.,-1.)
 z=sg*pred[wd];return dict(records=len(wd),nll=float(np.mean(np.logaddexp(0.,z)-y*z)))
def model_metrics(pred):
 return {ss:dict(broad_wdl=broad_metrics(pred,ss),regret_roots=eval_model(pred,gs)) for ss,gs in splits.items()}
report={"protocol":dict(steps=STEPS,wdl_batch=VBATCH,regret_batch=BATCH,lr=LR,anchor=L2,epsilon_cp=EPS,temperature=TEMP,seeds=[20270162,20270163,20270164],active=len(used),gate_max_error=int(diff.max()),mode_lambda=mix,prior_test_excluded=True,new_test_locked_until_selection=True),"models":{"A":model_metrics(base)}}
print("BASE",report["models"]["A"],flush=True)
wd_all,y_all=broad["train"];train_groups=splits["train"]
# finite differences on common minibatch, deterministic and separate from fit.
for mode in mix:
 rng=np.random.default_rng(20270162)
 ids=rng.choice(len(wd_all),size=VBATCH,replace=False);gs=[train_groups[i] for i in rng.choice(len(train_groups),size=BATCH,replace=False)]
 z=np.zeros(len(used));f,g=objective(z,wd_all[ids],y_all[ids],gs,mode,True)
 # Evaluate coordinates with nonzero derivatives as well as random ones.
 nz=np.flatnonzero(abs(g)>1e-10)
 for t in rng.choice(nz,size=min(20,len(nz)),replace=False):
  e=1e-5;zz=z.copy();zz[t]+=e;plus=objective(zz,wd_all[ids],y_all[ids],gs,mode);zz[t]-=2*e;minus=objective(zz,wd_all[ids],y_all[ids],gs,mode)
  assert abs((plus-minus)/(2*e)-g[t])<1e-4*(1+abs(g[t])),(mode,t,(plus-minus)/(2*e),g[t])
 for seed in report["protocol"]["seeds"]:
  rg=np.random.default_rng(seed);delta=np.zeros(len(used));m=np.zeros_like(delta);v=np.zeros_like(delta)
  for t in range(1,STEPS+1):
   idx=rg.choice(len(wd_all),size=VBATCH,replace=False)
   gs=[train_groups[i] for i in rg.choice(len(train_groups),size=BATCH,replace=False)]
   L,g=objective(delta,wd_all[idx],y_all[idx],gs,mode,True)
   delta-=LR*((m:=.9*m+.1*g)/(1-.9**t))/(np.sqrt((v:=.999*v+.001*g*g)/(1-.999**t))+1e-8)
  dw=np.zeros_like(w0);dw[used]=delta;full=w0.copy()
  for off in (0,npat):full[off:off+npat]+=sign*dw[off+canon]
  full[2*npat:]+=dw[2*npat:]
  quant=np.clip(np.round(full*scale),-(2**31),2**31-1).astype("<i4")
  for off in (0,npat):assert np.array_equal(quant[off:off+npat],sign.astype(np.int64)*quant[off+canon])
  name=f"{mode}-{seed}";path=out/(name+".pjtw");path.write_bytes(weight.read_bytes()[:20]+quant.tobytes())
  qdelta=quant.astype(float)/scale-w0;pred=base+np.asarray(X@qdelta[used]).ravel()
  # Full inference parity for nine exported candidates on 24 predetermined roots/children.
  expect=native(pred[guard],guard);actual=[]
  for i in guard:
   v=subprocess.run([str(engine),"--eval-position",str(path),fens[i]],capture_output=True,check=True,text=True)
   actual.append(int(v.stdout.strip().split()[0]))
  err=int(np.max(np.abs(expect-np.asarray(actual))));assert err<=1,(name,err)
  metrics=model_metrics(pred)
  metrics.update(sha256=hashlib.sha256(path.read_bytes()).hexdigest(),changed=int(np.count_nonzero(qdelta)),native_gate_max_error=err)
  report["models"][name]=metrics
  print(name,metrics["validation"],flush=True)
  (out/"report.partial.json").write_text(json.dumps(report,indent=2))
# Independently held-out large cohort is opened only after all development fits
# and deterministic candidate selection on validation alone.
A=report["models"]["A"]["validation"]
eligible=[k for k,m in report["models"].items() if k!="A" and m["validation"]["broad_wdl"]["nll"]<=A["broad_wdl"]["nll"] and m["validation"]["regret_roots"]["clipped_regret_cp"]<=A["regret_roots"]["clipped_regret_cp"] and m["validation"]["regret_roots"]["greedy_regret_cp"]<A["regret_roots"]["greedy_regret_cp"]]
selected=min(eligible,key=lambda k:report["models"][k]["validation"]["regret_roots"]["greedy_regret_cp"]) if eligible else None
report["selected_by_validation"]=selected
test_groups=[g for g in groups if g["split"]=="test"]
def test_metrics(pred):return dict(broad_wdl=broad_metrics(pred,"test"),regret_roots=eval_model(pred,test_groups))
report["test_locked"]={"A":test_metrics(base)}
if selected:
 p=out/(selected+".pjtw");q=np.frombuffer(p.read_bytes(),dtype="<i4",offset=20);delta=q.astype(float)/scale-w0
 pred=base+np.asarray(X@delta[used]).ravel()
 report["test_locked"][selected]=test_metrics(pred)
(out/"report.json").write_text(json.dumps(report,indent=2))
print("FIT_BROAD_COMPLETE",flush=True)
