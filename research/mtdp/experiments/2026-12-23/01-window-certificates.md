# Journal expérimental MTDP — 23–24 décembre 2026

Compilation des notes scientifiques de la session ; résultats historiques, non déployés et à interpréter sous les hypothèses indiquées. Les résultats isolés ou négatifs sont conservés. Les références aux opérations de connexion et aux chemins de stockage privé sont omises.

## 23 décembre, 02h40 — Certificat de coupure par évaluation partielle (MTDP)

**Résultat : équivalence décisionnelle prouvée pour la recherche à bornes explicites ; accès aux motifs réduits de 20,2 à 49,7 % sur un prototype, sans gain de temps C++ stable.** Ce n'est pas encore une évaluation du véritable modèle Jass.

### Théorème de fenêtre

Pour une position s fixée, évaluation additive p(s)=c(s)+Σᵢ fᵢ(s), et ensemble I des contributions calculées, si chaque contribution restante appartient à [lᵢ(s),uᵢ(s)], alors p(s) ∈ [c+Σ_{i∈I}fᵢ+Σ_{i∉I}lᵢ, c+Σ_{i∈I}fᵢ+Σ_{i∉I}uᵢ]. Les poids peuvent dépendre de la position et de la phase, mais la borne doit couvrir tous les indices encore non lus. En définissant C(x)=min(β,max(α,x)), C est monotone ; si C(L)=C(U), C(p)=C(L) est exactement déterminé. En particulier L≥β certifie fail-high, U≤α certifie fail-low sur une feuille sans prolongement, et si L=U on certifie le score exact. Une recherche de référence et une recherche paresseuse retournant toutes deux le même score rogné par fenêtre à chaque feuille sont identiques par induction sur l'arbre fini avec même ordre, TT et état initial ; ceci ne préserve pas les valeurs fail-soft hors fenêtre.

### Vérification du code Jass

Commit [03c0c0b](https://github.com/jfrancoiscollin/jass/tree/03c0c0b1532d08d2a262aeb240332c11f6e053d6), [scan_eval.cpp:579–766](https://github.com/jfrancoiscollin/jass/blob/03c0c0b1532d08d2a262aeb240332c11f6e053d6/src/scan_eval.cpp#L579-L766) : bornes séparées sur les contributions mg et eg entières, calcul des extras exactement, interpolation avec coefficients de phase non négatifs et scale positif vérifié au chargement, FM exact ou borné séparément. Évaluer les extrémités dans le même ordre flottant, avec arrondis conservateurs si nécessaire ; inverser les bornes en changeant de POV. Troncature/clamp ±20 000 et divisions drawish positives par signe sont monotones à position fixe. Pour les branches avec résiduel non borné (T3/F6) ou autre réseau, ne pas appliquer le certificat. La fonction [eval_leaf](https://github.com/jfrancoiscollin/jass/blob/03c0c0b1532d08d2a262aeb240332c11f6e053d6/src/search.cpp#L370-L443) produit un score exact utilisé ailleurs : ne pas substituer aveuglément une borne.

Dans [quiescence:649–751](https://github.com/jfrancoiscollin/jass/blob/03c0c0b1532d08d2a262aeb240332c11f6e053d6/src/search.cpp#L649-L751), terminalité, prises obligatoires, réentrée Scan et extension de menace précèdent le stand pat. Après ces gardes, un fail-high du stand pat est valide même si d'autres coups calmes pourraient être examinés (max ≥ stand). Un fail-low ne suffit pas lorsqu'il reste une extension sacrifice/promotion/forcing. Le score tronqué ne doit pas alimenter une TT comme score exact, une PV exacte, les traces d'évaluation exactes ou la logique sélective. Exemple : deux scores 110 et 150, fenêtre β=100, même classe décisionnelle mais scores différents ; la recherche fail-soft peut utiliser leurs valeurs dans des fenêtres ultérieures. Aucun changement de Jass ni de ses dépôts.

### Mesure reproductible (prototype)

Deux cohortes indépendantes de 16 racines de parties simulées légales (seeds 71139/130317, 12–43 et 44–82 demi-coups, min 13 pièces, min 4 chaque camp). Recherche itérative h=1..4, TT à profondeur exacte, killer/counter/history, qsearch des captures obligatoires. Géométrie des 32 motifs du générateur v4 de Jass ; poids **synthétiques** produits par mix de l'indice, amplitude A=1,4,12, score matériel + somme. Baseline et candidat utilisent la même convention de feuille rognée ; le candidat teste [v−(32−i)A,v+(32−i)A]. Les fenêtres sont celles générées par cette recherche, pas par Jass réel. Total 50 120 feuilles à deux variantes, 96 comparaisons racine/modèle (32 positions distinctes ×3 modèles), mêmes valeurs, mêmes coups choisis, mêmes nombres de nœuds et de visites qsearch.

| Seed | A | Feuilles | Motifs évités | Certificats avant 32 | Sans aucun motif |
| --- | ---: | ---: | ---: | ---: | ---: |
| 71139 | 1 | 6 630 | 49,67 % | 5 810 | 2 525 |
| 71139 | 4 | 8 800 | 42,50 % | 7 608 | 2 061 |
| 71139 | 12 | 8 561 | 25,65 % | 7 239 | 317 |
| 130317 | 1 | 7 322 | 41,98 % | 6 482 | 2 139 |
| 130317 | 4 | 8 691 | 33,12 % | 7 345 | 1 308 |
| 130317 | 12 | 10 116 | 20,21 % | 8 375 | 221 |

Replay en C++17 -O3 -march=native, A=4, des 17 491 feuilles (base, trait, fenêtre, 32 indices), table dense 32×531441 paires int32 avec préfetch distance 4. Cinq variantes (test tous les 1/4/8/16 motifs et high-only tous les 4) = 87 455 contrôles de score rogné, aucune divergence par passage. Le bloc 8 évite 35,40 % et 25,42 % des lectures, mais les médianes de 13 répétitions dans six processus fluctuent fortement (ex. premier passage 0,559/0,532 ms vs baseline début 0,620/0,474 et fin 0,495/0,542). **Pas de gain de temps robuste**, ni de gain dans Jass mesuré. Les poids entraînés TURNOVER sont référencés comme artefacts object-store dans les jobs, pas disponibles par ce seul audit GitHub.

**Suite :** retrouver un modèle entraîné autorisé et figé (sha256), collecter de vraies fenêtres Jass et les branches qsearch, mesurer fréquence des certificats high-only et score exact par intervalles. Tester un chemin de certification conservateur sur le seul stand pat, isoler traces, sélection et TT. Ne retenir un changement que si mêmes décisions et gain en temps répété à charge réaliste. Variante possible : bornes conditionnelles par géométrie des motifs et phase, en mesurant leur coût. Aucun nouveau calcul distant R2 déclenché.

### Scripts exacts du prototype et du replay

Fichiers ci-dessous à exécuter ensemble dans un dossier local (node test.js ; node trace_windows.js ; g++ -O3 -march=native -std=c++17 bench.cpp -o bench ; ./bench windows-71139.bin windows-130317.bin).

**test.js**

```js
function trial(){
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
function anyCapture(a,t){for(let s=1;s<=50;s++){let pc=a[s];if(Math.sign(pc)!==t)continue;for(let ray of R[s]){let j=0;if(Math.abs(pc)===2)while(j<ray.length&&!a[ray[j]])j++;if(j+1<ray.length&&Math.sign(a[ray[j]])===-t&&!a[ray[j+1]])return true}}return false}
function guard(a,t){for(let i=1;i<=50;i++)if(a[i]===-2*t)return false;return !anyCapture(a,-t)}
// a is post-move, opponent consists exclusively of men, and had no capture pre-move
function local(a,t,x,y){
 for(let d=0;d<4;d++){
  const n=R[y][d][0], l=R[y][3-d][0];
  if(n&&l&&a[n]===-t&&!a[l])return true;
  const r=R[x][d];if(r.length>=2&&Math.sign(a[r[0]])===t&&a[r[1]]===-t)return true;
 }
 return false
}
function evalPos(a,t){let v=0;for(let i=1;i<=50;i++){if(a[i]){let p=a[i],sg=Math.sign(p),[r,c]=P[i];v+=sg*(Math.abs(p)===2?310:100+(sg===1?9-r:r)*3+Math.min(c,9-c));}}return t*v}
function order(m,t){let [r,c]=P[m.y];return ((Math.abs(m.pc)===1&&(t===1?r===0:r===9))?1000:0)+6*Math.min(c,9-c)+(t===1?9-r:r)}

function mk(m){return m.path.join(',')+':'+m.dead.join(',')}
function search(a,t,h,alpha,beta,mode,stats,S,ply=0,prev=null){
 stats.nodes++;
 const key=t+':'+a.join(','), origA=alpha, origB=beta;
 let e=S.tt.get(key);
 if(e&&e.h===h&&ply>0){if(e.flag===0||(e.flag===1&&e.v>=beta)||(e.flag===-1&&e.v<=alpha)){stats.ttHits++;return e.v}}
 let ms=moves(a,t);
 if(!ms.length)return -100000;
 if(!h)return qs(a,t,alpha,beta,mode,stats,ms);
 let killers=S.killers[ply]||[], CM=prev&&S.counter.get(prev);
 const quietNode=!ms[0].dead.length;
 let g=false&&h>=2&&ms.length>1&&quietNode&&guard(a,t);
 if(g)stats.guards++;
 for(let m of ms){
 m.key=mk(m);let hkey=t+':'+m.s+':'+m.y;
 m.hkey=hkey;m.rank=(e&&m.key===e.move)?1000000:!quietNode?0:killers[0]===m.key?800000:killers[1]===m.key?700000:CM===m.key?650000:Math.max(-100000,Math.min(100000,S.history.get(hkey)||0))+order(m,t)*0.0001;
 // Retain TT/killer/counter priorities. For the unprivileged tail only, compare a stable partition.
 if(g&&m.rank<600000){let b=play(a,t,m),flag=local(b,t,m.s,m.y);stats.flags++;if(flag){stats.threats++;m.rank+=200001}}
 }
 ms.sort((a,b)=>b.rank-a.rank);
 let best=-100001,bestMove=null,quiets=[];
 for(let m of ms){let q=-search(play(a,t,m),-t,h-1,-beta,-alpha,mode,stats,S,ply+1,m.key);
 if(q>best){best=q;bestMove=m.key;}if(q>alpha)alpha=q;
 if(alpha>=beta){stats.cutoffs++;if(quietNode){S.killers[ply]=[m.key,...killers.filter(k=>k!==m.key)].slice(0,2);if(prev)S.counter.set(prev,m.key);
 const reward=h*h;S.history.set(m.hkey,(S.history.get(m.hkey)||0)+reward);for(let z of quiets)S.history.set(z,(S.history.get(z)||0)-reward)}
 break}if(quietNode)quiets.push(m.hkey);
 }
 S.tt.set(key,{h,move:bestMove,v:best,flag:best<=origA?-1:best>=origB?1:0});
 return best
}
function run(co, h, mode){let s={nodes:0,guards:0,flags:0,threats:0,cutoffs:0,ttHits:0,leaves:0,terms:0,cert:0,zero:0,high:0,low:0,exact:0,qsNodes:0,rootBest:[]},q=[],by=[],now=Date.now();
 for(let {a,t} of co){let prev=s.nodes,S={tt:new Map(),killers:[],counter:new Map(),history:new Map()};let v;
 for(let d=1;d<=h;d++)v=search(a,t,d,-100001,100001,mode,s,S);
 q.push(v);by.push(s.nodes-prev);s.rootBest.push(S.tt.get(t+':'+a.join(','))?.move)}
 return {q,by,...s,ms:Date.now()-now}
}
function seeded(seed){let z=seed>>>0;return ()=>{z^=z<<13;z^=z>>>17;z^=z<<5;return(z>>>0)/4294967296}}
function cohort(seed,n,lo,hi){
 let rng=seeded(seed),out=[],seen=new Set();while(out.length<n){
 let a=new Int8Array(51);for(let i=1;i<=20;i++)a[i]=-1;for(let i=31;i<=50;i++)a[i]=1;
 let t=1, len=lo+Math.floor(rng()*(hi-lo+1));
 for(let k=0;k<len;k++){let ms=moves(a,t);if(!ms.length)break;a=play(a,t,ms[Math.floor(rng()*ms.length)]);t=-t}
 let x=[...a].filter(x=>x===1||x===2).length,y=[...a].filter(x=>x===-1||x===-2).length;
 let key=t+':'+a.join(',');if(x+y<13||x<4||y<4||seen.has(key))continue;seen.add(key);out.push({a,t,x,y});
 }return out
}


const pat=JSON.parse(require('fs').readFileSync('pat32.json','utf8')),N=pat.length;
let amp=1;
function clip(v,a,b){return v<=a?a:v>=b?b:v}
function mix(x){x=Math.imul(x^(x>>>16),0x45d9f3b);x=Math.imul(x^(x>>>16),0x45d9f3b);return (x^(x>>>16))>>>0}
function term(a,t,i){
  let k=0,base=1;
  for(let x of pat[i]){if(a[x]===-1)k+=base;else if(a[x]===1)k+=2*base;base*=3;}
  return t*((mix((k+Math.imul(i+1,50017))|0)%(2*amp+1))-amp);
}
function ev(a,t,alpha,beta,mode,s){
 s.leaves++;let val=evalPos(a,t);
 for(let i=0;i<=N;i++){
  const radius=(N-i)*amp;
  if(mode && i<N && (val-radius>=beta||val+radius<=alpha)){
   s.cert++;if(!i)s.zero++;if(val-radius>=beta)s.high++;else s.low++;
   return val-radius>=beta?beta:alpha;
  }
  if(i===N){s.exact++;return clip(val,alpha,beta);}
  val+=term(a,t,i);s.terms++;
 }
}
function qs(a,t,alpha,beta,mode,s,ms=null){
 s.qsNodes++;ms=ms||moves(a,t);if(!ms.length)return -100000;
 if(!ms[0].dead.length)return ev(a,t,alpha,beta,mode,s);
 let best=-100001;
 for(let m of ms){let v=-qs(play(a,t,m),-t,-beta,-alpha,mode,s);if(v>best)best=v;
  if(v>alpha)alpha=v;if(alpha>=beta)break;}
 return best;
}
for(let [seed,lo,hi] of [[71139,12,43],[130317,44,82]]){
 let co=cohort(seed,16,lo,hi);
 for(amp of [1,4,12]){
  let full=run(co,4,0),lazy=run(co,4,1);
  const a=JSON.stringify(full.q)===JSON.stringify(lazy.q),b=JSON.stringify(full.rootBest)===JSON.stringify(lazy.rootBest),c=JSON.stringify(full.by)===JSON.stringify(lazy.by);
  if(!a||!b||!c||full.qsNodes!==lazy.qsNodes||full.leaves!==lazy.leaves)throw Error('mismatch');
  console.log(JSON.stringify({seed,amp,roots:co.length,leaves:full.leaves,fullTerms:full.terms,lazyTerms:lazy.terms,saved:1-lazy.terms/full.terms,cert:lazy.cert,zero:lazy.zero,high:lazy.high,low:lazy.low,exact:lazy.exact,fullMs:full.ms,lazyMs:lazy.ms,nodes:full.nodes,qsNodes:full.qsNodes,valuesEqual:a,rootMovesEqual:b,nodeCountsEqual:c}));
 }
}
return 0;}trial();
```

**trace_windows.js**

```js
function trial(){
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
function anyCapture(a,t){for(let s=1;s<=50;s++){let pc=a[s];if(Math.sign(pc)!==t)continue;for(let ray of R[s]){let j=0;if(Math.abs(pc)===2)while(j<ray.length&&!a[ray[j]])j++;if(j+1<ray.length&&Math.sign(a[ray[j]])===-t&&!a[ray[j+1]])return true}}return false}
function guard(a,t){for(let i=1;i<=50;i++)if(a[i]===-2*t)return false;return !anyCapture(a,-t)}
// a is post-move, opponent consists exclusively of men, and had no capture pre-move
function local(a,t,x,y){
 for(let d=0;d<4;d++){
  const n=R[y][d][0], l=R[y][3-d][0];
  if(n&&l&&a[n]===-t&&!a[l])return true;
  const r=R[x][d];if(r.length>=2&&Math.sign(a[r[0]])===t&&a[r[1]]===-t)return true;
 }
 return false
}
function evalPos(a,t){let v=0;for(let i=1;i<=50;i++){if(a[i]){let p=a[i],sg=Math.sign(p),[r,c]=P[i];v+=sg*(Math.abs(p)===2?310:100+(sg===1?9-r:r)*3+Math.min(c,9-c));}}return t*v}
function order(m,t){let [r,c]=P[m.y];return ((Math.abs(m.pc)===1&&(t===1?r===0:r===9))?1000:0)+6*Math.min(c,9-c)+(t===1?9-r:r)}

function mk(m){return m.path.join(',')+':'+m.dead.join(',')}
function search(a,t,h,alpha,beta,mode,stats,S,ply=0,prev=null){
 stats.nodes++;
 const key=t+':'+a.join(','), origA=alpha, origB=beta;
 let e=S.tt.get(key);
 if(e&&e.h===h&&ply>0){if(e.flag===0||(e.flag===1&&e.v>=beta)||(e.flag===-1&&e.v<=alpha)){stats.ttHits++;return e.v}}
 let ms=moves(a,t);
 if(!ms.length)return -100000;
 if(!h)return qs(a,t,alpha,beta,mode,stats,ms);
 let killers=S.killers[ply]||[], CM=prev&&S.counter.get(prev);
 const quietNode=!ms[0].dead.length;
 let g=false&&h>=2&&ms.length>1&&quietNode&&guard(a,t);
 if(g)stats.guards++;
 for(let m of ms){
 m.key=mk(m);let hkey=t+':'+m.s+':'+m.y;
 m.hkey=hkey;m.rank=(e&&m.key===e.move)?1000000:!quietNode?0:killers[0]===m.key?800000:killers[1]===m.key?700000:CM===m.key?650000:Math.max(-100000,Math.min(100000,S.history.get(hkey)||0))+order(m,t)*0.0001;
 // Retain TT/killer/counter priorities. For the unprivileged tail only, compare a stable partition.
 if(g&&m.rank<600000){let b=play(a,t,m),flag=local(b,t,m.s,m.y);stats.flags++;if(flag){stats.threats++;m.rank+=200001}}
 }
 ms.sort((a,b)=>b.rank-a.rank);
 let best=-100001,bestMove=null,quiets=[];
 for(let m of ms){let q=-search(play(a,t,m),-t,h-1,-beta,-alpha,mode,stats,S,ply+1,m.key);
 if(q>best){best=q;bestMove=m.key;}if(q>alpha)alpha=q;
 if(alpha>=beta){stats.cutoffs++;if(quietNode){S.killers[ply]=[m.key,...killers.filter(k=>k!==m.key)].slice(0,2);if(prev)S.counter.set(prev,m.key);
 const reward=h*h;S.history.set(m.hkey,(S.history.get(m.hkey)||0)+reward);for(let z of quiets)S.history.set(z,(S.history.get(z)||0)-reward)}
 break}if(quietNode)quiets.push(m.hkey);
 }
 S.tt.set(key,{h,move:bestMove,v:best,flag:best<=origA?-1:best>=origB?1:0});
 return best
}
function run(co, h, mode){let s={nodes:0,guards:0,flags:0,threats:0,cutoffs:0,ttHits:0,leaves:0,terms:0,cert:0,zero:0,high:0,low:0,exact:0,qsNodes:0,rootBest:[]},q=[],by=[],now=Date.now();
 for(let {a,t} of co){let prev=s.nodes,S={tt:new Map(),killers:[],counter:new Map(),history:new Map()};let v;
 for(let d=1;d<=h;d++)v=search(a,t,d,-100001,100001,mode,s,S);
 q.push(v);by.push(s.nodes-prev);s.rootBest.push(S.tt.get(t+':'+a.join(','))?.move)}
 return {q,by,...s,ms:Date.now()-now}
}
function seeded(seed){let z=seed>>>0;return ()=>{z^=z<<13;z^=z>>>17;z^=z<<5;return(z>>>0)/4294967296}}
function cohort(seed,n,lo,hi){
 let rng=seeded(seed),out=[],seen=new Set();while(out.length<n){
 let a=new Int8Array(51);for(let i=1;i<=20;i++)a[i]=-1;for(let i=31;i<=50;i++)a[i]=1;
 let t=1, len=lo+Math.floor(rng()*(hi-lo+1));
 for(let k=0;k<len;k++){let ms=moves(a,t);if(!ms.length)break;a=play(a,t,ms[Math.floor(rng()*ms.length)]);t=-t}
 let x=[...a].filter(x=>x===1||x===2).length,y=[...a].filter(x=>x===-1||x===-2).length;
 let key=t+':'+a.join(',');if(x+y<13||x<4||y<4||seen.has(key))continue;seen.add(key);out.push({a,t,x,y});
 }return out
}


const pat=JSON.parse(require('fs').readFileSync('pat32.json','utf8')),N=pat.length;
let amp=4;let trace=[];
function clip(v,a,b){return v<=a?a:v>=b?b:v}
function mix(x){x=Math.imul(x^(x>>>16),0x45d9f3b);x=Math.imul(x^(x>>>16),0x45d9f3b);return (x^(x>>>16))>>>0}
function term(a,t,i){
  let k=0,base=1;
  for(let x of pat[i]){if(a[x]===-1)k+=base;else if(a[x]===1)k+=2*base;base*=3;}
  return t*((mix((k+Math.imul(i+1,50017))|0)%(2*amp+1))-amp);
}
function ev(a,t,alpha,beta,mode,s){
 s.leaves++;let val=evalPos(a,t);if(!mode){let idx=pat.map(p=>{let k=0,b=1;for(let x of p){if(a[x]===-1)k+=b;else if(a[x]===1)k+=2*b;b*=3;}return k;});trace.push([val,t,alpha,beta,...idx]);}
 for(let i=0;i<=N;i++){
  const radius=(N-i)*amp;
  if(mode && i<N && (val-radius>=beta||val+radius<=alpha)){
   s.cert++;if(!i)s.zero++;if(val-radius>=beta)s.high++;else s.low++;
   return val-radius>=beta?beta:alpha;
  }
  if(i===N){s.exact++;return clip(val,alpha,beta);}
  val+=term(a,t,i);s.terms++;
 }
}
function qs(a,t,alpha,beta,mode,s,ms=null){
 s.qsNodes++;ms=ms||moves(a,t);if(!ms.length)return -100000;
 if(!ms[0].dead.length)return ev(a,t,alpha,beta,mode,s);
 let best=-100001;
 for(let m of ms){let v=-qs(play(a,t,m),-t,-beta,-alpha,mode,s);if(v>best)best=v;
  if(v>alpha)alpha=v;if(alpha>=beta)break;}
 return best;
}
for(let [seed,lo,hi] of [[71139,12,43],[130317,44,82]]){trace=[];let co=cohort(seed,16,lo,hi);let r=run(co,4,0);let buf=Buffer.alloc(trace.length*36*4);let off=0;for(let row of trace)for(let k of row){buf.writeInt32LE(k,off);off+=4;}require('fs').writeFileSync('windows-'+seed+'.bin',buf);console.log(seed,r.leaves);}
return 0;}trial();
```

**bench.cpp**

```cpp
#include <bits/stdc++.h>
using namespace std;
constexpr int N=32,B=531441,A=4;
struct W{int32_t mg,eg;}; struct Trace{int32_t base,t,alpha,beta,idx[N];};
uint32_t mix(uint32_t x){x=(x^(x>>16))*0x45d9f3bu;x=(x^(x>>16))*0x45d9f3bu;return x^(x>>16);}
vector<W> weights(N*B);
volatile int64_t sink=0;
int clip(int v,int a,int b){return min(max(v,a),b);}
template<int Block,bool HiOnly=false> int eval(const Trace& r,int& reads){
  int v=r.base;
  auto cert=[&](int i)->int{int rad=(N-i)*A;if(v-rad>=r.beta)return r.beta;if constexpr(!HiOnly)if(v+rad<=r.alpha)return r.alpha;return INT_MIN;};
  if constexpr(Block>0){int k=cert(0);if(k!=INT_MIN)return k;}
  for(int i=0;i<4;i++)__builtin_prefetch(&weights[i*B+r.idx[i]]);
  for(int i=0;i<N;i++){if(i+4<N)__builtin_prefetch(&weights[(i+4)*B+r.idx[i+4]]);
    v+=r.t*weights[i*B+r.idx[i]].mg;reads++;
    if constexpr(Block>0){if((i+1)%Block==0 && i+1<N){int k=cert(i+1);if(k!=INT_MIN)return k;}}
  }return clip(v,r.alpha,r.beta);
}
template<int Block,bool HiOnly=false> void test(const vector<Trace>& tr,const vector<int>& expected){
 int reads=0,bad=0;for(size_t i=0;i<tr.size();i++)bad+=eval<Block,HiOnly>(tr[i],reads)!=expected[i];
 vector<double> ts;for(int rep=0;rep<13;rep++){int n=0;int64_t acc=0;auto st=chrono::steady_clock::now();for(const auto&r:tr)acc+=eval<Block,HiOnly>(r,n);sink=acc+n;ts.push_back(chrono::duration<double,milli>(chrono::steady_clock::now()-st).count());}
 sort(ts.begin(),ts.end());cout<<"block="<<Block<<" highOnly="<<HiOnly<<" reads="<<reads<<" bad="<<bad<<" ms="<<ts[6]<<"\n";
}
int main(int argc,char**argv){
 for(int i=0;i<N;i++)for(int k=0;k<B;k++){int v=int(mix(uint32_t(k)+uint32_t(i+1)*50017u)%(2*A+1))-A;weights[i*B+k]={v,0};}
 for(int a=1;a<argc;a++){ifstream f(argv[a],ios::binary|ios::ate);size_t n=f.tellg()/sizeof(Trace);f.seekg(0);vector<Trace> tr(n);f.read((char*)tr.data(),n*sizeof(Trace));vector<int> expected;for(const auto&r:tr){int reads=0;expected.push_back(eval<0>(r,reads));}cout<<argv[a]<<" leaves="<<n<<"\n";
 test<0>(tr,expected);test<1>(tr,expected);test<4>(tr,expected);test<8>(tr,expected);test<16>(tr,expected);test<4,true>(tr,expected);test<0>(tr,expected);}
}
```

**pat32.json**

```json
[[1, 2, 6, 7, 11, 12, 16, 17, 21, 22, 26, 27], [2, 3, 7, 8, 12, 13, 17, 18, 22, 23, 27, 28], [3, 4, 8, 9, 13, 14, 18, 19, 23, 24, 28, 29], [4, 5, 9, 10, 14, 15, 19, 20, 24, 25, 29, 30], [21, 22, 26, 27, 31, 32, 36, 37, 41, 42, 46, 47], [22, 23, 27, 28, 32, 33, 37, 38, 42, 43, 47, 48], [23, 24, 28, 29, 33, 34, 38, 39, 43, 44, 48, 49], [24, 25, 29, 30, 34, 35, 39, 40, 44, 45, 49, 50], [1, 2, 7, 8, 12, 13, 18, 19, 23, 24, 29, 30], [6, 7, 11, 12, 17, 18, 22, 23, 28, 29, 33, 34], [7, 8, 12, 13, 18, 19, 23, 24, 29, 30, 34, 35], [11, 12, 17, 18, 22, 23, 28, 29, 33, 34, 39, 40], [16, 17, 21, 22, 27, 28, 32, 33, 38, 39, 43, 44], [17, 18, 22, 23, 28, 29, 33, 34, 39, 40, 44, 45], [21, 22, 27, 28, 32, 33, 38, 39, 43, 44, 49, 50], [3, 4, 8, 9, 12, 13, 17, 18, 21, 22, 26, 27], [4, 5, 9, 10, 13, 14, 18, 19, 22, 23, 27, 28], [9, 10, 13, 14, 18, 19, 22, 23, 27, 28, 31, 32], [13, 14, 18, 19, 22, 23, 27, 28, 31, 32, 36, 37], [14, 15, 19, 20, 23, 24, 28, 29, 32, 33, 37, 38], [19, 20, 23, 24, 28, 29, 32, 33, 37, 38, 41, 42], [23, 24, 28, 29, 32, 33, 37, 38, 41, 42, 46, 47], [24, 25, 29, 30, 33, 34, 38, 39, 42, 43, 47, 48], [1, 2, 3, 4, 6, 7, 8, 9, 11, 12, 13, 14], [12, 13, 14, 15, 17, 18, 19, 20, 22, 23, 24, 25], [21, 22, 23, 24, 26, 27, 28, 29, 31, 32, 33, 34], [27, 28, 29, 30, 32, 33, 34, 35, 37, 38, 39, 40], [36, 37, 38, 39, 41, 42, 43, 44, 46, 47, 48, 49], [2, 3, 4, 7, 8, 9, 12, 13, 14, 17, 18, 19], [16, 17, 18, 21, 22, 23, 26, 27, 28, 31, 32, 33], [18, 19, 20, 23, 24, 25, 28, 29, 30, 33, 34, 35], [32, 33, 34, 37, 38, 39, 42, 43, 44, 47, 48, 49]]
```

## 23 décembre, 09h — Sonde de seuil exacte et évaluation par blocs

**Résultat.** Une sonde de quiescence exclusivement décisionnelle peut être équivalente à une recherche fail-soft à fenêtre unité, sans exiger la valeur hors fenêtre. Le test de 1 400 sondes sur 200 positions légales est exact, avec même nombre de nœuds. La lecture par blocs de huit est plus rapide sur notre microbenchmark 32 motifs ; à huit motifs (géométrie TURNOVER), elle reste plus lente. Aucun gain du moteur réel n'est établi.

### Théorème : quotient d'un arbre de captures par le seuil

Soit Q(s) la valeur negamax de la quiescence finie (captures obligatoires majoritaires, terminalité explicite, évaluation exacte au calme), sur scores entiers. Définir H(s,k) = [Q(s) ≥ k]. Au calme, H est décidé par l'intervalle exact du score : L ≥ k implique vrai, U < k implique faux ; autrement affiner puis calculer exactement. Aux nœuds de captures, H(s,k) = OU sur toutes les rafles légales de NON H(enfant,1−k), car −q ≥ k équivaut à q ≤ −k, c'est-à-dire non(q ≥ 1−k). Aux terminaux, comparer le score exact (avec distance). La profondeur diminue avec chaque prise, donc la preuve est une induction sur le nombre de pièces. Une fenêtre unité [k−1,k] ne change jamais alpha si le coup courant échoue ; si un coup réussit, elle coupe immédiatement. Ainsi, avec ordre de coups et arbre identiques, la sonde booléenne et la recherche fail-soft visitent les mêmes coups. Elle conserve le seuil et non la valeur retournée, ni l'ordre de préférence entre deux échecs. Le score de coupure, la table de transposition (TT) et les heuristiques qui exploitent les magnitudes ne sont donc pas librement substituables.

### Garde pour Jass (audit du code)

- Révision [search.cpp](https://github.com/jfrancoiscollin/jass/blob/03c0c0b1532d08d2a262aeb240332c11f6e053d6/src/search.cpp#L776-L910) : conserver tous les contrôles d'arrêt, de répétition, demi-coups, tablebases, TT, terminalité et limite de ply avant quiescence. Ne pas court-circuiter les chemins historiques ni forcer une réentrée.

- Candidat étroit : Multi-Cut, [lignes 1222–1227](https://github.com/jfrancoiscollin/jass/blob/03c0c0b1532d08d2a262aeb240332c11f6e053d6/src/search.cpp#L1204-L1229), où sc n'est utilisé que pour sc ≥ beta, puis return beta. Quand rdepth=1, le sous-appel atteint directement le cas depth=0, sauf gardes préalables. Exiger aussi les budgets quiescence forcing/promo/sacs/threat à zéro, pas de réentrée ni trace de scores ni dépassement de ply, préserver l'ordre de génération, les compteurs d'arrêt et l'accumulateur. Une fois toutes ces conditions vérifiées, la sonde peut retourner seulement le booléen équivalent (seuil enfant 1−beta, puis négation). Ne pas généraliser à rdepth>1 : caches et ordre des coups changeraient.

- Null move [1055–1059](https://github.com/jfrancoiscollin/jass/blob/03c0c0b1532d08d2a262aeb240332c11f6e053d6/src/search.cpp#L1055-L1061) est également une comparaison, mais safe_depth≥1 : pas de remplacement immédiat. Les probes Scan, ProbCut et razoring retournent le score (ou score−marge) ; PVS exploite le score pour la re-recherche et le meilleur coup. Éviter absolument un remplacement global par alpha/beta. Les sondes à seuil ne prouvent pas que la politique sélective Multi-Cut est elle-même un minimax exact.

### A. Contrôle de la preuve : sondes de quiescence

Deux cohortes disjointes de 100 positions générées depuis la position initiale (seeds 77171 et 66889, 12–82 demi-coups légaux aléatoires, ≥13 pièces, ≥4 de chaque côté), trait respecté, captures majoritaires avec trajets complets, pions et dames. Sept seuils définis avant l'évaluation par base matériel/placement + {−128,−64,−16,0,16,64,128}. Poids synthétiques entiers −4..4 et géométries réelles 8cf / v4, évaluation de coupure non terminale. Pas de tablebase ni d'historique de nulle ; pas de WDL. Pour les captures, nombre de pièces diminue. Résultats :

| Motifs | Seed | Sondes | Nœuds | Lectures complètes | Lectures sonde | Échecs seuil / visites |
|---:|---:|---:|---:|---:|---:|---:|
| 32 | 77171 | 700 | 926 | 22 432 | 12 432 | 0 / 0 |
| 32 | 66889 | 700 | 1 006 | 22 560 | 11 368 | 0 / 0 |
| 8 | 77171 | 700 | 926 | 5 608 | 1 512 | 0 / 0 |
| 8 | 66889 | 700 | 1 012 | 5 680 | 1 422 | 0 / 0 |

Les seuils sont des scénarios de contrôle (pas les fenêtres réelles Multi-Cut Jass). Les économies de lectures ne suffisent pas à établir les économies de temps.

### B. Seconde approximation certifiée : table grossière de deux bits

Si chaque poids entier w est associé à un représentant m et un rayon d tels que |w−m|≤d, alors la somme partiellement évaluée appartient à [S−D,S+D] avec D=somme des rayons et des bornes restantes. Les quantifications sont fixes et score-blind vis-à-vis de la décision courante. Dans le test, q=floor((w+4)/3), m=3q−3 et d=1 ; vérifier exhaustivement chaque entrée de la table. Le signe du trait ne modifie pas le rayon. Une table compacte peut ainsi prouver certains seuils sans les lectures denses, avec repli exact. Pour mg/eg réels, appliquer les poids de phase non négatifs et la transformation monotone finale à l'intervalle, borner ou calculer le FM/extras ; arrondis conservateurs obligatoires.

### C. Microbenchmark, deux cohortes précédentes + deux nouvelles

Référence A4 de 02h40 (seeds 71139,130317, 8 800 et 8 691 traces) et contrôle supplémentaire (39571,94037 ; 8 409 et 5 421 traces, premières 16 positions uniques par seed, 12–82 demi-coups, profondeur 1–4, même générateur). Rejouer les fenêtres synthétiques exportées du moteur prototype. 32 motifs, deux int32 accolés, 17 006 112 entrées ; table dense ≈136 Mo, table 2 bits ≈4,25 Mo. Échauffement et mesures alternées (32 répétitions par processus), cinq processus pour 32 motifs. Comparaison exacte des valeurs tronquées à la fenêtre, tous les modes zéro écart sur chaque feuille. m0 dense (prefetch quatre entrées à l'avance) ; m1 bornes globales par blocs de huit avec prefetch du bloc entier ; m2 table compacte puis repli dense ; m3 table compacte + test partiel + repli dense.

| Seed 32 | Feuilles | m0 lectures | m1 lectures | m3 lectures denses | m3 lectures compactes |
|---:|---:|---:|---:|---:|---:|
| 71139 | 8 800 | 281 600 | 181 912 | 151 424 | 188 768 |
| 130317 | 8 691 | 278 112 | 207 416 | 175 424 | 213 016 |
| 39571 | 8 409 | 269 088 | 191 928 | 164 960 | 198 256 |
| 94037 | 5 421 | 173 472 | 91 944 | 76 512 | 96 344 |

Pour 31 321 feuilles, m1 économise 25–47 % des lectures. Les médianes de temps m1 sont inférieures à m0 dans 20/20 comparaisons processus×cohorte (une quasi-égalité), gain médian des ratios par cohorte ≈50 %, 25 %, 30 %, 50 %. Exemple premier processus, m0/m1/m3 en ms : 0,467/0,319/0,837 ; 0,434/0,321/1,110 ; 0,420/0,313/0,945 ; 0,246/0,130/0,411. M2 et m3 restent plus lents : la double lecture annule leur bénéfice. Ce résultat porte sur un noyau, et non sur la durée totale de recherche.

Contrôle spécifique géométrie 8cf (même génération mais 8 premiers motifs, fenêtres régénérées avec cette évaluation et traces 7 674, 5 674 ; blocs de deux). M1 lectures 35 332/61 392 et 18 384/45 392, aucune divergence, mais plus lent dans les six comparaisons (trois processus). M3 : 18 856 et 11 736 lectures denses + 39 556 et 20 358 compactes, encore plus lent. Variante m4 à huit motifs : certificat avant toute lecture, sinon dense sans autre test. 2 189 et 2 897 certificats, exact ; temps non amélioré (plus lent dans 7/8 comparaisons). NO-GO pour intégrer ces variantes au modèle 8cf aujourd'hui.

### D. Modèle réellement entraîné et prochain jalon

[Détail opérationnel omis ; seules les empreintes des modèles sont nécessaires à la reproductibilité.]

### Reproduction

Reprendre trace_windows.js et pat32.json de la section 02h40. Pour les nouveaux contrôles, remplacer les deux seeds/plages par [[39571,12,82],[94037,12,82]]. Pour 8cf : .slice(0,8) sur pat, écrire traces de 12 int32 au lieu de 36 avec préfixe windows8-. Compiler le code ci-dessous par g++ -O3 -march=native -std=c++17 ; lancer sur les quatre fichiers d'origine et contrôles, puis remplacer N=32 par N=8, incréments de blocs 8 par 2 et masque (i&7)==7 par (i&1)==1 pour 8cf. Pour m4, tester base±N*A puis appeler exact(r,c) si non certifié. Aucun changement de production.

```cpp
#include <bits/stdc++.h>
using namespace std;
constexpr int N=32,B=531441,A=4;
struct W{int32_t mg,eg;}; struct Trace{int32_t base,t,alpha,beta,idx[N];};
uint32_t mix(uint32_t x){x=(x^(x>>16))*0x45d9f3bu;x=(x^(x>>16))*0x45d9f3bu;return x^(x>>16);}
vector<W> weights(N*B); vector<uint8_t> coarse((N*B+3)/4);
volatile int64_t sink=0;
int clip(int v,int a,int b){return min(max(v,a),b);}
struct Counts{int64_t full=0,compact=0,cert=0;};
inline int cell(const Trace&r,int i){return i*B+r.idx[i];}
inline int exact(const Trace&r,Counts &c){int v=r.base;for(int i=0;i<4;i++)__builtin_prefetch(&weights[cell(r,i)]);
 for(int i=0;i<N;i++){if(i+4<N)__builtin_prefetch(&weights[cell(r,i+4)]);
 v+=r.t*weights[cell(r,i)].mg;c.full++;}return clip(v,r.alpha,r.beta);}
int global8(const Trace&r,Counts&c){int v=r.base;for(int i=0;i<=N;i+=8){int rad=(N-i)*A;
 if(v-rad>=r.beta){c.cert++;return r.beta;}if(v+rad<=r.alpha){c.cert++;return r.alpha;}
 if(i==N)return clip(v,r.alpha,r.beta);
 for(int j=i;j<i+8;j++)__builtin_prefetch(&weights[cell(r,j)]);
 for(int j=i;j<i+8;j++){v+=r.t*weights[cell(r,j)].mg;c.full++;}}
 return 0;}
template<bool Early> int bound(const Trace&r,Counts&c){int mid=r.base;
 if constexpr(Early){if(mid-N*A>=r.beta){c.cert++;return r.beta;}if(mid+N*A<=r.alpha){c.cert++;return r.alpha;}}
 for(int i=0;i<4;i++)__builtin_prefetch(&coarse[cell(r,i)>>2]);
 for(int i=0;i<N;i++){if(i+4<N)__builtin_prefetch(&coarse[cell(r,i+4)>>2]);
 int col=cell(r,i),q=(coarse[col>>2]>>((col&3)*2))&3;mid+=r.t*(3*q-3);c.compact++;
 if constexpr(Early){if((i&7)==7){int rad=(i+1)+(N-i-1)*A;if(mid-rad>=r.beta){c.cert++;return r.beta;}if(mid+rad<=r.alpha){c.cert++;return r.alpha;}}}}
 if(mid-N>=r.beta){c.cert++;return r.beta;}if(mid+N<=r.alpha){c.cert++;return r.alpha;}
 return exact(r,c);}
using F=int(*)(const Trace&,Counts&);
int main(int argc,char**argv){
 for(int i=0;i<N;i++)for(int k=0;k<B;k++){int v=int(mix(uint32_t(k)+uint32_t(i+1)*50017u)%(2*A+1))-A;int col=i*B+k;weights[col]={v,0};int q=(v+4)/3;coarse[col>>2]|=q<<((col&3)*2); if(abs(v-(3*q-3))>1)return 2;}
 F fun[]={exact,global8,bound<false>,bound<true>};
 for(int a=1;a<argc;a++){ifstream f(argv[a],ios::binary|ios::ate);size_t n=f.tellg()/sizeof(Trace);f.seekg(0);vector<Trace>tr(n);f.read((char*)tr.data(),n*sizeof(Trace));
 vector<int> ref;for(auto&r:tr){Counts c;ref.push_back(exact(r,c));}
 cout<<argv[a]<<" leaves="<<n<<endl;
 for(int m=0;m<4;m++){Counts c;int bad=0;for(size_t i=0;i<n;i++)bad+=fun[m](tr[i],c)!=ref[i];cout<<"m="<<m<<" bad="<<bad<<" cert="<<c.cert<<" full="<<c.full<<" compact="<<c.compact<<endl;}
 vector<double>ts[4];for(int it=0;it<32;it++)for(int j=0;j<4;j++){int m=(it+j)%4;Counts c;int64_t sum=0;auto st=chrono::steady_clock::now();for(auto&r:tr)sum+=fun[m](r,c);sink=sum+c.full+c.compact; ts[m].push_back(chrono::duration<double,milli>(chrono::steady_clock::now()-st).count());}
 for(int m=0;m<4;m++){sort(ts[m].begin(),ts[m].end());cout<<"m="<<m<<" p25="<<ts[m][8]<<" median="<<ts[m][16]<<" p75="<<ts[m][24]<<endl;}}
}

```

Sonde de seuil : reprendre trace_windows.js jusqu'avant function ev (y compris term/cohort, sans le reste), ajouter le code ci-dessous. Variante 8cf : .slice(0,8) et incréments de blocs 2 plutôt que 8.

```javascript
function full(a,t,alpha,beta,stats,ply=0){
 stats.nodes++;let ms=moves(a,t);if(!ms.length)return -100000+ply;
 if(!ms[0].dead.length){let v=evalPos(a,t);for(let i=0;i<N;i++){v+=term(a,t,i);stats.reads++}return v;}
 let best=-100001;for(let m of ms){let v=-full(play(a,t,m),-t,-beta,-alpha,stats,ply+1);best=Math.max(v,best);alpha=Math.max(alpha,best);if(alpha>=beta)break;}
 return best;
}
function pred(a,t,k,stats,ply=0){
 stats.nodes++;let ms=moves(a,t);if(!ms.length)return -100000+ply>=k;
 if(!ms[0].dead.length){let v=evalPos(a,t);for(let i=0;i<=N;i+=8){
  let rad=(N-i)*amp;if(v-rad>=k)return true;if(v+rad<k)return false;
  if(i===N)throw Error('unreachable');
  for(let j=i;j<i+8;j++){v+=term(a,t,j);stats.reads++}}
 }
 for(let m of ms)if(!pred(play(a,t,m),-t,1-k,stats,ply+1))return true;
 return false;
}
let seen=new Set();
for(let seed of [77171,66889]){
 let co=cohort(seed,100,12,82),bad=0,visdiff=0,caps=0,termcases=0,probes=0,reads0=0,reads1=0,nodes=0;
 for(let {a,t} of co){let key=t+':'+a.join(',');if(seen.has(key))throw Error('duplicate');seen.add(key);if(moves(a,t)[0]?.dead.length)caps++;
 for(let d of [-128,-64,-16,0,16,64,128]){
  let k=evalPos(a,t)+d,f={reads:0,nodes:0},p={reads:0,nodes:0};
  let x=full(a,t,k-1,k,f),y=pred(a,t,k,p);bad+=(x>=k)!==y;visdiff+=f.nodes!==p.nodes;reads0+=f.reads;reads1+=p.reads;nodes+=f.nodes;probes++;
 }
 }console.log({seed,roots:co.length,caps,probes,bad,visdiff,nodes,reads0,reads1});
}
return 0;}trial();

```
