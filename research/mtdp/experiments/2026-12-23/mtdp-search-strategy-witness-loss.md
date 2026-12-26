# MTDP — apprentissage convexe via témoins de stratégie minimax (26 décembre 2026)

## Motivation
Le from scratch WDL RC2 (134 036 positions train) atteint une NLL 0,239667 contre 0,267832 pour CURRICULUM, mais perd le duel à −176,10 Elo. Le fit TREEQ à deux demi-coups + rafles n'a pas franchi la gate native, et le Scan-TREE25 warm-start n'a pas démontré de gain (−2,61 Elo). Il faut une cible explicitement décisionnelle, avec un coût d'entraînement maîtrisé et une garantie précise, plutôt qu'une simple amélioration WDL.

## Théorème
Fixer le jeu à information parfaite, trait, historique, terminalité, actions légales complètes et horizon. Pour chaque action a, Qθ(a) est le minimax exact de son sous-arbre, avec feuilles affines fθ(l)=θᵀφ(l)+b(l); les feuilles terminales sont constantes. Les stratégies témoins sont figées indépendamment de θ pendant l'optimisation. À partir d'une stratégie MAX (choisir un enfant à chaque MAX, conserver tous les enfants MIN), S⁻(t) est l'ensemble des feuilles accessibles au coup cible t. Lθ(t)=min_{l∈S⁻(t)} fθ(l) ≤ Qθ(t), puisque MAX peut imposer cette stratégie. Dualement une stratégie MIN (un enfant MIN, tous les enfants MAX) donne S⁺(a) et Uθ(a)=max_{u∈S⁺(a)} fθ(u) ≥ Qθ(a). La preuve est par induction sur l'arbre, sans supposer que le chemin principal reste le même.

Soit c(a)≥0 le coût de référence, par exemple le regret du professeur à horizon explicite (possiblement tronqué ou ε-tolérant), et c(t)=0. Définir
Lcert(θ)=max(0, max_{a:c(a)>0} [c(a)+Uθ(a)−Lθ(t)]).
C'est un maximum de fonctions affines en θ: c(a)+max_{u,l} (θᵀ[φ(u)−φ(l)]+b(u)−b(l)), donc une perte convexe. Nul besoin de matérialiser tous les couples : calculer le minimum et le maximum séparément. Si aθ maximise Qθ, soit c(aθ)=0, soit Uθ(aθ)≥Qθ(aθ)≥Qθ(t)≥Lθ(t). Dans les deux cas c(aθ)≤Lcert(θ). La borne tient avec des égalités et si les branches actives changent. La perte exacte Ltree=max(0,max_{a:c(a)>0}[c(a)+Qθ(a)−Qθ(t)]) est aussi majorée, mais n'est généralement pas convexe. Avec un professeur issu du même modèle affine et stratégies optimales à θ*, Lcert(θ*)=0 pour c(a)=Qθ*(t)−Qθ*(a). Cela ne garantit pas la réalisabilité pour Scan ni le gain Elo.

Les seuls gradients nécessaires sont les différences des deux feuilles extrêmes. Une PV seule ne suffit PAS : toutes les réponses du camp non fixé doivent être conservées. Pour le jeu réel, prendre les coups majoritaires avec trajets complets, traitement historique et terminalité identiques. La preuve concerne un minimax complet à horizon fixé ; elle n'est pas une garantie pour NMP/LMR/TT/coupures heuristiques ou une recherche de budget variable. Si une recherche sélective n'a pas fourni un témoin complet, abstention ou reconstruction conservatrice.

## Contrôle synthétique gelé
Arbres alternés MIN/MAX/MIN après chaque action, 2–5 actions par racine, 2–4 branches, 24 features linéaires corrélées; 800 train (seed 20270311), 1000 test disjoint (seed 20270312). Professeur linéaire réalisable, WDL binaire bruité par Bernoulli à partir du logit statique (ce n'est pas du self-play réel). Cinq seeds Adam 20270321–25, zéro init, 600 pas batch 16 et LR .02, L2 .001. WDL seul, WDL+.25 Ltree, WDL+.25 Lcert, mêmes racines et lots. Les deux bras décisionnels reçoivent les mêmes regrets de référence; le WDL seul ne reçoit pas cette information supplémentaire. Aucun réglage d'après le test.

Contrôle de la preuve : 20000 couples arbre/poids perturbés, 0 violation; 3039 pertes nulles. Au professeur, écart numérique maximal 2.220446049250313e-16. 15051 feuilles témoins sur 93419 feuilles complètes (−83.89% de feuilles à relire à chaque calcul, *pas* un gain de temps mesuré, coût initial d'extraction à inclure).

| Perte | NLL moyenne test | Regret moyen test | Coups optimaux | Certificats nuls |
|---|---:|---:|---:|---:|
| WDL | 0.650521 | 0.090414 | 70.98% | 17.46% |
| EXACT | 0.635542 | 0.004356 | 93.20% | 68.96% |
| CERT | 0.635193 | 0.003720 | 93.82% | 71.30% |
Lcert donne un regret inférieur à Ltree sur 4/5 seeds, réduction moyenne de 14,6 % sur ce scénario; 93,82% optima vs 93,20% et 70,98% WDL. Ce test favorable utilise un professeur réalisable, et un petit modèle linéaire. Pas une preuve de généralisation réelle, ni d'Elo, ni un gain de temps moteur.

## Expérience suivante
Laisser se terminer la génération PC 768k nouvelle (1,024M brut cumulé) et l'audit. Sur un sous-échantillon train score-blind séparé par partie, sélectionner coûts de référence stables H4/6/8 et/ou Scan deux budgets, extraire stratégies témoins de minimax conservateur complet à profondeur fixée, avec capture closure et historique exact. Mesurer nombre de feuilles réellement nécessaires, coûts d'extraction et itérations, taux de certificats et surconservatisme si professeur non réalisable. Sur même corpus WDL train, mêmes zéro init, architecture, seeds et budget, comparer WDL, WDL+Ltree et WDL+Lcert. Sélection sur nouvelles positions de validation par vraie recherche RC2 à budget fixe et WDL, puis tournoi apparié frais (minimum 400 parties). Ne pas toucher CURRICULUM; aucun résultat prétendu avant mesures.

## Reproduction
```javascript
let state=20270311;function rng(){state=(Math.imul(state,1664525)+1013904223)>>>0;return (state+.5)/4294967296;} 
const D=24, vec=()=>Array.from({length:D},()=>2*rng()-1), dot=(a,b)=>a.reduce((s,v,i)=>s+v*b[i],0), add=(a,b,k)=>a.map((v,i)=>v+k*b[i]), sig=x=>1/(1+Math.exp(-x));
const truth=vec().map(x=>x*.7), eps=1e-10;
function evalTree(t,w){if(t.f)return {v:dot(t.f,w)+t.b,f:t.f,b:t.b};let a=t.ch.map(x=>evalTree(x,w));return a.reduce((x,y)=>t.max?(x.v>=y.v?x:y):(x.v<=y.v?x:y));}
function witness(t,w,lower){if(t.f)return [t];if(t.max===lower){let v=t.ch.map(x=>evalTree(x,w).v);let idx=v.indexOf(t.max?Math.max(...v):Math.min(...v));return witness(t.ch[idx],w,lower);}return t.ch.flatMap(x=>witness(x,w,lower));}
function build(d,f,max){if(d===0)return {f,b:0};let k=2+Math.floor(rng()*3);return {max,ch:Array.from({length:k},()=>build(d-1,add(f,vec(),.42),!max))};}
function leaves(t){return t.f?1:t.ch.reduce((s,x)=>s+leaves(x),0)}
function root(){let f=vec(),actions=Array.from({length:2+Math.floor(rng()*4)},()=>build(3,add(f,vec(),.28),false));let q=actions.map(t=>evalTree(t,truth).v),t=q.indexOf(Math.max(...q)),c=q.map(x=>q[t]-x);let low=witness(actions[t],truth,true),up=actions.map(a=>witness(a,truth,false));return {f,y:rng()<sig(dot(f,truth)/1.5)?1:0,actions,c,t,low,up};}
function extremes(ls,w,lower){return ls.map(x=>({...x,v:dot(x.f,w)+x.b})).reduce((x,y)=>lower?(x.v<=y.v?x:y):(x.v>=y.v?x:y));}
function loss(r,w,cert){let a=cert?extremes(r.low,w,true):evalTree(r.actions[r.t],w),best=0,g=null;for(let i=0;i<r.c.length;i++){if(r.c[i]<=eps)continue;let b=cert?extremes(r.up[i],w,false):evalTree(r.actions[i],w),v=r.c[i]+b.v-a.v;if(v>best){best=v;g=b.f.map((x,j)=>x-a.f[j]);}}return {v:best,g};}
const train=Array.from({length:800},root);state=20270312;const test=Array.from({length:1000},root);
let checks=0,viol=0,certificateZero=0, leafCount=0,witnessCount=0,teacherMax=0,ratioSum=0;
for(let r of test){let full=r.actions.reduce((s,t)=>s+leaves(t),0),wit=r.low.length+r.up.reduce((s,l,i)=>s+(r.c[i]>eps?l.length:0),0);leafCount+=full;witnessCount+=wit;teacherMax=Math.max(teacherMax,loss(r,truth,true).v);for(let z=0;z<20;z++){let w=add(truth,vec(),z*.12),v=r.actions.map(t=>evalTree(t,w).v),a=v.indexOf(Math.max(...v));let h=loss(r,w,true).v,h0=loss(r,w,false).v;checks++;if(h+eps<r.c[a]||h+eps<h0)viol++;if(h<eps)certificateZero++;}}
function measure(w){let nll=0,regret=0,optimal=0,cert=0;for(let r of test){let p=sig(dot(r.f,w)/1.5);nll-=r.y?Math.log(Math.max(p,1e-15)):Math.log(Math.max(1-p,1e-15));let v=r.actions.map(t=>evalTree(t,w).v),a=v.indexOf(Math.max(...v));regret+=r.c[a];optimal+=r.c[a]<=eps;cert+=loss(r,w,true).v<eps;}return {nll:nll/test.length,regret:regret/test.length,optimal:optimal/test.length,cert:cert/test.length};}
function fit(mode,seed){state=seed;let w=Array(D).fill(0),m=w.slice(),v=w.slice();for(let i=1;i<=600;i++){let g=Array(D).fill(0);for(let j=0;j<16;j++){let r=train[Math.floor(rng()*train.length)],p=sig(dot(r.f,w)/1.5);for(let k=0;k<D;k++)g[k]+=(p-r.y)*r.f[k]/1.5/16;if(mode!=='WDL'){let l=loss(r,w,mode==='CERT');if(l.g)for(let k=0;k<D;k++)g[k]+=.25*l.g[k]/16;}}for(let k=0;k<D;k++){g[k]+=.001*w[k];m[k]=.9*m[k]+.1*g[k];v[k]=.999*v[k]+.001*g[k]*g[k];w[k]-=.02*m[k]/(1-.9**i)/(Math.sqrt(v[k]/(1-.999**i))+1e-8);}}return measure(w);}
let result={checks,viol,certificateZero,leafCount,witnessCount,teacherMax,teacher:measure(truth),runs:[]};for(let seed=20270321;seed<20270326;seed++)for(let mode of ['WDL','EXACT','CERT'])result.runs.push({seed,mode,...fit(mode,seed)}); return result;
```
Le code est le corps d'une fonction JS; le lancer dans Node en l'enveloppant dans `console.log(JSON.stringify((()=>{ ... })(),null,2))`. Résultats bruts JSON :
```json
{
  "checks": 20000,
  "viol": 0,
  "certificateZero": 3039,
  "leafCount": 93419,
  "witnessCount": 15051,
  "teacherMax": 2.220446049250313e-16,
  "teacher": {
    "nll": 0.6341521090712564,
    "regret": 0,
    "optimal": 1,
    "cert": 1
  },
  "runs": [
    {
      "seed": 20270321,
      "mode": "WDL",
      "nll": 0.6470819951289348,
      "regret": 0.0805601604685866,
      "optimal": 0.731,
      "cert": 0.183
    },
    {
      "seed": 20270321,
      "mode": "EXACT",
      "nll": 0.6357647650742642,
      "regret": 0.004716510963396839,
      "optimal": 0.929,
      "cert": 0.692
    },
    {
      "seed": 20270321,
      "mode": "CERT",
      "nll": 0.6354202339735514,
      "regret": 0.0031855825663661555,
      "optimal": 0.944,
      "cert": 0.719
    },
    {
      "seed": 20270322,
      "mode": "WDL",
      "nll": 0.6561764853138298,
      "regret": 0.0878756401225452,
      "optimal": 0.703,
      "cert": 0.199
    },
    {
      "seed": 20270322,
      "mode": "EXACT",
      "nll": 0.636347749994455,
      "regret": 0.0035845992689461756,
      "optimal": 0.94,
      "cert": 0.74
    },
    {
      "seed": 20270322,
      "mode": "CERT",
      "nll": 0.6362508882181817,
      "regret": 0.0033901673200334975,
      "optimal": 0.945,
      "cert": 0.75
    },
    {
      "seed": 20270323,
      "mode": "WDL",
      "nll": 0.6511652503962834,
      "regret": 0.09878497429217749,
      "optimal": 0.707,
      "cert": 0.162
    },
    {
      "seed": 20270323,
      "mode": "EXACT",
      "nll": 0.6349036995581547,
      "regret": 0.003954830128347459,
      "optimal": 0.93,
      "cert": 0.675
    },
    {
      "seed": 20270323,
      "mode": "CERT",
      "nll": 0.6347281617928975,
      "regret": 0.004236509475437437,
      "optimal": 0.929,
      "cert": 0.697
    },
    {
      "seed": 20270324,
      "mode": "WDL",
      "nll": 0.6528645398739392,
      "regret": 0.09792155011944068,
      "optimal": 0.698,
      "cert": 0.181
    },
    {
      "seed": 20270324,
      "mode": "EXACT",
      "nll": 0.6369367703395187,
      "regret": 0.005127810120112906,
      "optimal": 0.927,
      "cert": 0.703
    },
    {
      "seed": 20270324,
      "mode": "CERT",
      "nll": 0.6359718198589712,
      "regret": 0.004793990942584394,
      "optimal": 0.925,
      "cert": 0.704
    },
    {
      "seed": 20270325,
      "mode": "WDL",
      "nll": 0.645317244733857,
      "regret": 0.08692544677253784,
      "optimal": 0.71,
      "cert": 0.148
    },
    {
      "seed": 20270325,
      "mode": "EXACT",
      "nll": 0.6337560906800057,
      "regret": 0.004396904384567263,
      "optimal": 0.934,
      "cert": 0.638
    },
    {
      "seed": 20270325,
      "mode": "CERT",
      "nll": 0.6335938595805604,
      "regret": 0.0029938779741661295,
      "optimal": 0.948,
      "cert": 0.695
    }
  ]
}
```
