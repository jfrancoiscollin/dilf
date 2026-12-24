import os,sys,subprocess,random,json,time,math,fcntl,select,hashlib,traceback
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__).resolve().parent
os.chdir(P)
SMOKE_CORE=2
MS=100
MAXPLIES=300
SEEDS=[1251207,2426059,3926273,5141321]
CORES=[2,3]
os.sched_setaffinity(0,{SMOKE_CORE} if ('--smoke' in sys.argv or '--prepare' in sys.argv) else set(CORES))
class Driver:
 def __init__(self,arm,core):
  self.log=open(f'{arm}_{core}.stderr','a')
  self.p=subprocess.Popen(['taskset','-c',str(core),'./driver_'+arm,'../curriculum.pjtw.raw'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,text=True,bufsize=1)
  assert self.read()=='READY'
 def read(self):
  if not select.select([self.p.stdout],[],[],120)[0]:raise RuntimeError('engine response timeout')
  r=self.p.stdout.readline().strip()
  if not r or r.startswith('FAIL'):raise RuntimeError(f'engine failed: {r} {self.p.poll()}')
  return r
 def send(self,s):
  self.p.stdin.write(s+'\n');self.p.stdin.flush();return self.read()
 def close(self):
  try:self.p.stdin.write('QUIT\n');self.p.stdin.flush();self.p.wait(5)
  except Exception:self.p.kill();self.p.wait()
  self.log.close()
def verify(a,b):
 if a!=b:raise RuntimeError('state divergence '+a+' != '+b)
 t=a.split();assert t[0]=='STATE' and len(t)==7,t
 return t
def openings(a,b):
 if Path('openings.json').exists():return json.loads(Path('openings.json').read_text())
 pool=[]; prior=json.loads(Path('../elo_400/openings.json').read_text())+json.loads(Path('../elo_confirm_400/openings.json').read_text()); seen={o['state'].split()[1] for o in prior}; seen_fen={o['state'].split()[6] for o in prior}; assert len(prior)==400
 for group,seed0 in enumerate(SEEDS):
  rng=random.Random(seed0);n=4+2*group
  while len(pool)<50*(group+1):
   seed=rng.randrange(1,2**32-1);cmd=f'OPEN {seed} {n}'
   astate=a.send(cmd);bstate=b.send(cmd);t=verify(astate,bstate)
   if t[3]!='-' or t[1] in seen or t[6] in seen_fen or int(t[4])<2:continue
   seen.add(t[1]);seen_fen.add(t[6]);pool.append(dict(id=len(pool),seed=seed,plies=n,state=astate,group=group))
 # Randomize order within each worker across strata, don't change IDs.
 Path('openings.json.tmp').write_text(json.dumps(pool,indent=2));os.replace('openings.json.tmp','openings.json')
 return pool
def game(a,b,opening,opt_white,ms,maxplies):
 cmd=f"OPEN {opening['seed']} {opening['plies']}"
 state=verify(a.send(cmd),b.send(cmd))
 if ' '.join(state)!=opening['state']:raise RuntimeError('opening mismatch')
 stats={k:dict(nodes=0,depth=0,wall=0.,cpu=0.,plies=0,late_120=0,late_150=0,max_wall=0.) for k in ['base','opt']}
 moves=[]
 for ply in range(maxplies+1):
  result=state[3]
  if result!='-' or ply==maxplies:
   if result=='-':result='DCAP'
   score=0.5 if result.startswith('D') else float((result=='W')==opt_white)
   return dict(id=opening['id'],opt_white=opt_white,result=result,score=score,plies=ply,stats=stats,moves=moves,final_state=' '.join(state))
  opt=(state[2]=='W')==opt_white
  arm='opt' if opt else 'base';driver=b if opt else a
  r=driver.send(f'SEARCH {ms}').split()
  assert r[0]=='BEST' and len(r)==12,r
  m=' '.join(r[1:6]);n,d,sc=int(r[6]),int(r[7]),int(r[8]);wall,cpu=float(r[9]),float(r[10]);q=stats[arm]
  q['nodes']+=n;q['depth']+=d;q['wall']+=wall;q['cpu']+=cpu;q['plies']+=1;q['late_120']+=wall>ms*1.2;q['late_150']+=wall>ms*1.5;q['max_wall']=max(q['max_wall'],wall)
  moves.append([arm,m,n,d,sc,wall,cpu,int(r[11])])
  state=verify(a.send('MOVE '+m),b.send('MOVE '+m))
def load_games(core):
 path=Path(f'games_{core}.jsonl')
 if not path.exists():return {}
 valid={}
 for line in path.read_text().splitlines():
  try:r=json.loads(line);valid[(r['id'],r['opt_white'])]=r
  except json.JSONDecodeError:
   raise RuntimeError(f'partial log {path}; inspect before resume')
 return valid
def worker(core,pool,ms,maxplies,smoke=False):
 a,b=Driver('base',core),Driver('opt',core)
 try:
  if smoke:
   for ow in [True,False]:print('SMOKE',core,ow,game(a,b,pool[0],ow,ms,maxplies)['result'],flush=True)
   return
  games=load_games(core)
  subset=[x for x in pool if x['id']%2==core%2]
  random.Random(71119+core).shuffle(subset)
  with open(f'games_{core}.jsonl','a',buffering=1) as log:
   for o in subset:
    for ow in [bool(o['id']%4<2),not bool(o['id']%4<2)]:
     key=(o['id'],ow)
     if key in games:continue
     r=game(a,b,o,ow,ms,maxplies);r['core']=core;r['finished_at']=time.time()
     log.write(json.dumps(r,separators=(',',':'))+'\n');log.flush();os.fsync(log.fileno());games[key]=r
     print(f'CORE {core} GAME {len(games)}/200 OPEN {o["id"]} OPT_WHITE {ow} RESULT {r["result"]} SCORE {r["score"]} PLIES {r["plies"]}',flush=True)
  print(f'CORE {core} DONE {len(games)}',flush=True)
 finally:
  a.close();b.close()
def main():
 lock=open('match.lock','w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 smoke='--smoke' in sys.argv
 test=smoke or '--prepare' in sys.argv
 core=SMOKE_CORE if test else CORES[0]
 a,b=Driver('base',core),Driver('opt',core)
 try:pool=openings(a,b)
 finally:a.close();b.close()
 print('OPENINGS',len(pool),hashlib.sha256(Path('openings.json').read_bytes()).hexdigest(),flush=True)
 if '--prepare' in sys.argv:return
 if smoke:
  worker(SMOKE_CORE,pool,MS,12,True);return
 print('START',time.strftime('%FT%T%z'),f'{MS}ms max depth 64 TT16MiB 2 cores cap{MAXPLIES} halfmoves',flush=True)
 with ThreadPoolExecutor(2) as ex:
  fs=[ex.submit(worker,c,pool,MS,MAXPLIES) for c in CORES]
  for f in fs:f.result()
 print('COMPLETE',time.strftime('%FT%T%z'),flush=True)
if __name__=='__main__':main()
