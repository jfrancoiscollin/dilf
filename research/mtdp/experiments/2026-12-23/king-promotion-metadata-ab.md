# Correction promotion — contrôle natif A/B avant fusion

Diff de deux fichiers uniquement vérifié par hash Git (movegen 6eae9fe03cb5945adb2054c300c1efe3a3947b02, tests 7a5bf9efe136aff1d342dd23ee8d6ee18df3e325), PR #1098 commit 483910f6a76d99883ee9490294b40c119b5b5a6a. Suite complète locale compilée avec configuration portable RC2, 27 891 assertions passées. A/B lié avec mêmes objets, seul movegen.o diffère, même poids CURRICULUM. 32 positions de tournoi avec fausse promotion jouée, 16 témoins, ouvertures distinctes, seed20261231, FEN (sans historique initial, diagnostic local), profondeur cible7, cap200k, 48/48 profondeur identique, opt promotion extension off/on. Move canonique ignore uniquement flag des dames existantes, ensembles légaux égaux. Résultat off (défaut): **48/48 mêmes scores, coups, profondeurs et nœuds, 182 557 contre 182 557**. On (option non-déployée): 43/48 scores, 47/48 coups identiques, 34/48 nœuds identiques, 208 754→190 749 nœuds (−8,62 %), 32 positions ciblées 95 782→77 777 (−18,80 %). La suppression d'extensions fallacieuses change effectivement la recherche optionnelle; ne pas prétendre gain de force Elo. Sur défaut courant, pas d'effet sur ces tests. Surtout correction des labels/features pour futur apprentissage. Aucune fusion prod à ce stade. Ne pas modifier le tournoi en cours.

Scripts et traces compressées (gzip/base64), SHA-256 :
```text
963108bedc1a9de41328045c1eb675f0636079cf20ff40924b16734753512bb5  promotion_ab.log
927cb479f37ead59d2c115a174ef5eedcff2e1e236b99e8a8d50e13dc1b08864  driver_promotion_ab.cpp
e0d909866ad3589a4088961f40aed25a2129568bac76bacda9eb4e027c5fca3b  promotion_ab.py
---DRIVER---
#include "src/scan_eval.hpp"
#include "src/engine.hpp"
#include "src/movegen.hpp"
#include <iostream>
#include <random>
#include <chrono>
#include <algorithm>
#include <cstdlib>
using namespace jass;using namespace std;
void printmove(Move m){cout<<int(m.from)<<' '<<int(m.to)<<' '<<int(m.num_captures)<<' '<<m.promotes<<' '<<m.captured;}
string terminal(const Engine&e, const MoveList& ml){
 const auto& p=e.position();
 if(ml.empty()) return p.side_to_move()==Color::White?"B":"W";
 if(p.halfmove_clock()>=FIFTY_MOVE_PLIES)return "D25";
 if(count(e.hash_history().begin(),e.hash_history().end(),p.hash())>=2)return "D3";
 return "-";
}
void state(const Engine&e){const auto& p=e.position();MoveList ml;generate_legal_moves(p,ml);cout<<"STATE "<<p.hash()<<' '<<(p.side_to_move()==Color::White?"W":"B")<<' '<<terminal(e,ml)<<' '<<ml.size()<<' '<<p.halfmove_clock()<<' '<<p.to_fen()<<endl;}
int main(int argc,char**argv){
 unsetenv("MTDP_PACK16");unsetenv("JASS_DENSE_REMAP");string err;
 auto rw=scan_eval::load_scan_weights(argv[1],&err);
#ifdef PACKED_ARM
 if(!rw||rw->pat.size()!=0||rw->mtdp_pat16.size()!=4251528){cerr<<err;return 2;}
#else
 if(!rw||rw->pat.size()!=4251528){cerr<<err;return 2;}
#endif
 auto net=make_unique<scan_eval::ScanEvalNetwork>(move(*rw));
 Engine e(16);e.use_book(false);e.set_nnue(net.get());
 SearchLimits l;l.max_depth=64;l.threads=1;l.tt_mb=16;l.nnue=net.get();
 cout<<"READY"<<endl;
 for(string cmd;cin>>cmd;){
  if(cmd=="QUIT")return 0;
  if(cmd=="OPEN"){
   unsigned seed;int n;cin>>seed>>n;mt19937 rng(seed);e.new_game();
   for(int i=0;i<n;i++){MoveList ml;generate_legal_moves(e.position(),ml);if(!ml.size()||!e.apply_move(ml[rng()%ml.size()])){cout<<"FAIL OPEN"<<endl;return 3;}}
   state(e);
  }else if(cmd=="FEN"){
   string fen;cin>>fen;e.new_game();if(!e.set_position_fen(fen)){cout<<"FAIL FEN"<<endl;return 7;}state(e);
  }else if(cmd=="MOVE"){
   int f,t,n,p;uint64_t cap;cin>>f>>t>>n>>p>>cap;Move m; m.from=Square(f);m.to=Square(t);m.num_captures=n;m.promotes=p;m.captured=cap;
   if(!e.apply_move(m)){cout<<"FAIL MOVE"<<endl;return 4;}
   state(e);
  }else if(cmd=="LEGAL"){
   MoveList ml;generate_legal_moves(e.position(),ml);cout<<"LEGAL";for(const auto&m:ml){cout<<" ; ";printmove(m);}cout<<endl;
  }else if(cmd=="SEARCH"||cmd=="DEPTH"){
   if(cmd=="DEPTH"){int promo;cin>>l.max_depth>>promo;l.movetime_ms=0;l.max_nodes=200000;l.params.ext_promotion=promo;}else{cin>>l.movetime_ms;l.max_depth=64;l.max_nodes=0;l.params.ext_promotion=false;} auto st=chrono::steady_clock::now();auto cl=clock();auto r=e.search(l);
   MoveList ml;generate_legal_moves(e.position(),ml);
   if(find(ml.begin(),ml.end(),r.best_move)==ml.end()){cout<<"FAIL SEARCH"<<endl;return 5;}
   auto wall=chrono::duration<double,milli>(chrono::steady_clock::now()-st).count();
   double cpu=1000.0*(clock()-cl)/CLOCKS_PER_SEC;
   cout<<"BEST ";printmove(r.best_move);cout<<' '<<r.nodes<<' '<<r.completed_depth<<' '<<r.score<<' '<<wall<<' '<<cpu<<' '<<int(r.stop_reason)<<endl;
  }else {cout<<"FAIL CMD"<<endl;return 6;}
 }
}

---SCRIPT---
import os,sys,pathlib,subprocess,random,json,time
p=pathlib.Path(__file__).resolve().parent
r=p.parent/'mtdp_recovery';sys.path.insert(0,str(r/'scan_bench'));import match as m
src=(r/'learning'/'tactical_geometry.py').read_text();exec(src.split('# Check all actual child boards')[0])
rng=random.Random(20261231);bad=[];controls=[];seen=set()
def fen_of(b,s):
 fields=[]
 for side in ('w','b'):
  fields.append(side.upper()+','.join(('K' if z.isupper() else '')+str(i+1) for i,z in enumerate(b) if z.lower()==side))
 return s.upper()+':'+':'.join(fields)
for c in (2,3):
 for line in (root/f'games_{c}.jsonl').read_text().splitlines():
  g=json.loads(line);b,s=parse(pool[g['id']]['state'].split()[6])
  for i,x in enumerate(g['moves']):
   move=x[1];f,t,n,pr,mask=map(int,move.split())
   if pr and b[f-1].isupper():
    bad.append((g['id'],g['opt_white'],i,fen_of(b,s)))
   elif i==30:controls.append((g['id'],g['opt_white'],i,fen_of(b,s)))
   b=apply(b,(f-1,t-1,n,bool(pr),mask));s=opp(s)
rng.shuffle(bad);rng.shuffle(controls);cases=[]
for group,rows,limit in [('flag',bad,32),('control',controls,16)]:
 for case in rows:
  if case[0] in seen:continue
  cases.append((group,*case));seen.add(case[0])
  if sum(z[0]==group for z in cases)>=limit:break
assert len(cases)==48
def run(bin,fen,ext):
 proc=subprocess.Popen(['taskset','-c','4',str(p/bin),str(r/'curriculum.pjtw.raw')],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL,text=True,bufsize=1)
 def send(line):
  proc.stdin.write(line+'\n');proc.stdin.flush();res=proc.stdout.readline().strip();assert res and not res.startswith('FAIL'),res;return res
 try:
  assert proc.stdout.readline().strip()=='READY';state=send('FEN '+fen);leg=send('LEGAL').split(' ; ')[1:];q=send(f'DEPTH 7 {ext}').split()
  return {'legal':leg,'move':' '.join(q[1:6]),'nodes':int(q[6]),'depth':int(q[7]),'score':int(q[8]),'wall':float(q[9])}
 finally:
  proc.stdin.write('QUIT\n');proc.stdin.flush();proc.wait()
for group,id,ow,ply,fen in cases:
 b,s=parse(fen)
 def canonical(z):
  f,t,n,pr,mask=map(int,z.split());return (f,t,n,0 if b[f-1].isupper() else pr,mask)
 out={'group':group,'id':id,'opt_white':ow,'ply':ply,'fen':fen,'arms':{}}
 for ext in (0,1):
  a=run('driver_promotion_before',fen,ext);c=run('driver_promotion_after',fen,ext)
  assert {canonical(z) for z in a['legal']}=={canonical(z) for z in c['legal']}
  out['arms'][str(ext)]={'before':a,'after':c,'same_move':canonical(a['move'])==canonical(c['move'])}
 print('RESULT '+json.dumps(out),flush=True)
---TRACE---
H4sIAAAAAAAAA+09XY/kNnLv+RWNfdYKrA9+7eMCeZo8XRL4IQgOm/Os74C111jv5RAc/N9TlNTd
JKVSS5zu9uzM2oA9otRisVis7yr96V///T//7T8O/3zz05fPf//1zbvDm4+fPvz0pju8+duPcgUQ
5c/Pv3798z/++revjzLy8cOn3x5l7NdP/zfcZ/n74+Mv6Zc/vPsBfIeuI+4eyHcc3r0H0yF1FNIb
P3z5+Td57p9vzPDf/3n8+PnL4/Dnp8efPnySv/7rDfmDPeABDgyRA7g3/y0//Pnz/6bn5jfl3i+f
f3xMb6UEyI+Pv379q1x4+fu3v4xvxxhjuv7Hh09pCtNb64MLvyeAPn59/LIMgFkDwDwRAAOMPgHw
24efH/88vfzrl78/pjH4Q5HjLXlv/0jkOI9uGTm///4vf7pAro4rck0/zKgVztT6/t0PDxg6xoFO
qRNKfkAeyNdupVbkA3tBORwQYjRIaOUfLNCiPZNhBwFBw0+AM3agR/BW3Z3jTGYDNPUzTdAwOdNC
x9dCm1CqBqjLiAp7Qxjo1mhDb7ahzUU3QtNA4USrBI5YsOMH4cfk3r0PQto2kTZvJm3wBxrQDxgK
VBQ3it0gVNb/Fmy2G9H1IbC2G9PrjTavaZ2XQI4PNlDrbkyQc0GDaNigIyaC7S2rx3k3JmReFRP5
vAS+99DKYr1fo8BABYd1nUwsXJVRVIEOO2GzMmSFHN1mHusOHC4xC+WZnEwcazJIHi2Op/OkM4tp
plVmoTzTBI0lHpWVvTz2WmhzGlerAPWBjHqqr4a2rdBYh9Y1knjEdZ3XVFoEdb57EEVZtpRtx/Hd
+6T/0maVlw7WDLsQfHQmkkFEUx557Zn89Bt22umnUIhDzzHqOt40ldkATv1MCzhy4IKBJnX4Ooiz
GKIOacj4pqhfEXTL4TqIw6DSuIDDOeJiAL8s0TbwcRPWqRxdqUogCQvfbMehSCgchRSB8cMpljE/
H4Lx33Go4AcLrzjrqJqqJfZE7HJ7QnbMOJUv7QLT3A7M4KKQYQuffzaINlFk1bNHNEdr2g8Nm/VD
w7EUDdjF0bAU7VtUcTE0H2C7Cm4PfFywZwoJv+Oy0x0/bWd2p1ASlx/JcCbjXtVTGc0ZazY47Ell
fJfhNJfhnP+4Ac7oRbNt0vGfiurlH2dLiKQuwRdLiGZSzm+C6otwBtWEqOAMvjetRkS4pGFVx0jM
BkiWwwOKlgWiaIkoItGxcLOOhQd24y4a0X0AHHrvK/+V8kyu1LDT1Pa3zJmqIMcFDaCqKkxTmQ3g
1M+0geONbxIvV0IcGmv1A8CZcRrESDdRFdhXwpwH0FkKuULnc3G0axro3EG36o60BZkLjYscE70r
iQocHDfJZn4QuvdiRG+ldScG/uCHdV7WH8Kgs8mgHwYR2HNgNx58MblgedgNvuRsOMfw0v0Mu2yt
plGzLywRsDaocuV6CzEXFlL/bP9C5Je8bG+un6/nsFlBOwr1ZoEnlaV9S5sVZbNaRZe/YDYNfCU3
m0TzC53ojezfvY9JiAl7YdhsR9nJx4i2ZHLFjVyEI2vb6QvjEYzVvVx28jAqs5rmWSnauMxN18/J
bjzIRJrAKb3xERzFqyGCIvoN0wrDEIHc6qACsx7mMr6UKyG5YIlSXJasWCEdxSRaqAsdDIaJaFLd
A/s92hQtKpLpTlzXlpVHcmUBUDvIFmNBTeRAd2RdhHJFV1YeaYJSOKxtoflng2bRJXXG/2zQLAq3
bw6rrSpqsQxqjEpaOkljjgN3rgOcXMCbjfuYhGBauQseInvnaeAk6caoTec3CjtO++mJGxujuRAZ
Sje56OUq87sIorkHiPLbZVm9fnhuil8xKbYAb/oQwEc91nlLBG+EUZioKOHt0cAL+UFU5gc9yNER
PQi4E6G0Q+Ik03JQ/UAErBsOGUzpLtNIgZz502dDFDUHB+ZIAbKqDaoCY24EDEIYw8R7z8C9sWaT
5v9s0GYhxmbCrh29leVekrWIgweC0Sklhyt5qpIBv1kYiOk0SkE2cTjFMsADjxoGColZ3Mk1T0I1
4Ia5R8NQD6xHsRRQjAqKaQYFo++jbzGbr4EwhqC6pAooAws7UG2leyKMjEk6byNN8yVeXXldhZKT
TjM4XYfIxeaQNpAsaTTVXXCyxcYMx12Gw+Iw4/KwHx0Xp+GCQyzczwWgI80SewuZJxt6EyN5lWtd
cynmwlLMk5fiuckN9Y1tGBvUpfM3tWHkiVplFK57AVzpBXhgEVAPtotbD7G97PlXHskwoaFhHj62
GPSAib3s9VceaYGFQ0BusdjvizJnODjV/XFflDn23rRa32OuyQ4rIoVGdogjcrWIdqq2UD96OtJr
GexVxgl6p6sLCixL6sLTYfEeGVrM5/uizAvDDKoIvi/KnHFsWynZreeHxErDckPALzmSEj1v5sy3
9G2gjboqWrjy5QV6Uv0tXRtbQcSeEaklefa5IBisrpc+AwSnXGkw7RmINdcv9ReuImmQmH6KVaTM
j+1JVGPsUzas8i9k4xsEXqa0oQ+9X0nbH19slAlNy4S2V4y+C2R8/bUH20dd57jB2kNyfy1nrmzI
M6qDtWWtQpnHnUJhcYzOdkxDSRh1g2fnyWlGXR6PYYrBsJO7YEo0bUmkcaA5LdCVRxMn18qeNJou
D8lcBnRFc9wOaLBt2d83xzWhXrZYLoFdYF3juz2ug1cdohWgYTKyWvj1ejIT1p7+ONSdJV/o9rRx
EU0jZ5rVPOU39rIQ7oPRUyrjxJuUKWdlVpum9D22FZvdAgHe9SGqtvVtEGB6jMuq1wa2vUppg459
JjSC7iGV3Qjf9lMpr+t8yrumIbthsxOe7YjfWnjl4zl3WNGRMpetGDdEQY8BTm+ficx8fP+s0BsK
StriOgHeBgvQgzdOFUe3QYKY4oEQW91rF1L9be2TsKKektmsKtgDjkasJVHDTYQxZ0JWHJeHaXE4
LI6OrOI8WgiU5ZlPyFVrqmduspRFq4u9my/Q3HqBjsiGlsDrS9hckRh6atW3v7ceGGF5by+zBnuh
fgEqP8/UD0X+x8mIHdKFYHMFtLtc5qg8UiizarOEt5CVCtjA0Oviyl2ucVQeaYDFmUB9aDEOroMy
61U5Axkx2ci+V8/KXTFmo6HetprLrg4Qr5YrPNhU2pbq+SmVKwwh4pRLajfLQPQpJgenjG5yPKxa
xqeUwvn4aNdl40VWrvLCU6kvq4WCb8HnLRJ6tIiq860VcHNzwLGPNrQVkt57M5hUp3y9Jg/o1YyV
+28GBf0w5oDb3phJijY1M7pUalA2e0kJ3rajKEIGhmoDOZfJobVdJaWjbMXkz7A8prYrIje5kCff
BUQmw8dBXho0C4Ojcn8cK6T8MiSnDTBr5b5FAqYTzhnVDNc/YsXm1iuOwTcFr5/R9q8reazWqM6R
wWCMnrr+4rZf7H6xyWYcZ2AcW4qb6t4+FcdxVU+I12fzWkNWr4R/AXYRR0bTVCn8AjbXel3NeAl7
az0/obeiXWcOvmYOmJIatjMHnCSCrZef3+guu6Hn24rOoL6vOPFlZV7TPK8HA03JzTfDhJezHdYq
uW6ECRaZ5luL6IHWs8PirFHRUEA/qMIcOmuGvPxkqqZoQIfbu3vSUYwHiMf2NOMGDAOFzVDcyXCE
elM+zptLpW6aqHflUmExKizmCbA4M/UZbehGdE+UBR91u/C+KIvWKXHsDZm8F/yJdf5jInHu2IyV
VPclaIhapfe8mbD8Vq8Husr+7IBGaDoqKap3IOodgNqARq+3vTfavLO2PQHnQskJly6MlG2TXIgY
khsx5Q+kiqrUPGE7jfsqAzS5ew6LiauzR0/mViANPeCpy7yE5DzozQMUUBbyVp8Miu1lh1sSfa+B
LxfVloUQTY6v6IS6ngO+SAxlVkrPtqgkq4llsWoQCjg0wE2JCVN5oGgnD7w5AHTuQaZ3T9WeyWVZ
ALWUHrIzD+nMB73Axl7ul6090wYNoGtxaF0NbaR5XypAg51M5+eBNmfCjgycv3z+5euXz5/OrHtd
66YyCyc1RMCqx8jQ9QaGDvs0dMb1R31cLocknZDSdLA7qedyMkB4fuzQ7NDTxTwRfmDSv4M1TYKk
7JJFpmWXVkA/XzIcyGWXmDoWnS6tMBg+X6KTfcleheVEVE7Es4mOby5SXMoZz/UKaNUgQ2ZbUc8Q
QC+deNWoidFxi8L3QrHm1RBihjVOkc+1njqvFjPUI/ITGGpc14XnDFW04BS/o5STTj7jqSND5cRN
OQ4MNXXWTyx1YKhQ8tSRocKez5o4UZYGMQSGg62qBud3M2R6r8Z0bWYumz4QUtDdHXeAwEcbFMNm
nT3cHjjojdCk3rX6HtjxYU9715rYgfepDyOdn4gcMiIfc3snR97wDYmJzk1J53FsnbmZyONBzGOV
lfnUz/B8GQ6EOisTtS3jP+nNXL4q+y3FA2V3hemdflvsYgneORFI7ZtUlWaB9XoLm5e+eDpmpu49
2t8oXlj9gkFVr2f0fnkvfe0ccE+t4kx872JoycaHo0mUs7UTT/Oj+D7yNB7MocTTRvE98jSfxLcY
QztaCcWkCw0+PxtiJLaVT3DxgVwdckbPeixSDcB5p1sed4TDNjYRuheI6fMOwepJtfcEhCKFHZG4
mVxfTRFdcArYQXvVpPr0kcjuqL/6Sa7D0RsQ9/gBSnujYlEJhxn/qIyBmmNV5oebMT/SGRiUb1b4
mWKNWKcat0VzMw4rn2l8TYgIHJVmzhdO/2tCkqj9+ncjXxEmsAcT9+THz/hfWM+CWbDifTLkz8oA
T51jKcz8o6M+QGfXKMy8o/7oHYUhl2Fzy5DkmqEqwbCQMAv3M+xGtZi7/IoRR7vyad27wBDludhU
UP5E8NRikaojj7UrPavvA0NQ8pI2HQGsP0G6fgLs8QTMwwMnZcDNXFlWDkFl4rtJHU4HIH2nd7Oh
bw+YsyhfsCixcTDndusuzJL3pFdh+arKgFpxUnLBOHn4JsLpMnlD7QLzq8DLXZiaFZQHhbhP9UV6
asF3TGXxYa9krK1zkVeBQ1L9MCUOg7FObbzwHVMnTHkRC7SnMcdMLYHV70LXPBm78bMkiSfbWXhh
rpIcDTQ7qiWUWWejKkK7WfJUNWGRMVTlV/XNDKGplYKGz8o8Ar2h3O2nxwDcFFpohozVXjUVZN6u
8f8bz24dxyeoHrza8bSm8lHtMEfd+0jlE2W7kwuuiKANXriT3p2nJNAeAl9nZqbwh1Y2FPuC5XBI
HWoLDpTHSf3szTa7LA0upgNlXKribWne3KUbzxMV9lf52En1jKpcLT6hK/LX6N8d+o62RbRh+k48
NQU0Xh1G05dFNGZUUCLF4L9T4l68DV+23FPLMY8M10WGq0w8d524zG+CRy/yiYOnD1r5U2QYZhkQ
25l3tdllzovsdBWuKrYkpqLzgm5y1RNm6TOxfHO294luaGn/yhlPkX0XNQdYXiEq++eDnuDz0tdu
nGsJFX2jaPFGK17J0cK9T2GhF0YS29aOvYFp7Y3szK3X7iy4w1ypl9Jkg53troylYZbskgeGc2eY
aWVspRSrN7Zy9A/fT1ClmJuJy+37XPn9sZioFnmxmFezxytoT9oW6x+Ty2kiiralW4/fsbgNi+kT
ly3dt78j2FmtiCVDcHJRBr2n4ncsbsJiItNon+CTGOvedxVKnMIgWmZEnRZRpjvawRex/Wute5K0
67yuXdHeVcdqFQveGu2F5ZztSGoiK2Bh5nnWe7W/dtREp/ToXWfQLxRtrPUzqNHm9Q74rxo13DPD
nk8u1rzUrn51seKkC4URUDp3F2ojTkw0HuMWzXx0PSG2NIsqCVpvXpUms54fW5lF25w+FQDHrQ3O
qr20irQZtoh6q9/Xi5nUKJKVz07vY6IvAmm60V0ijWilI/8rxkzyrtrwpLqbrik5p3RFTD7WUR/1
lY/VKnVmee3utQJlVZh/3de06nbflRNQ2yF+5sFftEOWHetsraqPdVls1GE0a70RvuPpWMMSTEt+
36tAodqZtkAhp144r5rUtuGJoqMdPZ3mxRK7snJO5b5cKrZ1C4WRDRfFEiMT9lmqgn1CwGtd4K7X
dq3aIbnALdKnyinOHaKN+oVuMFlxF/WG2Wx2hX1z60vCARXD6gLTe7ZLJ7Vsr1q6JdZb+L6A9XE0
exrHzZgM1hUJF0qykrpXuR/NkgeyLEUwpb53qkOwe0qu9+R07ipDueCSXt/ZKsdC6R5RPZadYb3h
VJcp9hCNXhrxijGTcjWJmlKtXyTS/JaE4VTRZeJmgfeKMIOiCrioplL/P5qz4U/wrAAA

```
