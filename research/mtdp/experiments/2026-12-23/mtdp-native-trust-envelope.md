# MTDP — arrondi natif plus serré et domaine de confiance convexe (26 décembre, 21 h)

## Résultat mathématique

Soit x le score brut affine, dans le point de vue de la racine. Le moteur arrondit en blanc (floor(x_white+0.5)), change le point de vue, applique une division entière vers zéro avec pente s∈{1,1/2,1/8} selon le signe puis sature à ±20000. Pour s=1/d, l'arrondi initial coûte au plus s/2 et la troncature d'un entier divisé par d coûte au plus (d−1)/d=1−s. Donc δ_s=1−s/2 (0,5 ; 0,75 ; 0,9375 cp). Si l'arrondi atteint zéro depuis l'autre signe, le score natif est zéro et la même borne vaut. La saturation est 1-Lipschitz. Pour une feuille à pentes a,b la marge globale max(δ_a,δ_b)+1e−6 remplace 1,500001 sans modifier la concavité de la borne inférieure ni la convexité de la borne supérieure du théorème du 26 décembre. Cela resserre point par point les anciennes enveloppes, indépendamment de la perturbation des poids.

Domaine optionnel : fixer pour chaque feuille témoin une bande [x0−R,x0+R] avant optimisation. L'intersection de ces contraintes affines est convexe ; nul besoin de contraintes sur les feuilles absentes des témoins. Sur la bande, g(x)=clip(s(x)x) est continue et affine par morceaux, avec nœuds −20000/a, 0, 20000/b. Pour une pente m fixe, g(x)−mx atteint ses extrema aux extrémités et nœuds présents. Ainsi L=mx+min(g−mx)−δ, U=mx+max(g−mx)+δ sont affines et valides. Choisir m minimisant la largeur max−min parmi les pentes des sécantes des couples de nœuds (plus 0,a,b) : cette largeur est convexe affine par morceaux en m, et ses ruptures sont des égalités entre résidus de deux nœuds ; un optimum est atteint à une rupture ou dans une zone plate. Sur bande d'un seul signe, δ=δ_s ; sinon marge globale. Si les scores natifs aux deux extrémités coïncident, la monotonie du score quantifié donne exactement cette constante sur toute la bande. Pour une stratégie MAX fixe, min L borne le coup cible ; pour MIN, max U borne le concurrent. La perte max(0,c(a)+U(a)−L(t)) demeure convexe sur le polytope, borne le regret de toute décision minimax à cet horizon même si les variantes changent. Il ne faut pas prendre arbitrairement max des bornes inférieures ou min des supérieures : la convexité ne serait plus assurée. Le domaine ne garantit rien hors bande.

## Contrôle préfixé
72 nouveaux états racines légaux score-blind, 24/phase, seed 20270371, exclus 144 anciens FENs avant scores. H3 + fermeture des rafles obligatoires, trait, historique réel/terminalité, coups de rafle complets. Poids CURRICULUM SHA256 319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1 ; 13 perturbations entières centrées (0 puis 2 par amplitude 1/2/5/10/20/40, seed 20270372), sans sélection. Bandes 25,100,400 cp fixées. 59 569 feuilles, 5 307 témoins, 672 actions, 936 racines-modèles, 774 397 contrôles feuilles, 20 662 changements de signe ; zéro violation et reconstruction entière exacte. Comparaisons sur mêmes cas admissibles : excès moyen certificat moins perte exacte et largeur moyenne des bornes feuilles admissibles.

| Bande | Admissibles | Excès ancien | Global resserré | Local | Largeur ancienne / globale / locale |
|---|---:|---:|---:|---:|---:|
| 25 |676/936|0.05023|0.02597|0.02338|2.9305 / 1.0660 / 1.0226|
|100|922/936|0.69689|0.45738|0.50385|2.9446 / 1.0690 / 1.0786|
|400|936/936|0.78982|0.54080|3.31182|2.9463 / 1.0723 / 2.8367|

La correction **globale** réduit la largeur moyenne de 63,6% et l'excès de certificat de 31,5% sur l'ensemble sans contraindre les poids. Le domaine local très étroit améliore encore un peu sur cas admis mais en exclut 27,8%; la bande 400 dégrade fortement le certificat, malgré la validité mathématique. Ne pas adopter le domaine local comme défaut ; il faut une optimisation contrainte utile et mesurer son coût. La marge globale est gratuite en opération (constante pré-calculable) et une prochaine expérience d'apprentissage matched peut l'isoler, mais aucun gain Elo ni temps complet mesuré ici. Ne pas perturber V7 PC.

## Reproduction
Code complet ci-dessous, lié à l'instrumentation scan_eval_probe du rapport mtdp-native-rounded-witness.md et aux binaires RC2. Rejouer les deux cohortes précédentes seeds 20270351/53 pour leurs logs ROOT (144 FENs). Compiler mêmes flags x86-64-v3 et objets RC2, remplacer scan_eval.o par scan_eval_probe.o. Exécuter trust <curriculum.pjtw.raw> <run.log> <holdout.log>. Source SHA256 d601994efacfdeb89d06cd04bdfba025e70929c2a7998bc9f61998354ffa3b8a, protocole c5362650ef54d0f759d6716de733cc90e6dbc63ff649d935e746a6c351ae2c87, log complet local 3d9619489ce7cc4a4d11298a8ea770779c562b90ed0763d9424a8e4cec1b86e8. Pas de transmission du corpus ni des poids.

```text
SETUP 72 672 59569 5307 1132 2984 0 173 0.045266052
MODEL 0 25 72 63 0 0 0 0 72 72 59569 175311.116874 63677.491874 61154.2764105
MODEL 0 100 72 63 0 0 2.66334889806 0 72 71 59569 175311.116874 63677.491874 64383.4213247
MODEL 0 400 72 63 0 0 197.657216633 0 72 69 59569 175311.116874 63677.491874 168978.097487
MODEL 1 25 72 63 0 0 0 0 72 72 59569 175311.116874 63677.491874 61154.2764105
MODEL 1 100 72 63 0 0 2.39529398139 0 72 71 59569 175311.116874 63677.491874 64383.4213247
MODEL 1 400 72 63 0 0 198.461162194 0 72 69 59569 175311.116874 63677.491874 168978.097487
MODEL 1 25 72 63 0 0 0 0 72 72 59569 175311.116874 63677.491874 61154.2764105
MODEL 1 100 72 63 0 0 2.57682699097 0 72 71 59569 175311.116874 63677.491874 64383.4213247
MODEL 1 400 72 63 0 0 196.715971115 0 72 69 59569 175311.116874 63677.491874 168978.097487
MODEL 2 25 72 63 0 0 0 0 72 72 59569 175313.075415 63679.4504157 61154.2764105
MODEL 2 100 72 63 0 0 3.57439909014 0 72 71 59569 175313.075415 63679.4504157 64383.4213247
MODEL 2 400 72 63 0 0 200.390745657 0 72 69 59569 175313.075415 63679.4504157 168978.097487
MODEL 2 25 72 63 0 0 0 0 72 72 59569 175313.170207 63679.5452074 61154.2764105
MODEL 2 100 72 63 0 0 3.61301056694 0 72 71 59569 175313.170207 63679.5452074 64383.4213247
MODEL 2 400 72 63 0 0 199.27204432 0 72 69 59569 175313.170207 63679.5452074 168978.097487
MODEL 5 25 72 63 1.098002 0 0 0 71 72 59569 175313.031665 63679.4066657 61154.2764105
MODEL 5 100 72 63 1.098002 0 0.9911277375 0 71 71 59569 175313.031665 63679.4066657 64383.4213247
MODEL 5 400 72 63 1.098002 0 206.277487156 0 71 68 59569 175313.031665 63679.4066657 168978.097487
MODEL 5 25 72 63 0 0 0 0 72 72 59569 175311.116874 63677.491874 61154.2764105
MODEL 5 100 72 63 0 0 3.7089292575 0 72 71 59569 175311.116874 63677.491874 64383.4213247
MODEL 5 400 72 63 0 0 198.852263349 0 72 69 59569 175311.116874 63677.491874 168978.097487
MODEL 10 25 48 40 5.37567466667 1.10333533333 1.10333533333 0 44 47 47858 140181.260952 51951.260952 49424.8779885
MODEL 10 100 72 63 43.3083613333 26.0696766667 31.8605029536 21 58 66 59569 175314.284374 63680.659374 64383.4213247
MODEL 10 400 72 63 43.3083613333 26.0696766667 224.515390219 21 58 64 59569 175314.284374 63680.659374 168978.097487
MODEL 10 25 71 63 2.891006 0 0 0 68 71 59561 175290.790399 63666.1653997 61146.2763945
MODEL 10 100 72 63 2.891006 0 4.80783244639 0 69 71 59569 175314.790415 63681.1654157 64383.4213247
MODEL 10 400 72 63 2.891006 0 206.104744133 0 69 68 59569 175314.790415 63681.1654157 168978.097487
MODEL 20 25 19 15 0.603006 0 0 0 16 19 28666 82627.7217347 31184.8467347 29436.3549121
MODEL 20 100 72 63 213.567062 161.403383333 160.532899184 87 41 47 59569 175336.78354 63703.1585407 64383.4213247
MODEL 20 400 72 63 213.567062 161.403383333 355.160245542 87 41 44 59569 175336.78354 63703.1585407 168978.097487
MODEL 20 25 7 3 1.28933733333 0 0 0 5 7 16012 44648.95651 17635.58151 16979.2839769
MODEL 20 100 72 63 80.89204 52.32702 63.746636815 27 52 61 59569 175509.68529 63876.0602907 64383.4213247
MODEL 20 400 72 63 80.89204 52.32702 268.4544016 27 52 58 59569 175509.68529 63876.0602907 168978.097487
MODEL 40 25 11 6 8.93733533333 6.93733533333 6.93733533333 1 10 10 26209 75250.2811957 26351.0311957 25152.7777187
MODEL 40 100 64 55 451.080064 392.720387333 393.787576467 242 32 36 56918 168543.443447 60757.568447 59819.354576
MODEL 40 400 72 63 539.777405333 473.417728667 664.708833251 284 36 37 59569 177621.023832 65987.3988324 168978.097487
MODEL 40 25 16 9 23.7633393333 19.5133393333 17.7633393333 9 13 13 38826 113082.075388 39426.575388 38194.905101
MODEL 40 100 66 57 420.695066 360.180395333 361.295596353 194 33 34 59369 174711.116474 63333.116474 64126.8531375
MODEL 40 400 72 63 535.739738667 470.975068 661.288707698 259 36 36 59569 175311.116874 63677.491874 168978.097487
TOTAL 25 676 577 43.9577006667 27.55401 25.80401 10 659 671 634115 1858264.83097 675963.830969 648414.410969
TOTAL 100 922 805 1213.53160133 992.700862667 1035.55398074 571 788 812 771546 2271913.84834 824780.098333 832163.842292
TOTAL 400 936 819 1417.27361533 1184.19287667 3777.85921287 678 795 789 774397 2281591.42912 830354.304118 2196715.26734
CHECKS 936 774397 20662
```

```cpp
#include "position.hpp"
#include "movegen.hpp"
#include "engine.hpp"
#include "scan_eval.hpp"
#include "bitbase.hpp"
#include <iostream>
#include <vector>
#include <random>
#include <unordered_set>
#include <algorithm>
#include <chrono>
#include <cmath>
#include <stdexcept>
#include <iomanip>
#include <cassert>
#include <fstream>
#include <sstream>
#include <array>
using namespace std; using namespace jass;
namespace jass::scan_eval { extern thread_local double mtdp_raw_white_cp; }
using Clock=chrono::steady_clock;
struct Aff {double m=0,lo=0,hi=0;};
constexpr double radii[3]={25,100,400};
struct Leaf { Position p; bool terminal=false; int fixed=0; double a=1,b=1,x0=0; array<Aff,3> strips; };
struct Node { bool ismax; int leaf=-1; vector<int> kids; };
struct Root { Color side; vector<Leaf> leaf; vector<Node> nodes; vector<int> actions; vector<double> c; vector<int> low; vector<vector<int>> high; int target=0; string fen; int phase=0; };
pair<double,double> slopes(const Position&p, Color root){
 int wm=popcount(p.white_men()),wk=popcount(p.white_kings()),bm=popcount(p.black_men()),bk=popcount(p.black_kings());
 bool near=wk==bk&&abs(wm-bm)<=1;
 double pos=bk?(wm+wk<=3?.125:near?.5:1.):1.;
 double neg=wk?(bm+bk<=3?.125:near?.5:1.):1.;
 return root==Color::White?make_pair(neg,pos):make_pair(pos,neg);
}
int tree(Root&r,const Position&p, vector<ZobristHash>&h,int d,int ply){
 if(r.nodes.size()>60000)throw runtime_error("cap");
 MoveList ml;generate_legal_moves(p,ml);
 bool loss=ml.empty(),draw=p.halfmove_clock()>=FIFTY_MOVE_PLIES||count(h.begin(),h.end(),p.hash())>=2;
 int i=r.nodes.size();r.nodes.push_back({p.side_to_move()==r.side,-1,{}});
 if(loss||draw||(d<=0&&ml[0].num_captures==0)){
  auto [a,b]=slopes(p,r.side);int j=r.leaf.size();r.leaf.push_back({p,loss||draw,loss?(p.side_to_move()==r.side?-30000+ply:30000-ply):0,a,b,0});r.nodes[i].leaf=j;return i;
 }
 h.push_back(p.hash());for(auto&m:ml){int child=tree(r,p.after(m),h,d-1,ply+1);r.nodes[i].kids.push_back(child);}h.pop_back();return i;
}
double q(const Root&r,int node,const vector<double>&v){
 auto &n=r.nodes[node];if(n.leaf>=0)return v[n.leaf];double best=n.ismax?-1e99:1e99;for(auto k:n.kids)best=n.ismax?max(best,q(r,k,v)):min(best,q(r,k,v));return best;
}
void witness(const Root&r,int node,const vector<double>&v,bool fixedmax,vector<int>&out){
 auto &n=r.nodes[node];if(n.leaf>=0){out.push_back(n.leaf);return;}
 if(n.ismax==fixedmax){int b=n.kids.front();for(auto k:n.kids)if(fixedmax?q(r,k,v)>q(r,b,v):q(r,k,v)<q(r,b,v))b=k;witness(r,b,v,fixedmax,out);}
 else for(auto k:n.kids)witness(r,k,v,fixedmax,out);
}
double rounding(double slope){return 1.-slope/2.;}
pair<double,double> bounds(const Leaf&l,double x,bool sharp=false){
 if(l.terminal)return {double(l.fixed),double(l.fixed)};
 double tangent=(l.x0<0?l.a:l.b)*x;
 double lo=l.a<=l.b?tangent:min(l.a*x,l.b*x);
 double hi=l.a<=l.b?max(l.a*x,l.b*x):tangent;
 double d=sharp?max(rounding(l.a),rounding(l.b))+1e-6:1.500001;return {min(20000.,lo-d),max(-20000.,hi+d)};
}
int exact_from_raw(const Leaf& l,double rawwhite,Color root){
 // Raw rounding is always white POV before the integer drawish scaling.
 int z=int(floor(rawwhite+.5));double x=root==Color::White?z:-z;double s=x<0?l.a:l.b;
 return clamp(int(x*s),-20000,20000);
}
Aff strip(const Leaf&l,double radius,Color side){
 if(l.terminal)return {0.,double(l.fixed),double(l.fixed)};
 double low=l.x0-radius,high=l.x0+radius;
 auto exact=[&](double x){return exact_from_raw(l,side==Color::White?x:-x,side);};
 if(exact(low)==exact(high))return {0.,double(exact(low)),double(exact(high))};
 vector<double> knots={low,high};for(double x:{-20000./l.a,0.,20000./l.b})if(low<x&&x<high)knots.push_back(x);
 auto g=[&](double x){return clamp(x*(x<0?l.a:l.b),-20000.,20000.);};
 vector<double> slopes={0.,l.a,l.b};
 for(size_t i=0;i<knots.size();i++)for(size_t j=i+1;j<knots.size();j++)slopes.push_back((g(knots[i])-g(knots[j]))/(knots[i]-knots[j]));
 Aff best;double width=1e99;
 for(double m:slopes){double a=1e99,b=-1e99;for(double x:knots){double r=g(x)-m*x;a=min(a,r);b=max(b,r);}if(b-a<width){width=b-a;best={m,a,b};}}
 double d=(high<0?rounding(l.a):low>0?rounding(l.b):max(rounding(l.a),rounding(l.b)))+1e-6;
 best.lo-=d;best.hi+=d;return best;
}
pair<double,double> local(const Leaf&l,double x,int b){auto s=l.strips[b];return {s.m*x+s.lo,s.m*x+s.hi};}
struct Result { vector<double> v,x; };
Result eval(const Root&r,scan_eval::ScanEvalNetwork&net,const vector<int>*ids=nullptr){
 Result z;z.v.resize(r.leaf.size());z.x.resize(r.leaf.size());
 auto one=[&](int i){auto &l=r.leaf[i];if(l.terminal){z.v[i]=l.fixed;z.x[i]=l.fixed;}else{int score=net.evaluate(l.p);double rw=scan_eval::mtdp_raw_white_cp;
 z.v[i]=l.p.side_to_move()==r.side?score:-score;z.x[i]=r.side==Color::White?rw:-rw;
 if(z.v[i]!=exact_from_raw(l,rw,r.side))throw runtime_error("raw reconstruction mismatch");
 }};
 if(ids)for(int i:*ids)one(i);else for(int i=0;i<int(r.leaf.size());++i)one(i);return z;
}
vector<int> witness_ids(const Root&r){auto a=r.low;for(auto&v:r.high)a.insert(a.end(),v.begin(),v.end());sort(a.begin(),a.end());a.erase(unique(a.begin(),a.end()),a.end());return a;}
double certificate(const Root&r,const Result&z,int mode=-2){
 auto bound=[&](int i){return mode>=0?local(r.leaf[i],z.x[i],mode):bounds(r.leaf[i],z.x[i],mode==-1);};
 double lo=1e99;for(int i:r.low)lo=min(lo,bound(i).first);
 double loss=0;for(int a=0;a<int(r.actions.size());++a)if(r.c[a]>0){
 double hi=-1e99;for(int i:r.high[a])hi=max(hi,bound(i).second);loss=max(loss,r.c[a]+hi-lo);
 }return loss;
}
int main(int argc,char**argv){
 unsetenv("MTDP_PACK16");unsetenv("JASS_DENSE_REMAP");
 string err;auto w=scan_eval::load_scan_weights(argv[1],&err);if(!w||w->fm_rank!=0||w->pat.empty())throw runtime_error(err);
 scan_eval::ScanEvalNetwork anchor(*w);vector<Root> roots;unordered_set<ZobristHash> keys;unordered_set<string> old;for(int file=2;file<argc;file++){ifstream f(argv[file]);string row;while(getline(f,row)){istringstream s(row);string x,fen;int a,b;if(s>>x>>a>>b>>fen&&x=="ROOT")old.insert(fen);}}if(old.size()!=144)throw runtime_error("old-root exclusion");mt19937 rng(20270371);int phaseCount[3]={};int caps=0,terminal_roots=0;auto begin=Clock::now();
 // Independent genuine legal random trajectories. One root per trajectory,
 // phase quotas determined from material, never from scores or teacher values.
 for(int attempt=0;attempt<1200&&roots.size()<72;attempt++){
   int phase=attempt%3;if(phaseCount[phase]>=24)continue;
   Position p=Position::start_position();vector<ZobristHash> hist;
   int until=phase==0?12+rng()%18:phase==1?35+rng()%50:80+rng()%100;
   for(int j=0;j<until;j++){MoveList ml;generate_legal_moves(p,ml);if(!ml.size()||p.halfmove_clock()>=FIFTY_MOVE_PLIES||count(hist.begin(),hist.end(),p.hash())>=2)break;hist.push_back(p.hash());p=p.after(ml[rng()%ml.size()]);}
   int countpieces=popcount(p.white_men()|p.white_kings()|p.black_men()|p.black_kings());
   int observed=countpieces>24?0:countpieces>12?1:2;if(observed!=phase||keys.count(p.hash())||old.count(p.to_fen()))continue;
   MoveList ml;generate_legal_moves(p,ml);if(ml.size()<2||p.halfmove_clock()>=FIFTY_MOVE_PLIES||count(hist.begin(),hist.end(),p.hash())>=2){terminal_roots++;continue;}
   Root r;r.side=p.side_to_move();r.fen=p.to_fen();r.phase=phase;auto h=hist;h.push_back(p.hash());
   try{for(auto&m:ml)r.actions.push_back(tree(r,p.after(m),h,2,1));}catch(const runtime_error&){caps++;continue;}
   auto z=eval(r,anchor);for(int i=0;i<int(r.leaf.size());++i){r.leaf[i].x0=z.x[i];for(int b=0;b<3;b++)r.leaf[i].strips[b]=strip(r.leaf[i],radii[b],r.side);}
   vector<double> score;for(auto node:r.actions)score.push_back(q(r,node,z.v));r.target=max_element(score.begin(),score.end())-score.begin();double best=score[r.target];
   // Target costs bounded in cp, terminal leaves are allowed.
   for(auto s:score)r.c.push_back(min(50.,max(0.,best-s-10.)));
   witness(r,r.actions[r.target],z.v,true,r.low);r.high.resize(r.actions.size());for(int a=0;a<int(r.actions.size());a++)if(r.c[a]>0)witness(r,r.actions[a],z.v,false,r.high[a]);
   keys.insert(p.hash());phaseCount[phase]++;roots.push_back(move(r));
 }
 double setup=chrono::duration<double>(Clock::now()-begin).count();if(roots.size()!=72)throw runtime_error("phase quotas");
 size_t leaves=0,wleaves=0,term=0,asym=0,actions=0;vector<vector<int>> ids;for(auto&r:roots){ids.push_back(witness_ids(r));leaves+=r.leaf.size();wleaves+=ids.back().size();actions+=r.actions.size();for(auto&l:r.leaf){term+=l.terminal;asym+=!l.terminal&&l.a!=l.b;}}
 cout<<setprecision(12)<<"SETUP "<<roots.size()<<" "<<actions<<" "<<leaves<<" "<<wleaves<<" "<<term<<" "<<asym<<" "<<caps<<" "<<terminal_roots<<" "<<setup<<"\n";
 for(int i=0;i<int(roots.size());++i)cout<<"ROOT "<<i<<" "<<roots[i].phase<<" "<<roots[i].fen<<" "<<roots[i].leaf.size()<<" "<<ids[i].size()<<"\n";

 mt19937 gen(20270372);int amps[]={0,1,1,2,2,5,5,10,10,20,20,40,40};
 struct Stat{size_t count=0,leaf=0,positive=0,zeroOld=0,zeroNew=0;double old=0,sharp=0,local=0,direct=0,oldWidth=0,sharpWidth=0,newWidth=0;};
 Stat totals[3];size_t leafChecks=0,rootChecks=0,signchange=0; 
 for(int amp:amps){scan_eval::ScanWeights v=*w;auto alter=[&](int a){return a+(amp?int(gen()%(2*amp+1))-amp:0);};
 for(auto&p:v.pat){p.mg=alter(p.mg);p.eg=alter(p.eg);}for(auto&x:v.ext_mg)x=alter(x);for(auto&x:v.ext_eg)x=alter(x);
 scan_eval::ScanEvalNetwork net(move(v));Stat model[3];
 for(int i=0;i<int(roots.size());i++){auto&r=roots[i];auto z=eval(r,net);
 for(int j=0;j<int(r.leaf.size());j++){auto&l=r.leaf[j];auto [lo,hi]=bounds(l,z.x[j]);auto [sl,sh]=bounds(l,z.x[j],true);if(z.v[j]<sl-1e-8||z.v[j]>sh+1e-8)throw runtime_error("sharp leaf violation");leafChecks++;if(!l.terminal)signchange+=(z.x[j]<0)!=(l.x0<0);
 for(int b=0;b<3;b++)if(l.terminal||abs(z.x[j]-l.x0)<=radii[b]){auto [ll,lh]=local(l,z.x[j],b);if(z.v[j]<ll-1e-8||z.v[j]>lh+1e-8)throw runtime_error("local leaf violation");
 for(auto s:{&model[b],&totals[b]}){s->leaf++;s->oldWidth+=hi-lo;s->sharpWidth+=sh-sl;s->newWidth+=lh-ll;}}
 }
 vector<double> score;for(auto a:r.actions)score.push_back(q(r,a,z.v));double best=*max_element(score.begin(),score.end());double direct=0,regret=0;for(int a=0;a<int(score.size());a++){if(r.c[a]>0)direct=max(direct,r.c[a]+score[a]-score[r.target]);if(score[a]==best)regret=max(regret,r.c[a]);}
 double oldcert=certificate(r,z),sharp=certificate(r,z,-1);
 if(regret>direct+1e-8||direct>sharp+1e-8||sharp>oldcert+1e-8)throw runtime_error("global cert violation");rootChecks++;
 for(int b=0;b<3;b++){bool in=true;for(int j:ids[i])if(!r.leaf[j].terminal&&abs(z.x[j]-r.leaf[j].x0)>radii[b]){in=false;break;}if(!in)continue;
 double lc=certificate(r,z,b);if(direct>lc+1e-8)throw runtime_error("local cert violation");
 bool positive=any_of(r.c.begin(),r.c.end(),[](double c){return c>0;});
 for(auto s:{&model[b],&totals[b]}){s->count++;s->positive+=positive;s->zeroOld+=oldcert==0;s->zeroNew+=lc==0;s->old+=oldcert;s->sharp+=sharp;s->local+=lc;s->direct+=direct;}}
 }
 for(int b=0;b<3;b++){auto s=model[b];cout<<"MODEL "<<amp<<" "<<radii[b]<<" "<<s.count<<" "<<s.positive<<" "<<s.old<<" "<<s.sharp<<" "<<s.local<<" "<<s.direct<<" "<<s.zeroOld<<" "<<s.zeroNew<<" "<<s.leaf<<" "<<s.oldWidth<<" "<<s.sharpWidth<<" "<<s.newWidth<<"\n";}
 }
 for(int b=0;b<3;b++){auto s=totals[b];cout<<"TOTAL "<<radii[b]<<" "<<s.count<<" "<<s.positive<<" "<<s.old<<" "<<s.sharp<<" "<<s.local<<" "<<s.direct<<" "<<s.zeroOld<<" "<<s.zeroNew<<" "<<s.leaf<<" "<<s.oldWidth<<" "<<s.sharpWidth<<" "<<s.newWidth<<"\n";}
 cout<<"CHECKS "<<rootChecks<<" "<<leafChecks<<" "<<signchange<<"\n";
}
```
