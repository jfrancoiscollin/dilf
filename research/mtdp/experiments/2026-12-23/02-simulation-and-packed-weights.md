# Journal expérimental MTDP — 23–24 décembre 2026

Compilation des notes scientifiques de la session ; résultats historiques, non déployés et à interpréter sous les hypothèses indiquées. Les résultats isolés ou négatifs sont conservés. Les références aux opérations de connexion et aux chemins de stockage privé sont omises.

## 23 décembre, 11h50 — Préordre de simulation alternée et récupération des poids

**Nouveau résultat mathématique.** On généralise la dominance par inclusion exacte des réponses à un certificat qui peut comparer deux états géométriquement différents. Il est indépendant des valeurs numériques de l'évaluation, sous l'hypothèse explicite d'une famille d'évaluations à coupure factorisant par la même signature de feuille. À h=4, 23 des 256 actions (9,0 %) des positions ordinaires sont éliminables dans la famille testée ; aucune avec la signature du plateau complet. Ce n'est pas encore une accélération de Jass.

### Préordre structurel

Fixer un horizon fini, alternance MAX/MIN, gains terminaux W/L strictement extérieurs à l'intervalle de l'évaluation de coupure, et signature F indépendante des poids. À h=0, deux feuilles non terminales ne sont comparables que si F est la même ; une victoire MAX domine tout et tout domine une défaite MAX. Pour deux états non terminaux x,y ayant même joueur au trait et même horizon, définir x ≽ₕ y comme suit :

- MAX : pour tout successeur y' de y, il existe un successeur x' de x tel que x' ≽ₕ₋₁ y'.

- MIN : pour tout successeur x' de x, il existe un successeur y' de y tel que x' ≽ₕ₋₁ y'.

Par induction, Vₕ(x) ≥ Vₕ(y) pour tout évaluateur E=f∘F dans l'intervalle admis. À MAX, choisir un maximisant y' puis son témoin x' ; à MIN, choisir un minimisant x' puis son témoin y'. La réflexivité est immédiate ; la transitivité compose les témoins (en particulier les cas terminaux extrêmes). Contrairement à l'inclusion brute des réponses identiques, les témoins peuvent être des états distincts et la relation est récursive. Une action racine dominée peut être éliminée sans diminution de la valeur optimale ; en cas d'équivalence, garder une action représentante (l'identité du coup optimal à égalité n'est pas garantie). Si |E−E_F|≤η uniformément à la coupure, appliquer la non-expansivité de minimax et obtenir un regret au plus 2η pour une action certifiée dominée dans E_F ; il faut une borne réelle sur η pour Jass.

On peut stocker à chaque profondeur la signature canonique (trait, ensemble sans multiplicité des identifiants des signatures enfants), avec les terminaux et F comme cas de base. L'égalité de cette signature est une condition suffisante d'égalité de valeur pour tous les évaluateurs de la famille ; le préordre donne davantage de comparaisons que l'inclusion des ensembles d'enfants identiques. Les historiques et règles de nulle doivent être des entrées/terminaux exacts pour un jeu complet ; le prototype suivant est à horizon borné sans historique de nulle antérieur, pas une preuve WDL.

### Contrôle reproductible

256 positions à quatre pions (deux blancs et deux noirs, cases 11–40) et 24 positions ordinaires issues d'autoparties uniformes de 30–82 demi-coups, au moins quatre pièces de chaque côté, 2+ actions racine, deux seeds indépendantes 33771 et 54131 et déduplication globale. Générateur 10×10, prises dans quatre directions, dames volantes, pièces capturées restent obstacles jusqu'à fin de prise, majorité obligatoire, promotion en fin de coup. Horizon 2 et 4. F=(pions, dames, somme d'avancement, somme de centralité) par couleur ; deuxième variante F=plateau complet et trait. Cinq évaluateurs linéaires distincts (coefficients dans le script), comparés par minimax explicite ; vérification de chaque égalité de classe, chaque relation certifiée et maximum racine après élagage. Aucun score n'est utilisé pour construire les signatures ni la relation.

| Cohorte | Seed | h | Signature | Actions | Éliminables | Paires comparables | Sens strict seul | États visités | Classes |
| --- | ---: | ---: | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| four | 33771 | 2 | feature | 436 | 100 | 105 | 11 | 1690 | 981 |
| four | 33771 | 2 | board | 436 | 5 | 10 | 10 | 1690 | 1690 |
| four | 33771 | 4 | feature | 436 | 60 | 73 | 60 | 11023 | 6132 |
| four | 33771 | 4 | board | 436 | 11 | 19 | 19 | 11023 | 10969 |
| four | 54131 | 2 | feature | 430 | 112 | 121 | 18 | 1684 | 965 |
| four | 54131 | 2 | board | 430 | 7 | 16 | 15 | 1684 | 1682 |
| four | 54131 | 4 | feature | 430 | 78 | 97 | 76 | 10611 | 5892 |
| four | 54131 | 4 | board | 430 | 18 | 36 | 29 | 10611 | 10514 |
| ordinary | 33771 | 2 | feature | 116 | 60 | 137 | 7 | 1237 | 182 |
| ordinary | 33771 | 2 | board | 116 | 0 | 0 | 0 | 1237 | 1237 |
| ordinary | 33771 | 4 | feature | 116 | 12 | 22 | 8 | 50264 | 3423 |
| ordinary | 33771 | 4 | board | 116 | 0 | 0 | 0 | 50264 | 50249 |
| ordinary | 54131 | 2 | feature | 140 | 72 | 180 | 6 | 1189 | 208 |
| ordinary | 54131 | 2 | board | 140 | 0 | 0 | 0 | 1189 | 1189 |
| ordinary | 54131 | 4 | feature | 140 | 11 | 15 | 8 | 47075 | 3555 |
| ordinary | 54131 | 4 | board | 140 | 0 | 0 | 0 | 47075 | 47066 |

5 600 contrôles de valeur racine (280 racines × 2 horizons × 2 signatures × 5 modèles), zéro divergence. Pour quatre pions h=4, 170/1091 paires comparables avec F agrégée, contre 28 par inclusion structurelle simple ; 138/866 actions éliminables (15,9 %). Sur positions ordinaires h=4, 37/1446 paires comparables contre 16 par inclusion ; 23/256 actions (9,0 %), 6 978 classes contre 97 339 états visités (comptage par racine, pas une compression de corpus). Avec F plateau exact, 0 action ordinaire éliminée aux deux horizons. L'algorithme construit tout l'arbre et le coût n'est pas éludé : avec plateau complet h4, 1 437 556 appels distincts au préordre sur les 24 racines ; avec F agrégée, 66 216. **No-go d'une intégration naïve** : la relation est une référence théorique/oracle de certification, pas un accélérateur mesuré. Les scores Jass ne se factorisent pas a priori par F agrégée. Suite : chercher un certificat géométrique local qui implique la relation sans déployer tout l'arbre (ou bien une borne d'écart à la coupure réellement entraînée).

### Récupération du modèle TURNOVER

Deuxième piste mieux étayée : [statut job 0977](https://github.com/jfrancoiscollin/jass-control/blob/main/status/home-0977-l3-pure-turnover1to1-train-v1.json), artefact compressé 1 528 045 octets. [Constructeur de capsule](https://github.com/jfrancoiscollin/jass/blob/03c0c0b1532d08d2a262aeb240332c11f6e053d6/jobs/tools/r2_pause_capsule.py#L81-L111) inclut ce job et copie/vérifie son préfixe. [Handoff septembre](https://github.com/jfrancoiscollin/jass/blob/develop/docs/experiments/L3_CHINOOK_PAUSE_HANDOFF_V1_20260923.md) : capsule + Git est le point de reprise. Chemin candidat :

[Détail opérationnel omis ; seules les empreintes des modèles sont nécessaires à la reproductibilité.]

[Détail opérationnel omis ; seules les empreintes des modèles sont nécessaires à la reproductibilité.]

### Script autonome

```javascript
const P=[null],B=Array.from({length:10},()=>Array(10).fill(0));
for(let r=0;r<10;r++)for(let c=0;c<10;c++)if((r+c)%2){B[r][c]=P.length;P.push([r,c])}
const D=[[-1,-1],[-1,1],[1,-1],[1,1]],id=(r,c)=>B[r]?.[c]||0;
const R=P.map(p=>p&&D.map(([dr,dc])=>{let [r,c]=p,l=[];for(let n=id(r+=dr,c+=dc);n;n=id(r+=dr,c+=dc))l.push(n);return l}));
function moves(a,t){
 let cap=[],quiet=[],max=0;
 for(let s=1;s<=50;s++){const pc=a[s];if(Math.sign(pc)!==t)continue;const k=Math.abs(pc)===2;a[s]=0;
 function dfs(n,dead,path){
  let any=false;
  for(const ray of R[n]){let j=0;if(k)while(j<ray.length&&!a[ray[j]])j++;if(j>=ray.length)continue;
   const e=ray[j];if(Math.sign(a[e])!==-t||dead.includes(e))continue;
   for(let i=j+1;i<ray.length&&!a[ray[i]];i++){any=true;dfs(ray[i],dead.concat(e),path.concat(ray[i]));if(!k)break}}
  if(!any&&dead.length){if(dead.length>max){cap=[];max=dead.length}if(dead.length===max)cap.push({s,y:n,dead,path,pc})}
 }
 dfs(s,[],[s]);
 for(let i=0;i<4;i++){if(!k&&(t===1?i>=2:i<2))continue;for(let y of R[s][i]){if(a[y])break;quiet.push({s,y,dead:[],path:[s,y],pc});if(!k)break}}
 a[s]=pc;
 }
 return max?cap:quiet;
}
function play(a,t,m){const b=a.slice();b[m.s]=0;for(let d of m.dead)b[d]=0;b[m.y]=Math.abs(m.pc)===2||(t===1?m.y<=5:m.y>=46)?2*t:t;return b}
function rng(seed){let z=seed>>>0;return ()=>{z^=z<<13;z^=z>>>17;z^=z<<5;return(z>>>0)/4294967296}}
function mkco(seed,n,kind,seen){let r=rng(seed),out=[];while(out.length<n){let a=new Int8Array(51),t=1;
if(kind==='four'){for(let p of [1,1,-1,-1]){let i;do{i=11+Math.floor(r()*30)}while(a[i]);a[i]=p}}
else{for(let i=1;i<=20;i++)a[i]=-1;for(let i=31;i<=50;i++)a[i]=1;let len=30+Math.floor(r()*53);if(len%2)len++;
for(let k=0;k<len;k++){let ms=moves(a,t);if(!ms.length)break;a=play(a,t,ms[Math.floor(r()*ms.length)]);t=-t}
if(t!==1||[...a].filter(v=>v>0).length<4||[...a].filter(v=>v<0).length<4)continue;}
let key=a.join(',');if(seen.has(key)||moves(a,1).length<2)continue;seen.add(key);out.push(a)}return out}
function feat(a){let f=[0,0,0,0,0,0,0,0];for(let i=1;i<=50;i++){let p=a[i];if(!p)continue;let j=p>0?0:4;let [r,c]=P[i];f[j+(Math.abs(p)-1)]++;f[j+2]+=p>0?9-r:r;f[j+3]+=Math.min(c,9-c)}return f}
const weights=[[100,300,0,0],[100,310,3,1],[70,290,-3,8],[110,210,7,-4],[85,400,1,6]];
function vec(a){let f=feat(a);return weights.map(w=>w.reduce((s,v,i)=>s+v*(f[i]-f[i+4]),0))}
function root(a,h,mode){
let ids=new Map(),sym=[],memo=new Map(),relMemo=new Map(),checks=0,comparisons=0;
function intern(key,o){if(ids.has(key))return ids.get(key);let id=sym.length;sym.push(o);ids.set(key,id);return id}
function tree(a,t,h){let board=t+':'+a.join(','),key=h+':'+board;if(memo.has(key))return memo.get(key);
let ms=moves(a,t),ans;
if(!ms.length){let term=t===1?-1:1;ans={id:intern('T'+term,{term,v:Array(5).fill(term*100000)}),v:Array(5).fill(term*100000)}}
else if(!h){let k='F'+(mode==='board'?board:feat(a).join(',')),v=vec(a);ans={id:intern(k,{term:0,v}),v}}
else{let ch=ms.map(m=>tree(play(a,t,m),-t,h-1));let set=[...new Set(ch.map(z=>z.id))].sort((a,b)=>a-b),v=weights.map((_,j)=>(t===1?Math.max:Math.min)(...ch.map(z=>z.v[j])));
ans={id:intern(h+':'+t+':'+set.join(','),{t,set,v}),v}}
checks++;if(sym[ans.id].v.some((x,i)=>x!==ans.v[i]))throw Error('class mismatch');memo.set(key,ans);return ans}
function ge(a,b){if(a===b)return true;let k=a+':'+b;if(relMemo.has(k))return relMemo.get(k);let A=sym[a],B=sym[b],r=false;
if(A.term===1||B.term===-1)r=true;
else if(A.term===-1||B.term===1)r=false;
else if(!A.set||!B.set||A.t!==B.t)r=false;
else if(A.t===1)r=B.set.every(bc=>A.set.some(ac=>ge(ac,bc)));
else r=A.set.every(ac=>B.set.some(bc=>ge(ac,bc)));
relMemo.set(k,r);if(r&&A.v.some((x,i)=>x<B.v[i]))throw Error('relation violation');return r}
let ms=moves(a,1),children=ms.map(m=>tree(play(a,1,m),-1,h-1));
let pruned=new Set(),eq=0,strict=0,struct=0,sim=0,pairs=0;
for(let i=0;i<ms.length;i++)for(let j=i+1;j<ms.length;j++){pairs++;let x=children[i],y=children[j];let A=sym[x.id],B=sym[y.id];let ij=ge(x.id,y.id),ji=ge(y.id,x.id);
if(x.id===y.id)eq++;
if(A.set&&B.set&&A.t===-1&&B.t===-1&&(A.set.every(z=>B.set.includes(z))||B.set.every(z=>A.set.includes(z))))struct++;
if(ij||ji)sim++;
if(ij!==ji)strict++;
if(ij)pruned.add(j);else if(ji)pruned.add(i);
}
let kept=children.filter((_,i)=>!pruned.has(i));if(!kept.length)throw Error('no retained move');
for(let j=0;j<5;j++)if(Math.max(...kept.map(x=>x.v[j]))!==Math.max(...children.map(x=>x.v[j])))throw Error('root loss');
return {roots:1,actions:ms.length,pairs,eq,strict,struct,sim,removed:pruned.size,checks,classes:sym.length,relationCalls:relMemo.size,rootModels:5};
}
let seen=new Set();
for(let kind of ['four','ordinary'])for(let seed of [33771,54131]){
let co=mkco(seed,kind==='four'?128:12,kind,seen);
for(let h of [2,4])for(let mode of ['feature','board']){
let total={},start=Date.now(); for(let a of co){let s=root(a,h,mode);for(let [k,v] of Object.entries(s))total[k]=(total[k]||0)+v;}
console.log(JSON.stringify({kind,seed,h,mode,...total,ms:Date.now()-start}));
}}
```

## 23 décembre, 12h — Coût total du préordre : certificat à budget limité

**Décision : no-go du calcul récursif à la volée.** Le certificat reste exact, mais la génération et le parcours nécessaires pour le démontrer effacent le gain. À h=4 et 5, aucun des 544 coups candidats des positions ordinaires n'a pu être économisé sous les budgets testés. Ne pas répéter des variants de budgets ni les brancher dans Jass sur cette base.

### Principe

Au lieu de construire tout l'arbre et son quotient, la relation x≽y est interrogée à la demande : tester d'abord l'identité exacte de l'état, mémoriser les réponses prouvées/réfutées, puis chercher les témoins en court-circuit. Chaque paire non cachée consomme une unité de budget. Si le budget est épuisé, résultat inconnu (ni vrai ni faux), et le coup est conservé. Ne jamais mémoriser inconnu comme une réfutation. Pour préserver également le départage déterministe, n'écarter un coup que si un coup précédent conservé le domine. Si un coup dominant a la même valeur, il est déjà prioritaire selon l'ordre témoin. En cas de coût nul, cette construction reste une preuve exacte pour les évaluations E=f∘F, mais le coût n'est pas nul dans la pratique.

### Protocole et résultats

Même générateur et modèle linéaire synthétique précédents (coefficients 100,310,3,1), score terminal ±100000 ; 4 seeds 33771/54131 (référence précédente), 86653/91373 (nouveaux contrôles), 512 positions à quatre pions et 48 ordinaires distinctes ; horizon 2,4,5. Cinq bras : alpha-bêta de référence sans certificat, signature agrégée avec budget 16/64/256 interrogations de paires par racine (f16/f64/f256), ou plateau exact avec budget 64 (b64). Tous partagent le même cache de génération, y compris réutilisation des générations faites par le certificat dans la recherche ; ordre des coups inchangé. Trois répétitions avec ordre des bras inversé à la deuxième. Temps médian par seed, rapports candidat/témoin (1 = identique). 6 720 comparaisons racine/horizon/bras, répétées trois fois (20 160), **même score et même chemin du meilleur coup**, aucune divergence ; pas de TT de scores ni de réductions sélectives, aucun modèle entraîné. Les mesures de temps sont indicatives (JS et environnement cloud).

| Cohorte | h | Bras | Actions écartées | Visites alpha-bêta | Générations uniques totales | Rapports temps (4 seeds) |
| --- | ---: | --- | ---: | --- | --- | --- |
| four | 2 | f16 | 243/1722 | 5343 → 4750 | 5854 → 6874 | 1.41 / 1.35 / 1.26 / 1.56 |
| four | 2 | f64 | 408/1722 | 5343 → 4367 | 5854 → 7000 | 1.48 / 1.53 / 1.72 / 1.67 |
| four | 2 | f256 | 408/1722 | 5343 → 4367 | 5854 → 7000 | 1.71 / 1.74 / 1.44 / 1.60 |
| four | 2 | b64 | 23/1722 | 5343 → 5297 | 5854 → 7218 | 1.77 / 1.32 / 1.14 / 1.58 |
| four | 4 | f16 | 19/1722 | 35607 → 35530 | 27706 → 28434 | 1.06 / 1.33 / 1.16 / 1.19 |
| four | 4 | f64 | 36/1722 | 35607 → 35462 | 27706 → 30749 | 1.19 / 1.76 / 1.41 / 1.51 |
| four | 4 | f256 | 114/1722 | 35607 → 34288 | 27706 → 35396 | 1.85 / 2.17 / 2.09 / 1.92 |
| four | 4 | b64 | 35/1722 | 35607 → 35486 | 27706 → 30620 | 1.13 / 1.41 / 1.24 / 1.32 |
| four | 5 | f16 | 17/1722 | 103677 → 103592 | 63391 → 63767 | 1.14 / 1.06 / 1.01 / 1.04 |
| four | 5 | f64 | 25/1722 | 103677 → 103530 | 63391 → 65108 | 1.42 / 1.69 / 1.18 / 1.52 |
| four | 5 | f256 | 51/1722 | 103677 → 103293 | 63391 → 69720 | 1.42 / 1.80 / 1.56 / 1.81 |
| four | 5 | b64 | 26/1722 | 103677 → 103528 | 63391 → 65042 | 1.16 / 1.10 / 1.14 / 1.16 |
| ordinary | 2 | f16 | 3/544 | 2121 → 2115 | 2169 → 2252 | 1.07 / 0.96 / 1.03 / 0.83 |
| ordinary | 2 | f64 | 31/544 | 2121 → 2051 | 2169 → 2606 | 1.44 / 1.31 / 1.34 / 1.20 |
| ordinary | 2 | f256 | 149/544 | 2121 → 1762 | 2169 → 3892 | 2.34 / 2.23 / 3.07 / 2.24 |
| ordinary | 2 | b64 | 0/544 | 2121 → 2121 | 2169 → 2713 | 1.36 / 1.15 / 1.28 / 1.26 |
| ordinary | 4 | f16 | 0/544 | 47001 → 47001 | 35454 → 35581 | 0.94 / 0.98 / 1.07 / 0.97 |
| ordinary | 4 | f64 | 0/544 | 47001 → 47001 | 35454 → 35809 | 0.97 / 0.97 / 1.03 / 0.98 |
| ordinary | 4 | f256 | 0/544 | 47001 → 47001 | 35454 → 36307 | 0.98 / 0.95 / 1.26 / 1.05 |
| ordinary | 4 | b64 | 0/544 | 47001 → 47001 | 35454 → 35803 | 0.87 / 0.91 / 1.15 / 1.04 |
| ordinary | 5 | f16 | 0/544 | 232324 → 232324 | 128169 → 128205 | 1.12 / 0.96 / 0.96 / 0.96 |
| ordinary | 5 | f64 | 0/544 | 232324 → 232324 | 128169 → 128356 | 0.95 / 0.97 / 0.97 / 1.01 |
| ordinary | 5 | f256 | 0/544 | 232324 → 232324 | 128169 → 128726 | 1.00 / 1.04 / 1.09 / 0.96 |
| ordinary | 5 | b64 | 0/544 | 232324 → 232324 | 128169 → 128347 | 1.08 / 1.03 / 1.15 / 1.03 |

Exemple : h2 ordinaire f256 retire 149/544 actions et 359 visites (−16,9 %) mais la génération totale monte de 2 169 à 3 892 (+79,4 %) ; médianes de temps 2,23 à 3,07 fois plus longues. H4 et h5 ordinaires : zéro action éliminée pour chaque budget, générations toutes en hausse ; fluctuations de temps non interprétées comme gains. H4 quatre pions : f256 enlève 114/1722 actions, 3,7 % des visites, mais +27,8 % de générations. Ce contrôle montre pourquoi compter les coups supprimés est insuffisant. Il ne réfute pas le théorème ; il réfute l'intérêt de ces implémentations au budget testé.

### Suite

Passer d'un certificat qui requiert la génération de l'arbre à un **garde géométrique local prouvé avant expansion**, avec un coût constant ou proportionnel aux quelques cases affectées par le coup. Ne réexaminer la simulation alternée que si l'on prouve une telle condition facilement calculable ou si les signatures sont déjà disponibles sans recomputation. La capsule R2 reste la piste de récupération des poids ; aucun progrès sur accès cette session.

### Script autonome

```javascript
const P=[null],B=Array.from({length:10},()=>Array(10).fill(0));
for(let r=0;r<10;r++)for(let c=0;c<10;c++)if((r+c)%2){B[r][c]=P.length;P.push([r,c])}
const D=[[-1,-1],[-1,1],[1,-1],[1,1]],id=(r,c)=>B[r]?.[c]||0;
const R=P.map(p=>p&&D.map(([dr,dc])=>{let [r,c]=p,l=[];for(let n=id(r+=dr,c+=dc);n;n=id(r+=dr,c+=dc))l.push(n);return l}));
function moves(a,t){
 let cap=[],quiet=[],max=0;
 for(let s=1;s<=50;s++){const pc=a[s];if(Math.sign(pc)!==t)continue;const k=Math.abs(pc)===2;a[s]=0;
 function dfs(n,dead,path){
  let any=false;
  for(const ray of R[n]){let j=0;if(k)while(j<ray.length&&!a[ray[j]])j++;if(j>=ray.length)continue;
   const e=ray[j];if(Math.sign(a[e])!==-t||dead.includes(e))continue;
   for(let i=j+1;i<ray.length&&!a[ray[i]];i++){any=true;dfs(ray[i],dead.concat(e),path.concat(ray[i]));if(!k)break}}
  if(!any&&dead.length){if(dead.length>max){cap=[];max=dead.length}if(dead.length===max)cap.push({s,y:n,dead,path,pc})}
 }
 dfs(s,[],[s]);
 for(let i=0;i<4;i++){if(!k&&(t===1?i>=2:i<2))continue;for(let y of R[s][i]){if(a[y])break;quiet.push({s,y,dead:[],path:[s,y],pc});if(!k)break}}
 a[s]=pc;
 }
 return max?cap:quiet;
}
function play(a,t,m){const b=a.slice();b[m.s]=0;for(let d of m.dead)b[d]=0;b[m.y]=Math.abs(m.pc)===2||(t===1?m.y<=5:m.y>=46)?2*t:t;return b}
function rng(seed){let z=seed>>>0;return ()=>{z^=z<<13;z^=z>>>17;z^=z<<5;return(z>>>0)/4294967296}}
function mkco(seed,n,kind,seen){let r=rng(seed),out=[];while(out.length<n){let a=new Int8Array(51),t=1;
if(kind==='four'){for(let p of [1,1,-1,-1]){let i;do{i=11+Math.floor(r()*30)}while(a[i]);a[i]=p}}
else{for(let i=1;i<=20;i++)a[i]=-1;for(let i=31;i<=50;i++)a[i]=1;let len=30+Math.floor(r()*53);if(len%2)len++;
for(let k=0;k<len;k++){let ms=moves(a,t);if(!ms.length)break;a=play(a,t,ms[Math.floor(r()*ms.length)]);t=-t}
if(t!==1||[...a].filter(v=>v>0).length<4||[...a].filter(v=>v<0).length<4)continue;}
let key=a.join(',');if(seen.has(key)||moves(a,1).length<2)continue;seen.add(key);out.push(a)}return out}
function feat(a){let f=[0,0,0,0,0,0,0,0];for(let i=1;i<=50;i++){let p=a[i];if(!p)continue;let j=p>0?0:4;let [r,c]=P[i];f[j+(Math.abs(p)-1)]++;f[j+2]+=p>0?9-r:r;f[j+3]+=Math.min(c,9-c)}return f}
const weights=[[100,300,0,0],[100,310,3,1],[70,290,-3,8],[110,210,7,-4],[85,400,1,6]];
function vec(a){let f=feat(a);return weights.map(w=>w.reduce((s,v,i)=>s+v*(f[i]-f[i+4]),0))}
const {performance}=require('perf_hooks');
function runroot(a,h,budget,variant,wi=1){
let moveCache=new Map(),proof=new Map(),stats={gen:0,proofGen:0,proofCalls:0,vis:0,eval:0,attempted:0,pruned:0,aborted:0,actions:0};
function state(a,t){return {a,t,k:t+':'+a.join(',')}}
function children(s,phase){let m=moveCache.get(s.k);if(m)return m;stats.gen++;if(phase==='proof')stats.proofGen++;
m=moves(s.a,s.t).map(m=>({m,s:state(play(s.a,s.t,m),-s.t)}));moveCache.set(s.k,m);return m}
let remaining=budget;
function ge(x,y,h){if(x.k===y.k)return true;let k=h+':'+x.k+'|'+y.k;if(proof.has(k))return proof.get(k);if(remaining<=0){stats.aborted++;return null}remaining--;stats.proofCalls++;
let A=children(x,'proof'),B=children(y,'proof'),r;
if(!A.length||!B.length){
if(!A.length&&x.t===-1||!B.length&&y.t===1)r=true;
else if(!A.length&&x.t===1||!B.length&&y.t===-1)r=false;
else throw Error('terminal logic');
}else if(!h)r=variant==='feature'&&feat(x.a).join(',')===feat(y.a).join(',');
else{
let L=x.t===1?B:A,R=x.t===1?A:B,unknown=false;r=true;
for(let u of L){let witness=false,uncertain=false;
for(let v of R){let b=x.t===1?ge(v.s,u.s,h-1):ge(u.s,v.s,h-1);if(b===true){witness=true;break}if(b===null)uncertain=true;}
if(!witness){if(!uncertain){r=false;break}unknown=true;}}
if(r&&unknown)r=null;
}
if(r!==null)proof.set(k,r);return r}
function evalWhite(s){stats.eval++;let f=feat(s.a);return weights[wi].reduce((z,v,i)=>z+v*(f[i]-f[i+4]),0)}
function ab(s,h,alpha,beta){stats.vis++;let ms=children(s,'search');if(!ms.length)return -s.t*100000;if(!h)return evalWhite(s);let v=s.t===1?-100001:100001;
for(let m of ms){let q=ab(m.s,h-1,alpha,beta);if(s.t===1){v=Math.max(v,q);alpha=Math.max(alpha,v)}else{v=Math.min(v,q);beta=Math.min(beta,v)}if(alpha>=beta)break;}
return v}
let root=state(a,1),ms=children(root,'search'),best=-100001,bestMove=null,kept=[];
stats.actions=ms.length;
for(let z of ms){
let remove=false;if(budget&&remaining>0){
for(let prior of kept){if(remaining<=0)break;stats.attempted++;if(ge(prior.s,z.s,h-1)===true){remove=true;break}}
}
if(remove){stats.pruned++;continue}
kept.push(z);let val=ab(z.s,h-1,best,100001);if(val>best){best=val;bestMove=z.m.path.join(',')+'|'+z.m.dead.join(',')}
}
return {...stats,v:best,move:bestMove}
}
let seen=new Set(),variants=[['ref',0,'feature'],['f16',16,'feature'],['f64',64,'feature'],['f256',256,'feature'],['b64',64,'board']];
for(let kind of ['four','ordinary'])for(let seed of [33771,54131,86653,91373]){
let co=mkco(seed,kind==='four'?128:12,kind,seen);
for(let h of [2,4,5]){
// Warm each arm for a small subset and reference results checked once before repeated timing.
let ref=co.map(a=>runroot(a,h,0,'feature'));for(let [,bud,v] of variants)runroot(co[0],h,bud,v);
let out={};for(let [n] of variants)out[n]={ms:[],stats:null};
for(let rep=0;rep<3;rep++){
for(let [n,bud,v] of (rep%2?variants.slice().reverse():variants)){
let start=performance.now(),rows=co.map(a=>runroot(a,h,bud,v)),elapsed=performance.now()-start;
let sum={};for(let i=0;i<rows.length;i++){let s=rows[i];if(s.v!==ref[i].v||s.move!==ref[i].move)throw Error('root differs '+[kind,seed,h,n,i]);for(let [k,x] of Object.entries(s))if(k!=='move'&&k!=='v')sum[k]=(sum[k]||0)+x;}
out[n].ms.push(elapsed);out[n].stats=sum;
}}
console.log(JSON.stringify({kind,seed,h,n:co.length,out}));}}
```

## 23 décembre, 12h15 — Accès R2 rétabli et champion authentifié

[Détail opérationnel omis ; seules les empreintes des modèles sont nécessaires à la reproductibilité.]

| Modèle | Octets compressés | Octets décompressés | SHA-256 décompressé |
| --- | ---: | ---: | --- |
| TURNOVER | 1 528 045 | 34 013 204 | b2c79b3617c41087191fee04d9aee0e1929ea63ad621c2efeaebc14ae53a7c16 |
| CURRICULUM | 1 323 949 | 34 013 204 | 319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1 |

Les deux empreintes concordent exactement avec les certificats des expériences. TURNOVER est un ancien modèle, pas le champion. [Promotion CURRICULUM du 15 août](https://github.com/jfrancoiscollin/jass/blob/03c0c0b1532d08d2a262aeb240332c11f6e053d6/docs/experiments/L3_CURRICULUM_PROMOTION_20260815.md) : 24 000 parties sur deux pools frais disjoints, effet combiné +7,67 Elo Q00 d9 et +8,74 Elo native 0,1s contre L2LOW. [Handoff du 23 septembre](https://github.com/jfrancoiscollin/jass/blob/develop/docs/experiments/L3_CHINOOK_PAUSE_HANDOFF_V1_20260923.md) : CURRICULUM reste champion, CHINOOK_HYBRID n'a pas de verdict de force car répétition technique 2081 arrêtée avant les parties. Ne pas relancer cette campagne dans MTDP.

[Détail opérationnel omis ; seules les empreintes des modèles sont nécessaires à la reproductibilité.]

Les deux fichiers ont le même en-tête PJTW v0x203, scale 1 000, 4 251 528 buckets = 8×531 441, 120 extras, deux plans entiers mg/eg stockés séparément. Interprétation confirmée par [load_scan_weights](https://github.com/jfrancoiscollin/jass/blob/03c0c0b1532d08d2a262aeb240332c11f6e053d6/src/scan_eval.cpp#L457-L558). CURRICULUM a 74 729 paires mg/eg distinctes sur 4 251 528, contre 22 543 pour TURNOVER ; plage mg sur tous les patterns −1 723…+1 723 contre −443…+443 pour TURNOVER. Ces statistiques indiquent une distribution très différente du modèle synthétique précédent et justifient un nouveau test sur les vrais poids. Priorité scientifique : CURRICULUM, TURNOVER contrôle historique. Les résultats d'optimisation antérieurs à ce jalon ne sont pas des gains constatés dans Jass.

Prochaine étape : mesurer les bornes par motif et la compression exacte en utilisant les poids récupérés, reconstituer les fenêtres réelles (même configuration 8cf exact-fold tempo-stage), puis A/B end-to-end limité à des sondes décisionnelles autorisées, avec trace et résultats identiques. Aucun entraînement nouveau requis.

## 23 décembre, 13h07 — Compression arithmétique exacte sur CURRICULUM

**Résultat positif, au niveau du noyau d'évaluation.** Les poids réellement entraînés du champion permettent de diviser par deux la table directe mg/eg (34 012 224 → 17 006 112 octets), sans modifier aucune valeur de motif. Sur 115 094 visites de feuilles issues de deux cohortes de positions légales simulées, l'accumulation des deux champs int16 donne les mêmes sommes entières que le gather int32 de référence. Elle réduit le temps du noyau de 27 à 30 % selon les médianes de rapports appariés. Ce n'est pas encore une mesure du temps de recherche de Jass.

### Proposition : plongement additif borné et quotient par symétrie

Soient huit couples (mᵢ,eᵢ) d'entiers, un biais K=2048 et une base Q=2¹⁵. Encodons pᵢ=(mᵢ+K)+Q(eᵢ+K). Si chaque champ biaisé est positif ou nul et si la somme de chaque champ biaisé est strictement inférieure à Q, l'addition ordinaire de huit mots de 32 bits conserve exactement les deux sommes : M=(Σp mod Q)−8K et E=⌊Σp/Q⌋−8K. Preuve : aucune retenue de la partie basse dans la partie haute ; les deux sommes biaisées tiennent chacune dans quinze bits, donc leur concaténation tient dans trente bits. On peut déplacer le décodage de huit termes à la fin de la somme. L'alternative simple est de stocker deux int16 signés et de continuer à accumuler en int64. Conditions vérifiées exhaustivement pour chaque cellule des deux modèles : CURRICULUM somme biaisée mg ∈ [7331,25437], eg ∈ [8283,24485] ; TURNOVER [13402,19366] et [13321,19447]. Les valeurs absolues maximales sont 1723 et 468. Les extras, la phase, l'arrondi, les gardes de terminalité/historique, les prises légales et le générateur de coups ne changent pas. Pour PJTW v0x203, si ces deux sommes et tout le reste du calcul sont identiques, l'évaluation de chaque état est identique. Par induction sur la recherche déterministe à horizon fixe, mêmes valeurs et mêmes décisions à égalité de conventions et d'ordre de parcours. Cela ne garantit pas les mêmes décisions à temps limité.

La géométrie des huit bandes vérifiée dans [pattern.hpp](https://github.com/jfrancoiscollin/jass/blob/03c0c0b1532d08d2a262aeb240332c11f6e053d6/pattern_jass/src/pattern.hpp) est stable par rotation de 180° : bande j devient 7−j, et l'ordre des 12 cases s'inverse. Pour un indice ternaire k, définissons T(k) par inversion des 12 trits et permutation des couleurs 1↔2, 0 inchangé. T²=id. **Contrôle exhaustif de CURRICULUM :** sur 4×531441 = 2 125 764 paires de buckets, W(j,k)=−W(7−j,T(k)) pour mg ET eg, zéro exception. TURNOVER échoue (219 620 paires non conformes) : le pliage ne doit donc être activé qu'après validation exhaustive du modèle. La symétrie fournit un quotient exact de la table, non un quotient des états. Stocker quatre bandes en entiers signés combinés m+Qe et soustraire la contribution symétrique pour les quatre autres permet une table de 8 503 056 octets + LUT 1458 octets (≈−75 %). Décodage par reste centré modulo Q. Les sommes mg ∈ [−9053,+9053] sont dans [−Q/2,Q/2[ et les sommes combinées tiennent dans int32 ; aucun débordement/ambiguïté. Ce quotient est prouvé mais son calcul de T a un coût.

### Protocole reproductible

Poids et SHA-256 du jalon 12h15. Deux graines de jeu aléatoire 31337 et 81173, 128 racines par graine, 12–82 demi-coups, au moins 13 pièces, au moins quatre par couleur, moteur de coups FMJD à prises majoritaires et trajets complets du script précédent, alpha-bêta h=1..4 avec TT/killer/counter/history et quiescence. Il s'agit de traces de positions générées par notre moteur de test sous évaluation synthétique, pas de traces issues du moteur Jass avec CURRICULUM. Les indices ternaires 8×12 sont les vrais indices géométriques 8cf ; les valeurs lues pour le benchmark sont les poids réels. 55 690 et 59 404 visites. Répéter dans l'ordre de parcours et après mélange déterministe (mt19937, graines 53413/53414). Comparer dense int32 PF4 de [scan_eval.cpp](https://github.com/jfrancoiscollin/jass/blob/03c0c0b1532d08d2a262aeb240332c11f6e053d6/src/scan_eval.cpp#L581-L650), int16 PF4, somme biaisée PF4, remap global optionnel u32 PF4 et pliage signé (CURRICULUM uniquement). Contrôle exhaustif du stockage et comparaison exacte par visite avant timing. C++20 −O3 −march=native ; Xeon Platinum 8573C ; 20 répétitions appariées, ordre cyclique, environ 950 000 évaluations par mesure, un échauffement par bras.

| Trace CURRICULUM | int16 / dense | Biais / dense | Remap / dense | Pliage / dense |
| --- | ---: | ---: | ---: | ---: |
| 31337 parcours | 0,721 | 0,863 | 1,500 | 1,065 |
| 31337 mélangée | 0,699 | 0,715 | 1,535 | 0,873 |
| 81173 parcours | 0,731 | 0,724 | 1,458 | 1,019 |
| 81173 mélangée | 0,715 | 0,704 | 1,491 | 0,909 |

Ratios de temps médian apparié, plus petit = meilleur. Int16 : inférieur au dense sur 75/80 mesures appariées ; mélange inclus, mêmes sommes sur toutes les visites. TURNOVER int16 : ratios 0,779 / 0,611 / 0,797 / 0,738 ; somme biaisée 0,779 / 0,630 / 0,767 / 0,739. Remap u32 plus lent en médiane sur les huit configurations ; il n'est pas le chemin de référence par défaut. Pliage non retenu comme candidat vitesse : deux cohortes en ordre de parcours ont des ratios >1. Biais intéressant mathématiquement ; pas supérieur systématiquement au simple int16. **Candidat retenu pour le test moteur : int16 direct, sous garde du chargeur, avec repli int32 strict si un modèle dépasse les bornes.** Rien n'est intégré.

### Suite falsifiable

Reconstituer en lecture seule le source Jass au commit 03c0c0b (géométrie huit bandes, KING_PATTERNS off, extras conformes au fichier 120, TEMPO_STAGE on ; confirmer les options du champion), construire deux exécutables de test locaux à partir d'une copie isolée sans toucher au dépôt ni R2. Comparer à profondeur ou budget nœuds identique, score, meilleur coup et PV, nœuds et temps total (extraction comprise), plusieurs graines et ordre apparié. Vérifier la parité complète du score sur des positions riches en dames/extras et les chemins avec/sans accumulateur. Le critère de passage est une baisse robuste du temps total à décision strictement identique, pas une accélération d'une boucle en isolation. Garder la recherche symbolique indépendante de cette optimisation de représentation.

### Scripts de contrôle et de benchmark

Contrôle du fichier et de l'involution des indices :

```python
import gzip, struct, hashlib, numpy as np,sys
N=8; B=3**12
for src in sys.argv[1:]:
  raw=gzip.open(src,'rb').read()
  header=struct.unpack_from('<5I',raw); assert header==(0x57544a50,0x203,1000,N*B,120),header
  a=np.frombuffer(raw,'<i4',N*B*2,offset=20).reshape(2,N,B)
  assert len(raw)==20+4*(2*N*B+240)
  idx=np.arange(B,dtype=np.int32); rot=np.zeros(B,dtype=np.int32)
  tmp=idx.copy()
  for _ in range(12):
    digit=tmp%3;tmp//=3
    rot=rot*3+np.where(digit,3-digit,0)
  assert np.all(rot[rot]==idx)
  print(src,hashlib.sha256(raw).hexdigest(),'min/max',a.min(),a.max())
  print('rotation mismatches:',[(p,int(np.count_nonzero(np.any(a[:,p,:]!=-a[:,7-p,rot],axis=0)))) for p in range(4)])
  print('max nonzero and n distinct per band:', [(int(np.count_nonzero(np.any(a[:,p,:],axis=0))), len(np.unique(a[:,p,:].T,axis=0))) for p in range(N)])
  lo=a.min(axis=2);hi=a.max(axis=2)
  print('per-phase sum bounds',lo.sum(axis=1),hi.sum(axis=1))
  assert np.all(np.abs(a)<=2048); assert np.all(hi.sum(axis=1)+8*2048<32768)
  open(src.removesuffix('.gz')+'.raw','wb').write(raw)

```

Microbenchmark autonome ; entrée trace binaire 12 int32 LE par ligne (base, trait, alpha, beta, huit indices), générée par trace8.js en reprenant le générateur du contrôle 09h avec les seuls changements de graines et nombre de racines décrits ci-dessus :

```cpp
#include <bits/stdc++.h>
using namespace std;
constexpr uint32_t N=8,B=531441,S=N*B,K=2048,Q=1u<<15;
struct W{int32_t mg,eg; bool operator==(const W&)const=default;};
struct H{int16_t mg,eg;};
struct Trace{uint32_t idx[N];};
struct PrevTrace{int32_t base,t,alpha,beta;uint32_t idx[N];};
vector<W> w(S),pal;
vector<int32_t> folded(S/2); uint16_t rev6[729];
bool symmetric=true;
vector<H> h(S);
vector<uint32_t> p(S),remap(S);
volatile int64_t sink;
template<typename T> inline void pref(const vector<T>&v,const uint32_t*c,int i){__builtin_prefetch(&v[c[i]]);}
static inline void columns(const Trace&r,uint32_t*c){for(uint32_t i=0;i<N;i++)c[i]=i*B+r.idx[i];}
[[gnu::noinline]] W dense(const Trace&r){uint32_t c[N];columns(r,c);int64_t a=0,b=0;
 for(int i=0;i<4;i++)pref(w,c,i);for(int i=0;i<8;i++){if(i+4<8)pref(w,c,i+4);a+=w[c[i]].mg;b+=w[c[i]].eg;}return {(int32_t)a,(int32_t)b};}
[[gnu::noinline]] W pair16(const Trace&r){uint32_t c[N];columns(r,c);int64_t a=0,b=0;
 for(int i=0;i<4;i++)pref(h,c,i);for(int i=0;i<8;i++){if(i+4<8)pref(h,c,i+4);a+=h[c[i]].mg;b+=h[c[i]].eg;}return {(int32_t)a,(int32_t)b};}
[[gnu::noinline]] W packed(const Trace&r){uint32_t c[N];columns(r,c);uint32_t sum=0;
 for(int i=0;i<4;i++)pref(p,c,i);for(int i=0;i<8;i++){if(i+4<8)pref(p,c,i+4);sum+=p[c[i]];}return {int32_t(sum&(Q-1))-int32_t(N*K),int32_t(sum>>15)-int32_t(N*K)};}
[[gnu::noinline]] W remapped(const Trace&r){uint32_t c[N],s[N];columns(r,c);int64_t a=0,b=0;
 for(int i=0;i<4;i++)pref(remap,c,i);for(int i=0;i<8;i++){if(i+4<8)pref(remap,c,i+4);s[i]=remap[c[i]];}
 for(int i=0;i<4;i++)pref(pal,s,i);for(int i=0;i<8;i++){if(i+4<8)pref(pal,s,i+4);a+=pal[s[i]].mg;b+=pal[s[i]].eg;}return {(int32_t)a,(int32_t)b};}
inline uint32_t revswap(uint32_t k){return uint32_t(rev6[k%729])*729+rev6[k/729];}
[[gnu::noinline]] W fold(const Trace&r){uint32_t c[N];for(int i=0;i<4;i++){c[i]=i*B+r.idx[i];c[i+4]=(3-i)*B+revswap(r.idx[i+4]);}
 for(int i=0;i<4;i++)pref(folded,c,i);int32_t sum=0;
 for(int i=0;i<8;i++){if(i+4<8)pref(folded,c,i+4);sum+=(i<4?folded[c[i]]:-folded[c[i]]);}
 int32_t mg=int32_t((uint32_t(sum)+Q/2)&(Q-1))-int32_t(Q/2);return {mg,(sum-mg)/int32_t(Q)};}
using F=W(*)(const Trace&);
F fn[]={dense,pair16,packed,remapped,fold};
char const*names[]={"dense32","pair16","packed_bias","remap32","fold_signed"};
double msrun(F f,const vector<Trace>&rows,int rep){int64_t sum=0; auto st=chrono::steady_clock::now(); for(int k=0;k<rep;k++)for(auto&r:rows){W v=f(r);sum+=v.mg+3*v.eg;}sink=sum;return chrono::duration<double,milli>(chrono::steady_clock::now()-st).count();}
int main(int argc,char**argv){
 ifstream f(argv[1],ios::binary);uint32_t hd[5];f.read((char*)hd,20);if(hd[0]!=0x57544a50||hd[1]!=0x203||hd[3]!=S||hd[4]!=120)return 2;
 vector<int32_t>a(S),b(S);f.read((char*)a.data(),S*4);f.read((char*)b.data(),S*4); if(!f)return 3;
 unordered_map<uint64_t,uint32_t> map;map[0]=0;pal.push_back({0,0});int64_t lim[2]={},mlo[2]={};
 for(uint32_t j=0;j<N;j++){int32_t hi[2]={INT32_MIN,INT32_MIN},lo[2]={INT32_MAX,INT32_MAX};
  for(uint32_t k=0;k<B;k++){uint32_t i=j*B+k;int x=a[i],y=b[i];for(int c:{x,y})if(c<-int(K)||c>int(K))return 4;
   w[i]={x,y};h[i]={(int16_t)x,(int16_t)y};p[i]=uint32_t(x+K)|(uint32_t(y+K)<<15);
   if(int32_t(p[i]&(Q-1))-int(K)!=x||int32_t(p[i]>>15)-int(K)!=y)return 5;
   hi[0]=max(hi[0],x);hi[1]=max(hi[1],y);lo[0]=min(lo[0],x);lo[1]=min(lo[1],y);
   uint64_t key=uint64_t(uint32_t(x))<<32|uint32_t(y);auto [it,newkey]=map.emplace(key,pal.size());if(newkey)pal.push_back(w[i]);remap[i]=it->second;}
   for(int c=0;c<2;c++){lim[c]+=hi[c];mlo[c]+=lo[c];}}
 for(int c=0;c<2;c++)if(lim[c]+N*K>=Q||mlo[c]+N*K<0)return 6;
 for(uint32_t k=0;k<729;k++){uint32_t x=k,y=0;for(int z=0;z<6;z++){uint32_t d=x%3;x/=3;y=y*3+(d?3-d:0);}rev6[k]=y;}
 for(uint32_t j=0;j<4;j++)for(uint32_t k=0;k<B;k++){auto v=w[j*B+k],u=w[(7-j)*B+revswap(k)];if(v.mg!=-u.mg||v.eg!=-u.eg)symmetric=false;folded[j*B+k]=v.mg+int32_t(Q)*v.eg;}
 if(max(abs(mlo[0]),abs(lim[0]))>=Q/2||max(abs(mlo[1]),abs(lim[1]))*Q+Q/2>INT32_MAX)return 10;
 int arms=symmetric?5:4;
 cout<<"symmetric="<<symmetric<<"\n";
 cout<<"model="<<argv[1]<<" packed_bounds="<<mlo[0]+N*K<<","<<lim[0]+N*K<<" / "<<mlo[1]+N*K<<","<<lim[1]+N*K<<" pal="<<pal.size()<<"\n";
 a.clear();a.shrink_to_fit();b.clear();b.shrink_to_fit();map.clear();map.rehash(0);
 for(int arg=2;arg<argc;arg++){
   ifstream f(argv[arg],ios::binary|ios::ate);auto bytes=f.tellg();f.seekg(0);if(bytes<=0||bytes%sizeof(PrevTrace))return 7;vector<PrevTrace>raw(bytes/sizeof(PrevTrace));f.read((char*)raw.data(),bytes);
   vector<Trace> rows(raw.size());for(size_t i=0;i<raw.size();i++){copy(begin(raw[i].idx),end(raw[i].idx),rows[i].idx);for(auto k:rows[i].idx)if(k>=B)return 8;}
   for(int order=0;order<2;order++){if(order)shuffle(rows.begin(),rows.end(),mt19937(53411+arg));
    uint64_t ck=0;for(auto&r:rows){auto v=dense(r);for(int m=1;m<arms;m++)if(!(fn[m](r)==v))return 9;ck+=uint64_t(int64_t(v.mg)*131+v.eg);}
    int rep=max(1,int(1000000/rows.size()));for(int m=0;m<arms;m++)msrun(fn[m],rows,rep);
    double time[5][20];for(int t=0;t<20;t++)for(int j=0;j<arms;j++){int m=(j+t)%arms;time[m][t]=msrun(fn[m],rows,rep);}
    cout<<"trace="<<argv[arg]<<" shuffled="<<order<<" rows="<<rows.size()<<" repeat="<<rep<<" checksum="<<ck<<"\n";
    for(int m=0;m<arms;m++){vector<double>rat;for(int t=0;t<20;t++)rat.push_back(time[m][t]/time[0][t]);sort(rat.begin(),rat.end());sort(time[m],time[m]+20);cout<<names[m]<<" median="<<time[m][10]<<" ms paired_ratio_p25_med_p75="<<rat[5]<<","<<rat[10]<<","<<rat[15]<<" wins="<<count_if(rat.begin(),rat.end(),[](double x){return x<1;})<<"/20\n";}cout<<flush;
   }
 }
}
``` 
