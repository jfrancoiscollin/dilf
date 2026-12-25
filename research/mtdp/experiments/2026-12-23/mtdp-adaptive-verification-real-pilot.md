# MTDP — premier jeu réel de labels de vérification adaptative
25 décembre 2026 10h49. Exploration, pas promotion, pas de changement poids. Référence théorique [mtdp-adaptive-verification-risk.md](mtdp-adaptive-verification-risk.md). 

120 racines légales (20 par cellule phase × issue), 120 ouvertures différentes du tournoi RC2–Scan, choix fixe seed20270103, 400k nœuds stricts par moteur (plafond, arrêt possible avant). Comparaison base mode6 vs binaire instrumenté mode6 (NMP off et Scan verification) : assertions pour coups, score, profondeur achevée, nœuds et raison arrêt identiques. Deux cœurs 4/5, sans interférer les duels sur 2/3/6/7. Instrumentation de la vérification réelle : un échantillon reservoir par racine et par intervalle de profondeur [3,4], [5,6], [7,8], seulement clock=0. Inclut fail-low et fail-high, pas seulement les coupures. 348 nœuds provenant de 116 ouvertures (4 racines sans probe). Split par ouverture fixé seed20270104, 42 test prévues, 41 effectivement éligibles, 75 entraînement. Pas de partage d'ouverture ; ce reste une exploration sur le tournoi déjà utilisé, pas une confirmation Elo.

Pour chaque nœud, recherche indépendante conservatrice à d, max(1,floor(0.25 d)) et max(1,floor(0.40 d)), NMP/RFP/razoring/ProbCut/multicut/singular/LMR/LMP/improving désactivés, poids inchangés, TT fraîche, plafond exact 1,6M, quiescence de référence inchangée. Référence approximative, pas une tablebase universelle. Restriction clock=0 évite perte d'historique de répétition lors du FEN. Exclure mat et recherches incomplètes ; 344 comparables, 223 train (75 ouvertures), 121 test (41 ouvertures).

## Résultats
- Vérification réelle mode6 : train 107 cutoffs dont 2 contredits par référence (1,87%), test 56 dont 4 (7,14%). La valeur du probe est dépendante de sa fenêtre et ne peut pas être traitée comme valeur exacte pour un autre seuil.
- Simulation dans le modèle de référence, en utilisant les recherches courtes indépendantes et mêmes beta : fixed 40% profondeur et marge 10*d : test 50 cutoffs dont 1 contradictoire (2%), économies théoriques d'effort 23,94%.
- Grille exploratoire 25%/40% et marge multiplicative m∈{0,5,10,15,20,25,30} par niveau, 6 strates phase × menace. Choix par strate sur train uniquement, minimum huit coupures, risque empirique <=5%, gain de nœuds positif, sinon abstention. Score de gain = somme(coupure*coût complet - coût court)/somme(coût complet) en nœuds du modèle de référence. **Ce coût ne correspond pas au gain de moteur** : pas de réemploi TT, budgets, fenêtres, etc. Adaptive train 115 coupes/1 contredite (0,87%), test 64/4 (6,25%), économie synthétisée de nœuds 33,49%. +9,55 points de coût estimé vs fixe, mais risque >5% ; le calibrage est rejeté, aucune activation.
- Certificat de risque : un cas déterministe par ouverture train (75, pour réduire dépendance), K=84, Hoeffding + union bound alpha5%, delta5%. Aucune règle certifiée. Même l'échantillon de 75 est insuffisant pour prouver un risque conditionnel de 5%, et des dépendances restent possibles entre ouvertures. Il faut développer un corpus réellement indépendant plus grand, en séparant strictement calibration et test. Ne pas retuner sur le test. Un contrôle robuste nécessite aussi références sur horloge non nulle et scores mate traités séparément. 

## Sortie intégrale

```text
samples 348 roots 116 Counter({'train': 225, 'test': 123})
complete nonterminal 344 Counter({'train': 223, 'test': 121})
train by phase threat Counter({0: 65, 4: 61, 2: 56, 3: 17, 1: 15, 5: 9})
actual fixed probe 107 2 risk 0.018691588785046728
  g 0 actual cut 27 ref contradictions 1
  g 1 actual cut 9 ref contradictions 0
  g 2 actual cut 31 ref contradictions 1
  g 3 actual cut 14 ref contradictions 0
  g 4 actual cut 20 ref contradictions 0
  g 5 actual cut 6 ref contradictions 0
test by phase threat Counter({0: 41, 4: 39, 2: 27, 1: 6, 3: 6, 5: 2})
actual fixed probe 56 4 risk 0.07142857142857142
  g 0 actual cut 20 ref contradictions 2
  g 1 actual cut 6 ref contradictions 1
  g 2 actual cut 14 ref contradictions 1
  g 3 actual cut 6 ref contradictions 0
  g 4 actual cut 10 ref contradictions 0
  g 5 actual cut 0 ref contradictions 0
nominal reference train {'n': 223, 'groups': 75, 'cuts': 106, 'false': 1, 'risk': 0.009433962264150943, 'savings': 0.48718078451321956, 'base_nodes': 3636650} test {'n': 121, 'groups': 41, 'cuts': 50, 'false': 1, 'risk': 0.02, 'savings': 0.23940852099068877, 'base_nodes': 2309262}
selected 0 (25, 10) {'n': 65, 'groups': 29, 'cuts': 29, 'false': 1, 'risk': 0.034482758620689655, 'savings': 0.6907895268688713, 'base_nodes': 1360701}
selected 1 (25, 10) {'n': 15, 'groups': 11, 'cuts': 9, 'false': 0, 'risk': 0.0, 'savings': 0.26228054619613406, 'base_nodes': 5639}
selected 2 (25, 10) {'n': 56, 'groups': 26, 'cuts': 28, 'false': 0, 'risk': 0.0, 'savings': 0.5156131317831785, 'base_nodes': 666170}
selected 3 (25, 5) {'n': 17, 'groups': 13, 'cuts': 16, 'false': 0, 'risk': 0.0, 'savings': 0.9597271362710411, 'base_nodes': 74616}
selected 4 (25, 5) {'n': 61, 'groups': 25, 'cuts': 33, 'false': 0, 'risk': 0.0, 'savings': 0.40769213017515615, 'base_nodes': 1429981}
selected 5 (0, 0) None
adaptive train {'n': 223, 'groups': 75, 'cuts': 115, 'false': 1, 'risk': 0.008695652173913044, 'savings': 0.5333276504475273, 'base_nodes': 3636650} test {'n': 121, 'groups': 41, 'cuts': 64, 'false': 4, 'risk': 0.0625, 'savings': 0.33488274608944324, 'base_nodes': 2309262}
test g 0 {'n': 41, 'groups': 18, 'cuts': 18, 'false': 2, 'risk': 0.1111111111111111, 'savings': 0.2940364905094629, 'base_nodes': 326167}
test g 1 {'n': 6, 'groups': 6, 'cuts': 5, 'false': 0, 'risk': 0.0, 'savings': 0.08802339181286545, 'base_nodes': 42750}
test g 2 {'n': 27, 'groups': 13, 'cuts': 16, 'false': 0, 'risk': 0.0, 'savings': 0.21005562187439797, 'base_nodes': 659273}
test g 3 {'n': 6, 'groups': 5, 'cuts': 5, 'false': 0, 'risk': 0.0, 'savings': 0.7925364316660102, 'base_nodes': 20312}
test g 4 {'n': 39, 'groups': 14, 'cuts': 20, 'false': 2, 'risk': 0.1, 'savings': 0.4243115835111918, 'base_nodes': 1223351}
test g 5 {'n': 2, 'groups': 2, 'cuts': 0, 'false': 0, 'risk': None, 'savings': 0.0, 'base_nodes': 37409}
certified rules [] independent train openings 75 K 84
```

## Diff instrumentation

```diff
--- ../../mtdp_rc2_source/src/search.cpp	2026-12-24 23:02:16.791425604 +0100
+++ ../../mtdp_rc2_source/search_ver_diag.cpp	2026-12-25 10:48:07.725399500 +0100
@@ -37,6 +37,11 @@
 #include <memory>
 #include <cassert>
 namespace jass {
+// Separate fixed-node diagnostic, three uniform reservoir samples per root.
+struct VerSample { std::string fen; int depth,beta,score,margin,pieces,threat,mobility,capture; uint64_t nodes; };
+thread_local std::vector<VerSample> ver_sample;
+thread_local uint64_t ver_seen=0,ver_rng=0,ver_seen_bucket[3]{};
+
 #ifdef L_PROFILE
 thread_local uint64_t l_eligible=0,l_cmp_full=0,l_cmp_done=0,l_order_calls=0;
 #endif
@@ -1025,12 +1030,23 @@
         const int new_depth = depth * 40 / 100;
         if (new_depth > 0 && new_beta < INF_SCORE) {
             ++scan_verify_probes;
+            auto ver_n0=nodes;
             push_accumulator_null(ply);
             suppress_scan_verify = true;
             const int score = negamax(
                 pos, new_depth, ply + 1, new_beta - 1, new_beta);
             suppress_scan_verify = false;
             if (stopped) return 0;
+            if(depth<=8 && pos.halfmove_clock()==0) {
+                ++ver_seen;
+                ver_rng ^= ver_rng<<13;ver_rng ^= ver_rng>>7;ver_rng ^= ver_rng<<17;
+                int b=(depth-3)/2;
+                uint64_t j=ver_rng%(++ver_seen_bucket[b]);
+                if(j==0) {
+                   VerSample v{pos.to_fen(),depth,beta,score,margin,popcount(pos.occupied()),int(opponent_can_capture(pos)),int(moves.size()),int(tactical),nodes-ver_n0};
+                   ver_sample[b]=std::move(v);
+                }
+            }
             if (score >= new_beta) {
                 ++scan_verify_cutoffs;
                 return score - margin;
@@ -1682,6 +1698,7 @@
                     TranspositionTable& tt,
                     const std::vector<ZobristHash>& game_history) {
     SearchResult res;
+    ver_sample.assign(3,{});ver_seen=0;for(auto &n:ver_seen_bucket)n=0;ver_rng=zobrist_hash(pos)^0xa7c02c1d531dULL;
     breakdown_reset();
     if (limits.search_decision_trace) {
         *limits.search_decision_trace = SearchDecisionTrace{};
@@ -2165,6 +2182,8 @@
         trace.pv_hash = search_decision_pv_hash_v1(res.pv);
         trace.pv_length = res.pv.size();
     }
+    for(const auto &v:ver_sample) if(!v.fen.empty()) std::cerr<<"VER_SAMPLE "<<v.fen<<" "<<v.depth<<" "<<v.beta<<" "<<v.score<<" "<<v.margin<<" "<<v.pieces<<" "<<v.threat<<" "<<v.mobility<<" "<<v.capture<<" "<<v.nodes<<"\n";
+    std::cerr<<"VER_END "<<ver_seen<<" "<<res.nodes<<" "<<res.score<<" "<<res.completed_depth<<"\n";
     return res;
 }
 
```

## run.py

```python
"""Diagnostic-only NMP probe/cutoff sampling. 120 root positions, 20 per phase/outcome.
Exact 400k baseline and instrumented, no effect on tournament cores."""
import sys,json,random,subprocess,os,fcntl
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent/'loss300'/'ablation'))
import run as ab
import match as m
BASE=P.parent
SRC=BASE.parent.parent/'mtdp_rc2_source'
WEIGHT=BASE.parent/'curriculum.pjtw.raw'
def pieces(fen):return sum(len([x for x in t[1:].split(',') if x]) for t in fen.split(':')[1:])
def phase(fen):n=pieces(fen);return 0 if n<=12 else 1 if n<=24 else 2
def load():
    gs={(g['id'],g['opt_white']):g for f in ('games_2.jsonl','games_3.jsonl') for l in open(f) for g in [json.loads(l)]}
    oo={o['id']:o for o in json.load(open('openings.json'))}
    idx=[]
    for tag in ('losses','controls'):
        for f in sorted((BASE/'loss300').glob(tag+'_*.jsonl')):
            for l in f.open():
                g=json.loads(l)
                for r in g['rows']:
                    if r['status'] in ('agree','compared') and r['played'].split()[2]=='0' and abs(r['root']['score'])<90:
                        idx.append(dict(id=g['id'],white=g['white'],ply=r['ply'],fen=r['fen'],outcome=tag,phase=phase(r['fen'])))
    rng=random.Random(20270103);rng.shuffle(idx);used=set();cs=[]
    for tag in ('losses','controls'):
        for ph in (0,1,2):
            here=[r for r in idx if r['outcome']==tag and r['phase']==ph]
            count=0
            for r in here:
                if r['id'] in used:continue
                cs.append(r);used.add(r['id']);count+=1
                if count==20:break
            assert count==20
    rng.shuffle(cs);assert len(cs)==120==len(used)
    return cs,gs,oo
class Driver(m.Jass):
 def __init__(self,core,kind):
    self.log=open(P/f'{kind}-{core}.stderr','a')
    self.p=subprocess.Popen(['taskset','-c',str(core),str(SRC/kind),str(WEIGHT)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,text=True,bufsize=1);assert self.read()=='READY'
def prepare(j,r,g,o):
 s=j.send(f"OPEN {o['seed']} {o['plies']}");assert s==o['state']
 for mm in g['moves'][:r['ply']]:s=ab.move(j,mm[1])
 assert s.split()[6]==r['fen']
def worker(core,cs,gs,oo):
 base=Driver(core,'driver_nmp_alternatives');diag=Driver(core,'driver_ver_diag')
 try:
    f=P/f'probe_{core}.jsonl';done=set()
    if f.exists():done={json.loads(l)['id'] for l in f.open()}
    with f.open('a',buffering=1) as fh:
      for r in cs:
        if r['id'] in done:continue
        g=gs[r['id'],r['white']];o=oo[r['id']]
        a={}
        for name,j in [('base',base),('diag',diag)]:
            prepare(j,r,g,o)
            j.log.write('ROOT '+json.dumps(r)+'\n');j.log.flush()
            v=j.send('NODES 400000 6').split()
            a[name]=v
        # Ignore only wall/CPU, compare move, nodes, complete depth, score, stop reason.
        assert a['base'][:9]==a['diag'][:9] and a['base'][11]==a['diag'][11],(a,r)
        fh.write(json.dumps(dict(r,base=a['base'],diag=a['diag']),separators=(',',':'))+'\n');fh.flush();os.fsync(fh.fileno());done.add(r['id'])
        print('PROBE',core,len(done),len(cs),r['id'],flush=True)
 finally:base.close();diag.close()
if __name__=='__main__':
 cs,gs,oo=load();print('roots',len(cs),flush=True)
 p=P/'selection.json';txt=json.dumps(cs,sort_keys=True)
 if p.exists():assert p.read_text()==txt
 else:p.write_text(txt)
 lock=open(P/'probe.lock','w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 with ThreadPoolExecutor(2) as ex:
    fs=[ex.submit(worker,c,cs[i::2],gs,oo) for i,c in enumerate([4,5])]
    for f in fs:f.result()
 print('PROBE COMPLETE',flush=True)
```

## label.py

```python
"""Exploratory real-node labels from 120 openings, three depth strata per root.
The conservative reference is not exact minimax tablebase. No tuning on test."""
import sys,json,random,subprocess,os,fcntl
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent));import match as m
BASE=P.parent;SRC=BASE.parent.parent/'mtdp_rc2_source';WEIGHT=BASE.parent/'curriculum.pjtw.raw'
def load():
    roots=json.loads((P/'selection.json').read_text())
    rng=random.Random(20270104);ids=set()
    for ph in (0,1,2):
      for tag in ('losses','controls'):
        g=[r['id'] for r in roots if r['phase']==ph and r['outcome']==tag]
        assert len(g)==20
        ids.update(rng.sample(g,7))
    rr=[]
    for f in sorted(P.glob('driver_ver_diag-*.stderr')):
      root=None
      for l in f.open():
        if l.startswith('ROOT '):root=json.loads(l[5:])
        if not l.startswith('VER_SAMPLE '):continue
        t=l.split();fen=t[1];d,beta,score,margin,pieces,threat,mobility,capture,nodes=map(int,t[2:])
        rr.append(dict(fen=fen,d=d,beta=beta,probe=score,margin=margin,pieces=pieces,threat=threat,mobility=mobility,capture=capture,probe_nodes=nodes,root=root['id'],split='test' if root['id'] in ids else 'train'))
    rr.sort(key=lambda r:(r['root'],r['d'],r['fen']))
    assert len({(r['root'],(r['d']-3)//2) for r in rr})==len(rr)
    return [dict(r,id=i) for i,r in enumerate(rr)]
class Driver(m.Jass):
 def __init__(self,core):
    self.log=open(P/f'label-{core}.stderr','a')
    self.p=subprocess.Popen(['taskset','-c',str(core),str(SRC/'driver_nmp_verify'),str(WEIGHT)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=self.log,text=True,bufsize=1);assert self.read()=='READY'
def worker(core,cs):
 j=Driver(core)
 try:
    f=P/f'label_{core}.jsonl';done=set()
    if f.exists():done={json.loads(l)['id'] for l in f.open()}
    with f.open('a',buffering=1) as fh:
      for r in cs:
        if r['id'] in done:continue
        ds=sorted({max(1,r['d']*25//100),max(1,r['d']*40//100),r['d']})
        result={}
        for d in ds:
          v=j.send(f"VERIFY {r['fen']} 0 {d}").split();assert v[0]=='VERIFY' and len(v)==5
          sc,dep,n,stop=map(int,v[1:]);assert n<=1600000
          result[d]=dict(score=sc,depth=dep,nodes=n,stop=stop)
        fh.write(json.dumps(dict(r,values=result),separators=(',',':'))+'\n');fh.flush();os.fsync(fh.fileno());done.add(r['id'])
        print('LABEL',core,len(done),len(cs),flush=True)
 finally:j.close()
if __name__=='__main__':
 cs=load();print('samples',len(cs),'root groups',len(set(x['root'] for x in cs)),'test',sum(r['split']=='test' for r in cs),flush=True)
 p=P/'label-selection.json';txt=json.dumps(cs,sort_keys=True)
 if p.exists():assert p.read_text()==txt
 else:p.write_text(txt)
 lock=open(P/'label.lock','w');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 with ThreadPoolExecutor(2) as ex:
    fs=[ex.submit(worker,c,cs[i::2]) for i,c in enumerate([4,5])]
    for f in fs:f.result()
 print('LABEL COMPLETE',flush=True)
```

## report.py

```python
"""Exploratory empirical threshold selection by opening-disjoint train/test.
Conditional risk certification intentionally not claimed on this small sample."""
import json,collections as C,math,statistics as S,random
from pathlib import Path
P=Path(__file__).resolve().parent
R=[json.loads(l) for f in sorted(P.glob('label_*.jsonl')) for l in f.open()]
assert len(R)==len(set(r['id'] for r in R))
print('samples',len(R),'roots',len({r['root'] for r in R}),C.Counter(r['split'] for r in R))
Q=[]
for r in R:
 ds={int(k):v for k,v in r['values'].items()}
 if not all(v['depth']==k and abs(v['score'])<9000 for k,v in ds.items()):continue
 if r['d'] not in ds:continue
 r['values']=ds;r['g']=(0 if r['pieces']<=12 else 1 if r['pieces']<=24 else 2)*2+r['threat'];Q.append(r)
print('complete nonterminal',len(Q),C.Counter(r['split'] for r in Q))
def contributions(r,arm,m):
 f=r['values'][r['d']]
 if arm==0:return False,False,f['nodes'],0
 dd=max(1,r['d']*arm//100);s=r['values'][dd]
 cut=s['score']>=r['beta']+m*r['d'];bad=cut and f['score']<r['beta']
 return cut,bad,f['nodes'],s['nodes']
def stat(rows,pol):
 c=f=base=spent=0
 for r in rows:
  arm,m=pol[r['g']];a,b,n,v=contributions(r,arm,m)
  c+=a;f+=b;base+=n;spent+=v+(0 if a else n)
 return dict(n=len(rows),groups=len({r['root'] for r in rows}),cuts=c,false=f,risk=f/c if c else None,savings=1-spent/base if base else None,base_nodes=base)
train=[r for r in Q if r['split']=='train'];test=[r for r in Q if r['split']=='test']
for name,rows in [('train',train),('test',test)]:
 print(name,'by phase threat',C.Counter(r['g'] for r in rows))
 a=[r for r in rows if r['probe']>=r['beta']+r['margin']]
 bad=[r for r in a if r['values'][r['d']]['score']<r['beta']]
 print('actual fixed probe',len(a),len(bad),'risk',len(bad)/len(a) if a else None)
 for g in range(6):
   q=[r for r in a if r['g']==g];print('  g',g,'actual cut',len(q),'ref contradictions',sum(r['values'][r['d']]['score']<r['beta'] for r in q))
P0={g:(40,10) for g in range(6)}
print('nominal reference train',stat(train,P0),'test',stat(test,P0))
# Only exploratory heuristic selection: fixed candidate grid, empirical false<=5%, >=8 cuts, savings>0.
# Check formal certification on one preselected row per root, not all correlated nodes.
G=[(a,m) for a in (25,40) for m in (0,5,10,15,20,25,30)]
Pi={}
for g in range(6):
 q=[r for r in train if r['g']==g]
 opts=[]
 for a,m in G:
  s=stat(q,{g:(a,m)})
  if s['cuts']>=8 and s['risk']<=.05 and s['savings']>0:opts.append((s['savings'],a,m,s))
 best=max(opts,key=lambda x:x[0]) if opts else None
 Pi[g]=(best[1],best[2]) if best else (0,0)
 print('selected',g,Pi[g],best[3] if best else None)
print('adaptive train',stat(train,Pi),'test',stat(test,Pi))
for g in range(6):print('test g',g,stat([r for r in test if r['g']==g],Pi))
# Fixed confidence bound with 84 tested rules, one deterministic row per opening.
single={}
for r in sorted(train,key=lambda r:r['id']):single.setdefault(r['root'],r)
K=6*len(G);cert=[]
for g in range(6):
 q=[r for r in single.values() if r['g']==g]
 for a,m in G:
  s=stat(q,{g:(a,m)})
  if s['cuts'] and s['risk']+math.sqrt(math.log(K/.05)/(2*s['cuts']))<=.05:cert.append((g,a,m))
print('certified rules',cert,'independent train openings',len(single),'K',K)
```
