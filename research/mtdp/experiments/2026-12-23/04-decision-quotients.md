# Journal expérimental MTDP — 23–24 décembre 2026

Compilation des notes scientifiques de la session ; résultats historiques, non déployés et à interpréter sous les hypothèses indiquées. Les résultats isolés ou négatifs sont conservés. Les références aux opérations de connexion et aux chemins de stockage privé sont omises.

# 23 décembre 2026, 21h — Dual du hitting set : choisir les caractéristiques, pas les classes oracle

**Résultat.** On peut formuler exactement la recherche d'une signature géométrique décisionnellement suffisante sur un corpus fini comme un problème de couverture d'hypergraphe. Cela donne une méthode de sélection des caractéristiques avec un coût explicite plutôt qu'une multiplication arbitraire de motifs.

Soit σ₀ une partition initiale score-blind, A l'univers fini des étiquettes d'actions sur une classe (trajet complet et garde légale si nécessaire), Gε(s) ⊆ A les étiquettes légales et ε-optimales de s à horizon fixé. Une caractéristique fⱼ est une fonction de l'état, indépendante des scores lors de l'inférence. Pour tout ensemble T inclus dans une classe σ₀ et tel que ∩_{s∈T} Gε(s)=∅, définir D(T)={j : fⱼ n'est pas constante sur T}.

**Théorème.** Le raffinement σ_J(s)=(σ₀(s),(fⱼ(s))_{j∈J}) est compatible au sens décisionnel sur le corpus si et seulement si J ∩ D(T) ≠ ∅ pour tout T incompatible. Il suffit de considérer les T de taille ≤ |A|. Preuve, sens direct : si un T incompatible n'est séparé par aucune caractéristique sélectionnée, tous ses états restent dans la même fibre, qui n'admet aucune action commune. Réciproque : si une fibre finale est incompatible, prendre pour chaque a∈A un état de la fibre où a∉Gε(s). La réunion des témoins, de taille au plus |A|, est incompatible et toutes les caractéristiques sélectionnées y sont constantes, contradiction. Dans le cas sans action (terminal), traiter la terminalité séparément. Si D(T)=∅, aucun raffinement par la famille de caractéristiques considérée ne suffit. Ce théorème n'est pas celui de la partition oracle minimale : il minimise une sélection de variables fixées, et non le nombre de sous-classes libres.

Une optimisation exacte du coût de signature additif est donc min Σⱼ cⱼ zⱼ sous Σ_{j∈D(T)} zⱼ ≥ 1, zⱼ∈{0,1}. Le nombre de fibres obtenues, les coûts réels non additifs et les latences doivent être calculés ensuite. À deux actions, les témoins minimaux sont les paires de préférences strictement opposées ; à trois actions ou plus, les conflits collectifs sont indispensables (ex. {a,b},{b,c},{a,c}). Contrôle combinatoire : 1 000 instances synthétiques seed 1234567, six états, trois étiquettes, quatre variables ternaires, deux classes initiales ; 16 masques par instance, zéro divergence entre vérification directe des fibres et couverture des hyperarêtes, 361 témoins triples sans conflit par paires.

## Application : une distance géométrique peu coûteuse, vérifiée et falsifiée à horizon supérieur

Corpus exhaustif précédent de 29 218 états (Blanc un pion, Noir deux pions distincts ; trait blanc, deux mouvements calmes, historique vierge). σ₀ : case blanche et multiensemble des rangées et signes horizontaux noirs ; étiquettes des deux coups par colonne de destination. Les 7 variables candidates sont fixées avant calcul des Q : signe du plus proche horizontalement (ex æquo conservés) ; écart horizontal entre Noirs ; distances horizontales plafonnées à 4 ; distances aux diagonales plafonnées à 3 ; proximité du bord plafonnée à 2 ; masque de prise immédiate après chaque coup ; pour chaque destination d, min(6, min_{n noir}(|r_d-r_n|+|c_d-c_n|)). La dernière variable F₆ ne nécessite pas de générer les réponses de l'adversaire : deux minima sur quatre distances Manhattan après génération des coups racine déjà requise.

Calcul exact terminal ±1 et coupure non terminale 0. Générateur complet (prises quatre sens, majorité globale, rafle récursive, victimes encore bloquantes, dames volantes, promotion en fin de coup). H2 reproduit exactement les quatre fréquences antérieures 24 028 / 2 073 / 2 070 / 1 047 et 29 incompatibilités σ₀. H4 reproduit 93 incompatibilités σ₀ (478 états), 20 incompatibilités S₁ (108 états). H6 reproduit 79 incompatibilités σ₀ et 8 S₁. Historique vierge, horizons limités comme dans le contrôle précédent, aucun WDL infini attribué aux 0.

Apprentissage disjoint par case blanche : w mod 3 ≠ 0 (20 340 états), contrôle w mod 3 = 0 (8 878). Les caractéristiques sont gelées, choix du masque minimal en nombre de variables sur l'apprentissage, puis départage par nombre de fibres d'apprentissage et ordre numérique ; valeurs de contrôle non utilisées pour choisir. L'algorithme exhaustif teste les 128 masques.

À h=4, les 64 classes incompatibles d'apprentissage et les hyperarêtes (19 masques distincts) imposent une caractéristique minimale unique F₆. Elle donne 8 846 classes d'apprentissage et 4 110 de contrôle, avec **zéro incompatibilité** sur les deux (12 956 classes au total, 55,66 % de moins que les états). Elle est aussi compatible à h=2. L'ancien masque S₁ utilise moins de classes à h=4 (8 614), mais ne préserve pas la décision. Le précédent S₂ est plus compact (11 654 et zéro à h=4) ; F₆ a pour intérêt le coût géométrique potentiellement plus faible et une seule variable vectorielle, pas une meilleure compression absolue.

Falsification du masque gelé F₆ à h=6 : quatre classes incompatibles, 16 états, contre 79 classes de σ₀. Témoin Blanc 33, Noirs {1,4} contre {2,5}, même signature σ₀ et F₆=(6,6), valeurs h2=(0,0) dans les deux positions, h6=(0,−1)/(−1,0). Le côté du pion le plus proche distingue les témoins. H6 : minimum deux variables dans le corpus ; en exploration (pas un nouveau holdout indépendant), le masque F₀+F₆ satisfait tous les conflits (15 956 classes). Le masque choisi en priorité par la règle d'apprentissage (F₀+F₅) échoue sur une classe de contrôle : ne pas confondre ajustement et validation.

Contrôle de transfert du F₆ gelé vers un pion blanc contre un pion noir et une dame noire, six cases blanches {12,18,23,27,34,39}, 10 582 états ; signature de base distinguant le type noir. À h=4, σ₀ échoue sur 252 classes (1 644 états) et F₆ sur 163 (681 états) : transfert réfuté. Ajouter le masque de capture à F₆ (analyse exploratoire) laisse 3 mauvaises classes (9 états ; 6 831 classes), contre 9 mauvaises classes (46 états ; 4 990 classes) pour le masque seul. La famille de sept variables exige au minimum trois caractéristiques sur le corpus avec dame à h=4, alors que l'apprentissage seul en sélectionne deux : validation indépendante indispensable.

**Implication Jass.** La formulation permet de chercher une signature orientant les coups au moindre coût pour un ensemble d'états et un horizon précis, et de produire un témoin exact lorsqu'une caractéristique manque. F₆ est un candidat de classement, pas une autorisation d'élaguer. Prochaine expérience : tester la généralisation sur positions à davantage de matériel, en distinguant les conflits à horizon fini des pertes prouvées et les ex æquo à coupure nulle ; comparer le coût d'extraction de F₆ au masque de prise, puis le nombre de nœuds avec le meilleur ordre Jass (TT/history) sur un protocole borné. Préserver indépendamment les gains d'évaluation cumulables du test factoriel. 

## Reproduction autonome (JavaScript)

Le programme reproduit h2/h4. Pour h6 remplacer le dernier horizon d'appel de value de 3 à 5. Pour le contrôle avec dame, remplacer la boucle de racines par w ∈ {12,18,23,27,34,39}, x ∈ 1..45, y ∈ 1..50, distincts ; a[x]=−1 et a[y]=−2 ; σ₀ utilise le type i (0 pion, 1 dame) avant rangée et signe, sans permutation des types. La variable F₆ reste inchangée.

```javascript
const G=[null],B=Array.from({length:10},()=>Array(10).fill(0));
for(let r=0;r<10;r++)for(let c=0;c<10;c++)if((r+c)%2){B[r][c]=G.length;G.push([r,c])}
const D=[[1,1],[1,-1],[-1,1],[-1,-1]],id=(r,c)=>B[r]?.[c]||0;
function gen(a,t){let takes=[],quiet=[],best=0;
 for(let n=1;n<=50;n++)if(Math.sign(a[n])===t){let k=Math.abs(a[n])===2;
  const rec=(s,dead,path)=>{let [r,c]=G[s],moved=false;
   for(let [dr,dc] of D){let rr=r+dr,cc=c+dc,y=id(rr,cc);
    while(k&&y&&!a[y]){rr+=dr;cc+=dc;y=id(rr,cc)}
    if(!y||Math.sign(a[y])!==-t||dead.includes(y))continue;
    rr+=dr;cc+=dc;let z=id(rr,cc);
    while(z&&!a[z]){moved=true;a[s]=0;a[z]=t*(k?2:1);rec(z,[...dead,y],[...path,z]);a[z]=0;a[s]=t*(k?2:1);if(!k)break;rr+=dr;cc+=dc;z=id(rr,cc)}
   }
   if(!moved&&dead.length){if(dead.length>best){best=dead.length;takes=[]}if(dead.length===best)takes.push({n,z:s,dead,path})}
  };
  rec(n,[],[n]);let [r,c]=G[n];
  for(let [dr,dc] of D)if(k||dr===-t){let rr=r+dr,cc=c+dc,z=id(rr,cc);while(z&&!a[z]){quiet.push({n,z,dead:[],path:[n,z]});if(!k)break;rr+=dr;cc+=dc;z=id(rr,cc)}}
 }return takes.length?takes:quiet;
}
function play(a,m){let b=a.slice(),p=b[m.n];b[m.n]=0;for(let x of m.dead)b[x]=0;b[m.z]=p===1&&m.z<=5?2:p===-1&&m.z>=46?-2:p;return b}
function key(a,t,h){let v=[t,h];for(let i=1;i<=50;i++)if(a[i])v.push(i*5+a[i]+2);return v.join(',')}
let memo=new Map();function value(a,t,h){let k=key(a,t,h),v=memo.get(k);if(v!==undefined)return v;let ms=gen(a,t);if(!ms.length)v=-t;else if(!h)v=0;else{v=-t;for(let m of ms){let u=value(play(a,m),-t,h-1);v=t===1?Math.max(v,u):Math.min(v,u);if(v===t)break}}memo.set(k,v);return v}
const names=['côté plus proche','écart horizontal noir-noir','distances horizontales 0..4 plafonnées','distance aux diagonales 0..3 plafonnée','proximité bord 0..2','masque de prise immédiate après chaque coup','min distance Manhattan de chaque destination plafonnée 6'];
const rows=[];for(let w=6;w<=50;w++)for(let x=1;x<=45;x++)for(let y=x+1;y<=45;y++)if(w!==x&&w!==y){let a=Array(51).fill(0);a[w]=1;a[x]=a[y]=-1;let ms=gen(a,1);if(ms.length!==2||ms.some(m=>m.dead.length))continue;ms.sort((a,b)=>G[a.z][1]-G[b.z][1]);
 let [wr,wc]=G[w],ors=[x,y].map(n=>[G[n][0]-wr,G[n][1]-wc]),sorted=d=>d.sort((a,b)=>a-b).join(','),dmin=Math.min(...ors.map(([r,c])=>Math.abs(c)));
 let sig=[w,...[x,y].map(n=>G[n][0]+':'+Math.sign(G[n][1]-wc)).sort()].join('|');
 let succ=ms.map(m=>play(a,m));
 // All candidate features computed from root or its immediate legal successors before reading any minimax score.
 let f=[sorted(ors.filter(([r,c])=>Math.abs(c)===dmin).map(([r,c])=>Math.sign(c))),Math.abs(G[x][1]-G[y][1]),sorted(ors.map(([r,c])=>Math.min(4,Math.abs(c)))),sorted(ors.map(([r,c])=>Math.min(3,Math.abs(Math.abs(r)-Math.abs(c))))),sorted([x,y].map(n=>Math.min(2,G[n][1],9-G[n][1]))),succ.map(b=>+gen(b,-1).some(m=>m.dead.length)).join(''),ms.map(m=>Math.min(6,...[x,y].map(n=>Math.abs(G[n][0]-G[m.z][0])+Math.abs(G[n][1]-G[m.z][1])))).join(',')];
 rows.push({w,x,y,sig,f,succ});
}
for(let r of rows){r.q2=r.succ.map(b=>value(b,-1,1));r.q4=r.succ.map(b=>value(b,-1,3));delete r.succ}
function dist(rows,q){let out={};for(let r of rows)out[r[q]]=(out[r[q]]||0)+1;return out}
function groups(rows,mask,q){const map=new Map();for(let r of rows){let k=r.sig+'|'+r.f.filter((_,i)=>mask>>i&1).join('|'),v=r[q],g=v[0]>v[1]?1:v[1]>v[0]?2:3;let z=map.get(k)||{g:3,n:0};z.g&=g;z.n++;map.set(k,z)}return {classes:map.size,bad:[...map.values()].filter(z=>z.g===0).length,badStates:[...map.values()].filter(z=>z.g===0).reduce((s,z)=>s+z.n,0)}}
function edges(rows,q){const classes=new Map();for(let r of rows){let v=r[q],g=v[0]>v[1]?0:v[1]>v[0]?1:-1;if(g<0)continue;let z=classes.get(r.sig)||[[],[]];z[g].push(r);classes.set(r.sig,z)}let ed=new Map();for(let [sig,[l,r]] of classes)for(let a of l)for(let b of r){let d=0;for(let i=0;i<names.length;i++)if(a.f[i]!==b.f[i])d|=1<<i;ed.set(d,(ed.get(d)||0)+1)}return ed}
let train=rows.filter(r=>r.w%3!==0),test=rows.filter(r=>r.w%3===0),out={n:rows.length,train:train.length,test:test.length,memo:memo.size,dist2:dist(rows,'q2'),dist4:dist(rows,'q4'),names};
for(let q of ['q2','q4']){let e=edges(train,q),full=edges(rows,q),fit=[];for(let mask=0;mask<1<<names.length;mask++)if([...e.keys()].every(d=>(d&mask)!==0)){let st=groups(train,mask,q);fit.push({mask,count:mask.toString(2).replace(/0/g,'').length,classes:st.classes})}fit.sort((a,b)=>a.count-b.count||a.classes-b.classes||a.mask-b.mask);let best=fit[0],choices=best?fit.filter(a=>a.count===best.count).map(a=>({...a,features:names.filter((_,i)=>a.mask>>i&1),test:groups(test,a.mask,q),all:groups(rows,a.mask,q)})):[];out[q]={baseTrain:groups(train,0,q),baseTest:groups(test,0,q),baseAll:groups(rows,0,q),trainEdges:[...e],fullEdges:[...full],choices,fullMinCount:Math.min(...Array.from({length:1<<names.length},(_,mask)=>[...full.keys()].every(d=>d&mask)?mask.toString(2).replace(/0/g,'').length:Infinity)),allSingles:names.map((name,i)=>({name,all:groups(rows,1<<i,q)})),allWithS1:groups(rows,1<<5,q)}}
console.log(JSON.stringify(out));
```

# 23 décembre 2026, 21h40 — Réplication du cumul et raffinement adaptatif

**Résultat moteur :** le gain cumulé A+B est répliqué sur un second lot indépendant de 64 racines : −7,17 % CPU médiane, −7,60 % CPU cumulé et 49/64 mesures favorables. Les quatre variantes donnent les mêmes scores, coups, variantes principales et nœuds. En regroupant les deux lots, A+B atteint −5,73 % CPU médiane, −3,95 % CPU cumulé sur 128 mesures appariées, avec 95/128 favorables. A seul conserve un meilleur CPU cumulé de peu (−4,28 % sur les deux lots). Les deux variantes restent candidates, et la réduction mémoire exacte de B est indépendante du gain temporel.

Protocole identique au factoriel précédent : nouveau lot de seeds 54329, 86117, 29383, 71947, 16 racines par seed, 16 racines comportant des dames. Les 64 hashes racine sont distincts et ne recoupent ni le premier factoriel ni l'A/B géométrie indépendant. Profondeur 8, limite exacte 16 000 nœuds, table TT neuve de 4 MiB, un thread, poids CURRICULUM authentifiés inchangés. Quatre binaires recompilés indépendamment, seuls seeds du harness changés ; même plan de Williams, 8 répétitions × 4 cohortes × 2 cœurs. Sur chaque variante, 8 712 visites statiques, empreinte 16563265350581701978, 622 600 nœuds et 281 438 appels d'évaluation. Les 8 fichiers de reçus ont exactement le même SHA-256 d4d94f7985c5cfa593aa2ec734555cfcd2f85193f041861be24e3ef4f5c4e02a, et chaque répétition timing vérifie ses reçus.

- A : ratio CPU médian 0,95911 ; CPU total 0,93648 ; 40/64 favorables.

- B : ratio CPU médian 0,97694 ; CPU total 0,96581 ; 39/64 favorables.

- A+B : ratio CPU médian 0,92828 ; CPU total 0,92396 ; wall médian 0,93063 ; 49/64 favorables.

- A+B par cœur : médiane 0,93792 (CPU 4), 0,92422 (CPU 5). Par cohorte : 0,89678 / 0,91676 / 0,95151 / 0,94497 ; chacune a un gain cumulé. Interaction médiane 1,01459 (pas de synergie multiplicative répliquée).

- Deux lots réunis : A −2,88 % médiane, −4,28 % cumulé ; B −1,74 % médiane, −1,56 % cumulé ; A+B −5,73 % médiane, −3,95 % cumulé. A+B a un wall total inférieur de 4,18 %. Mesures répétées par cohorte, pas 128 observations indépendantes. Les résultats restent spécifiques à cette machine et ce budget : prochain contrôle sur architecture ou profondeur différente, sans changer l'ordre des décisions.

SHA-256 binaires : base 23d7cdb05262daf68fbacc204ed86ec0a0326e6ae1bbc79147d6f4fb2440f1cb ; A c1907788493336fbfc95581016106c8055fab1d65bb3f96446bb5c50d2ad85fc ; B f24bc77ff8955b270dda6a6a86a7d0f2ecfd646328f40429c5b8aba50b37eb9d ; A+B 366428fd17da95546cfcbd87c8c72ca2cdd2e94020af71a80069f2e043d2d3e2.

## Théorème : coût minimal d'un raffinement adaptatif sur un corpus fini

Au lieu d'extraire toutes les caractéristiques sélectionnées par le hitting set dual pour chaque état, on peut choisir une caractéristique conditionnellement à la classe courante. Sur un ensemble fini S, des poids de fréquence μ(s) ≥ 0 (strictement positifs si tous les états doivent contribuer au coût), les coûts c_j ≥ 0, et les ensembles d'actions ε-optimales G(s) définis plus haut, notons U les caractéristiques encore disponibles. C(S,U) représente le coût pondéré minimal de requêtes dans un arbre dont chaque feuille possède une action commune et dont les nœuds internes testent un f_j. Si l'intersection des G(s) est non vide, C=0. Si elle est vide et aucune caractéristique ne sépare S, C=+∞. Sinon,

C(S,U)=min_{j∈U, f_j non constante sur S} [c_j Σ_{s∈S}μ(s) + Σ_v C({s∈S:f_j(s)=v}, U\{j})].

Preuve par induction sur |U| : une feuille valide a un coût nul et est donc optimale lorsqu'elle est possible. Sinon, tout arbre admissible commence par une caractéristique non constante (un test constant ou répété peut être supprimé). Chaque branche est un sous-problème indépendant pour les caractéristiques restantes. L'induction minore chaque sous-arbre par sa solution optimale ; choisir le j minimisant la somme et réaliser chacun de ces sous-arbres attient cette borne. Une classe de base absente ou sans certificat ne permet pas une décision sûre. Ce résultat suppose coûts additifs indépendants du chemin, valeurs discrètes sur le corpus et ensemble fini de candidats ; aucun gain de temps ni généralisation hors corpus n'en découle.

**Contrôle exact à trois pions, h=4 :** sur les 29 218 états exhaustifs et les sept caractéristiques fixes du test de 21 h, avec coût unitaire et distribution uniforme, l'arbre optimal par classe de base utilise 478 requêtes au total, toutes dans les 93 classes initialement incompatibles ; 28 740 états n'ont besoin d'aucune caractéristique supplémentaire. La signature fixe F₆ en utilise 29 218. Le gain théorique d'extraction est de 98,36 % (pas du temps moteur), sans échec ni branche absente sur ce corpus exhaustif. L'arbre sert de certificat seulement pour les classes intégralement couvertes et la convention de valeurs utilisée ; il requiert le pré-calcul des valeurs et le stockage des décisions. La réduction n'est pas une nouvelle preuve de compression en espace, et ne tient pas compte du coût de lookup.

Falsification en apprentissage partiel : partition déterministe par (7x+y) mod 3, x et y les cases des deux pions noirs. Sur les trois plis de 9 740 / 9 739 / 9 739 états de test, l'arbre adaptatif donne 166 / 168 / 176 mauvaises décisions connues et 491 / 500 / 488 branches ou classes inconnues ; F₆ fixe donne 35 / 36 / 43 mauvaises décisions et 1 881 / 1 876 / 1 866 inconnues. Le repli à la recherche complète uniquement sur les branches inconnues **ne suffit donc pas**. Pour Jass, arbre appris = ordre de coups seulement, sauf preuve indépendante exhaustive par classe. La prochaine étape est de déterminer une condition géométrique de couverture vérifiable bon marché, ou d'orienter sans élagage les coups sur des états réels.

Reproduction : conserver le générateur et les lignes de construction des rows et q4 de la section 21 h jusqu'avant function dist ; ajouter le code ci-dessous. Le coût unitaire sert uniquement de proxy.

```javascript
function good(r){return r.q4[0]>r.q4[1]?1:r.q4[1]>r.q4[0]?2:3}
function buck(rows,k){let m=new Map();for(let r of rows){let a=k(r);if(!m.has(a))m.set(a,[]);m.get(a).push(r)}return m}
function solve(rs,remaining){
 let g=rs.reduce((a,r)=>a&good(r),3);
 if(g)return {cost:0,leaf:g&1?1:2};
 let b={cost:Infinity};
 for(let j=0;j<7;j++)if(remaining>>j&1){
  let gs=buck(rs,r=>r.f[j]);if(gs.size<2)continue;
  let cost=rs.length,branches=new Map();
  for(let [v,s] of gs){let t=solve(s,remaining^(1<<j));cost+=t.cost;branches.set(v,t)}
  if(cost<b.cost)b={cost,j,branches};
 }return b
}
function evalTree(t,r){let queries=0;while(t?.branches){queries++;t=t.branches.get(r.f[t.j])}return {queries,choice:t?.leaf||0}}
function calc(tr,te){let roots=buck(tr,r=>r.sig),trees=new Map(),fixed=new Map(),trainCost=0;for(let [s,rs] of roots){let t=solve(rs,127);trees.set(s,t);trainCost+=t.cost;for(let [f,gg] of buck(rs,r=>r.f[6]))fixed.set(s+'|'+f,gg.reduce((g,r)=>g&good(r),3))}
 let ans={train:tr.length,test:te.length,trainCost,trainMean:trainCost/tr.length,baseClasses:roots.size,adaptive:{queries:0,wrong:0,unknown:0,feature0:0},fixed:{queries:te.length,wrong:0,unknown:0}};
 for(let r of te){let t=evalTree(trees.get(r.sig),r);ans.adaptive.queries+=t.queries;if(!t.queries)ans.adaptive.feature0++;if(!t.choice)ans.adaptive.unknown++;else if(!(t.choice&good(r)))ans.adaptive.wrong++;
 let g=fixed.get(r.sig+'|'+r.f[6])||0;if(!g)ans.fixed.unknown++;else if(!((g&1?1:2)&good(r)))ans.fixed.wrong++}
 return ans
}
console.log({full:calc(rows,rows), splits:[0,1,2].map(k=>calc(rows.filter(r=>(r.x*7+r.y)%3!==k),rows.filter(r=>(r.x*7+r.y)%3===k)))});
```

## Mesures brutes de réplication (ms)

```csv
core,g,rep,order,cpu_base,wall_base,cpu_geo,wall_geo,cpu_int16,wall_int16,cpu_combined,wall_combined
4,0,0,0132,143.786,144.121119,128.929,128.930878,130.434,130.590497,127.959,128.253812
4,1,0,1203,290.18,290.536322,153.159,153.476916,144.538,153.353906,177.142,177.577657
4,2,0,2310,167.58,167.912083,168.886,169.260366,183.352,183.886608,159.782,160.074163
4,3,0,3021,117.017,117.329239,124.033,124.646082,133.304,133.301718,107.683,107.68097
4,0,1,1203,148.736,156.032478,134.904,134.900397,128.985,130.822689,125.982,125.980572
4,1,1,2310,193.289,193.58795,163.777,164.198299,142.904,143.220069,164.202,164.197808
4,2,1,3021,145.143,145.55208,147.1,147.113765,164.481,164.819756,140.939,140.938623
4,3,1,0132,133.647,134.067647,177.256,177.262526,186.584,203.0299,168.397,168.730373
4,0,2,2310,138.349,138.346494,145.319,145.735138,181.769,182.063242,148.22,148.232843
4,1,2,3021,155.934,156.260065,164.409,165.585704,183.381,183.420788,184.133,184.724932
4,2,2,0132,154.793,154.9638,136.753,136.75071,165.87,172.768875,160.212,162.34433
4,3,2,1203,144.077,144.145172,189.427,197.407664,136.156,136.165693,113.574,113.574576
4,0,3,3021,143.68,143.677485,157.801,157.827873,146.225,146.221927,129.853,129.849193
4,1,3,0132,183.489,183.501795,150.809,151.022945,149.167,149.165125,150.241,150.237228
4,2,3,1203,135.242,135.255024,128.727,128.735812,132.771,139.447256,128.419,128.416524
4,3,3,2310,128.957,128.955227,122.47,122.468481,125.551,125.564356,145.03,145.124924
4,0,4,0132,194.889,194.885136,191.106,191.118613,155.725,155.783435,153.687,153.702456
4,1,4,1203,178.074,178.069277,124.965,124.963264,152.809,152.807097,187.557,193.901038
4,2,4,2310,140.748,140.744382,148.288,148.285536,155.104,155.10259,132.324,132.377989
4,3,4,3021,132.688,132.686362,111.073,111.087895,121.421,121.418152,114.938,114.966969
4,0,5,1203,148.237,148.235263,153.801,153.812449,137.106,137.137338,138.704,138.704144
4,1,5,2310,156.418,156.432575,151.758,151.771079,143.142,143.140711,141.833,145.851262
4,2,5,3021,149.021,149.017489,144.866,144.864349,147.881,147.877667,145.737,145.771162
4,3,5,0132,127.719,127.717682,117.991,118.006629,138.327,138.36471,129.76,129.757395
4,0,6,2310,139.432,139.429035,144.39,144.388717,143.54,143.536294,124.868,124.866186
4,1,6,3021,185.502,185.530179,126.563,126.561956,307.066,307.069089,161.295,164.757155
4,2,6,0132,282.468,282.475171,184.008,184.024013,177.401,177.395043,208.686,208.732846
4,3,6,1203,121.257,121.254765,133.66,133.657069,130.314,130.310703,130.97,132.845178
4,0,7,3021,137.163,137.20277,134.905,134.901423,134.604,134.600431,134.103,134.109917
4,1,7,0132,163.131,163.127073,118.947,118.947456,148.493,148.507334,134.268,134.294451
4,2,7,1203,138.133,138.129855,139.042,139.062149,142.085,142.099505,160.643,160.638637
4,3,7,2310,117.768,117.764883,119.783,121.530192,128.199,128.198107,124.393,124.389508
5,0,0,1203,137.659,138.055283,127.996,129.89491,118.047,118.061728,116.039,116.043397
5,1,0,2310,132.855,132.875278,112.592,112.59073,126.491,126.489563,120.244,120.24104
5,2,0,3021,131.133,131.646779,169.038,169.035027,132.075,145.402599,120.86,120.981628
5,3,0,0132,158.07,158.066098,106.289,106.288346,115.599,126.582967,107.278,107.277434
5,0,1,2310,122.196,122.210292,120.369,120.385961,129.897,165.337332,109.734,109.732531
5,1,1,3021,121.781,121.779552,121.354,121.351928,134.243,134.240617,122.701,122.699911
5,2,1,0132,147.168,147.342992,124.079,124.077658,140.775,140.773553,125.514,125.648967
5,3,1,1203,108.061,108.061024,112.803,112.80178,101.779,101.777122,107.194,107.193567
5,0,2,3021,131.582,133.291909,115.571,115.583689,117.527,117.527165,112.991,117.463133
5,1,2,0132,145.039,145.035832,162.386,162.38177,132.906,133.373851,158.029,158.027582
5,2,2,1203,126.825,126.839667,128.74,128.756012,127.403,127.400364,122.112,122.11002
5,3,2,2310,128.626,128.660707,105.641,105.705702,107.782,107.799557,103.363,103.360858
5,0,3,0132,127.596,131.329754,115.416,115.440567,116.344,116.384754,110.39,110.452776
5,1,3,1203,130.515,130.711637,112.787,113.530552,132.96,132.98486,121.351,121.417192
5,2,3,2310,125.188,125.268813,119.74,119.784969,125.686,126.05865,117.837,117.874451
5,3,3,3021,115.662,115.692124,105.066,105.065936,127.515,127.539871,104.225,104.247224
5,0,4,1203,128.168,129.66769,105.527,105.806883,121.727,121.753366,111.969,111.99611
5,1,4,2310,125.594,125.592555,130.145,130.142171,127.989,128.005113,122.535,122.533462
5,2,4,3021,155.128,155.189041,139.829,139.870552,130.439,130.608603,135.84,136.368585
5,3,4,0132,119.495,119.518125,129.626,129.669369,117.427,117.480354,115.876,115.909545
5,0,5,2310,117.838,117.858626,132.389,135.341848,110.149,110.404731,111.963,112.03355
5,1,5,3021,131.303,131.300223,126.892,126.913089,123.146,123.189073,125.019,125.055567
5,2,5,0132,126.765,127.058349,119.886,119.953637,124.535,124.555092,114.088,114.134149
5,3,5,1203,136.74,136.737573,102.979,103.015999,134.046,134.042872,132.71,132.707846
5,0,6,3021,117.865,117.891953,147.187,147.20805,133.947,135.759418,127.849,128.427236
5,1,6,0132,129.169,129.233453,124.226,124.250398,124.839,124.837059,119.71,119.7329
5,2,6,1203,129.05,129.093125,121.267,121.621929,124.362,124.407243,126.013,126.432252
5,3,6,2310,120.769,120.766211,99.694,99.694168,103.769,103.785475,104.091,104.090222
5,0,7,0132,125.105,125.214359,151.613,151.655473,152.459,152.483604,153.304,155.367233
5,1,7,1203,151.849,151.866319,124.452,124.542549,122.652,122.686951,118.945,119.069101
5,2,7,2310,136.988,137.055932,128.645,128.673307,136.152,136.196668,140.23,140.227603
5,3,7,3021,111.35,111.367789,122.799,122.823072,102.155,102.17398,95.375,95.413917
```

# 23 décembre 2026, 21h44 — Test de profondeur et partage des arbres décisionnels

**Jass : gain cumulé confirmé à budget plus élevé.** Contrôle exceptionnel planifié : 32 nouvelles positions, profondeur maximale 10, limite exacte 32 000 nœuds par recherche, quatre variantes et 32 mesures appariées, sans modification du dépôt ni dépense. A+B réduit le CPU total de 7,35 %, le CPU médian de 7,88 % et le temps mural total de 8,82 %. Même recherche et mêmes décisions ; aucune différence de score, coup, PV, profondeur, arrêt ou compte de nœuds.

Protocole : seeds 49727, 59393, 74819, 97117, 8 racines chacune, six avec dames. 32 hashes uniques, aucun commun aux deux factoriels h8 ni à l'A/B indépendant. Poids CURRICULUM authentifiés inchangés, TT 4 MiB neuve, un thread et plan Williams précédent, quatre répétitions par cohorte sur chacun des deux cœurs. Profondeur effectivement achevée : 19 racines à 10, six à 9, six à 8 et une à 7 ; les 13 autres ont atteint le budget. 3 647 visites statiques, empreinte 13997678797646157987. Reçus : 768 923 nœuds et 346 146 évaluations par variante, SHA-256 commun 78857f94cc68ff82cf1693f1706add332e8d87faf2c62b7a5f2f3fc82220f2ea. Chaque répétition timing vérifie les reçus.

- A : CPU médian 0,95177 ; CPU cumulé 0,96496 ; 21/32 favorables.

- B : CPU médian 0,95057 ; CPU cumulé 0,93266 ; 22/32 favorables.

- A+B : CPU médian 0,92125 ; CPU cumulé 0,92654 ; wall médian 0,92129 ; wall cumulé 0,91180 ; 23/32 favorables.

- A+B par cœur : médiane 0,87965 (CPU 4), 0,95902 (CPU 5) ; cumulé 0,87140 / 0,99658. Par cohorte : cumulé 0,98129 / 0,92907 / 0,94660 / 0,87020. Interaction médiane 1,01517 (pas de synergie multiplicative nette). Variabilité importante ; le candidat A+B conserve une réduction mémoire sans perte et un gain temporel répliqué à deux budgets sur cette machine, mais pas de généralisation inter-machine ni d'avantage Elo démontré.

SHA-256 binaires : base be8eb4eaa47c52b01d90336159eab0bf8afeddc0b86de89009bbab51977fcfb6 ; A a58696ffd82a1e347b000be73b0b07ecdb12ed73e873e1abf47a2bbc19507016 ; B fa00375f2ce6b11ad31fc81601f8515d47bccc0478b3306c154004e238450e95 ; A+B be3bf332d33f996ee4ca833c3c717e9bd4310963acda5aa8293453ffc1686cd3.

**Décision :** conserver A+B et le candidat A, sans changer Jass en production. L'exception de budget est pour ce seul essai. Suite en théorie et petits contrôles ; demander une nouvelle validation si une expérience moteur lourde ou une intégration est nécessaire.

## Compression exacte des arbres adaptatifs déjà construits

Les arbres de la section 21h40 ne doivent pas être matérialisés séparément. Chaque feuille est encodée par l'action choisie ; un nœud interne par (indice de caractéristique, dictionnaire ordonné valeur → identifiant de sous-arbre). Calculer les identifiants de bas en haut, fusionnant les clés identiques. Une clé interne identique implique, par induction sur la hauteur, le même test et la même décision sur chaque branche connue, et la même absence pour toute valeur non répertoriée. Réciproquement, deux arbres structurellement identiques ont la même clé canonique. Pour une forêt fixe, ce partage donne un graphe acyclique avec exactement un enregistrement par sous-arbre structurellement distinct, donc le minimum d'enregistrements pour une représentation qui préserve ces tests, branches et décisions par identité structurelle. Il ne prouve pas l'optimalité d'une autre forêt ni l'équivalence sémantique de structures différentes.

Application au même corpus exhaustif h4 à trois pions, aux sept caractéristiques et au solveur unitaire précédents (sans nouvelle recherche moteur) : 7 180 racines de classes, forêt non partagée 7 356 feuilles et 93 nœuds internes / 269 arcs ; graphe partagé **2 feuilles + 5 nœuds internes / 18 arcs**. Sept identifiants de racine en tout, fréquences 5 678, 1 409, 71, 17, 2, 2, 1. Les classes ambiguës utilisent uniquement F₀ (88 classes) ou F₂ (5 classes) selon la géométrie. Le graphe conserve exactement les 478 requêtes et produit zéro échec décisionnel et zéro inconnue sur 29 218 états. Il faut toujours indexer les 7 180 classes : avec un identifiant sur 3 bits, 7 180 × 3 = 21 540 bits (2 693 octets arrondis) pour les seuls identifiants, hors clés de classe, arcs et coût de lookup. Ce n'est pas le poids mémoire intégral, ni une réduction de 7 449 à 7 de tout l'encodage.

Implication : une signature conditionnelle peut avoir un petit nombre de politiques de décision locales réutilisables, même si les classes de base sont nombreuses. À généraliser seulement après certification des classes ; la falsification hors entraînement reste valable. On cherchera si les sept classes de politiques elles-mêmes sont caractérisables par une signature géométrique simple, sans consulter les scores à l'exécution, et on contrôlera le transfert à h6 et avec dames.

Reproduction : reprendre la construction de rows/q4 et les fonctions good, buck, solve de 21h40, puis ajouter :

```javascript
let roots=buck(rows,r=>r.sig),intern=new Map(),nodes=[],plain={leaf:0,internal:0,edges:0},uses=Array(7).fill(0);
function encode(t){
 if(t.leaf){plain.leaf++;return t.leaf-1}
 plain.internal++;uses[t.j]++;plain.edges+=t.branches.size;
 let kids=[...t.branches].map(([v,u])=>[String(v),encode(u)]).sort((a,b)=>a[0]<b[0]?-1:a[0]>b[0]?1:0);
 let k=JSON.stringify([t.j,kids]);if(!intern.has(k)){intern.set(k,nodes.length+2);nodes.push({j:t.j,kids})}return intern.get(k)
}
let rootids=new Map(),freq={};for(let [s,rs] of roots){let id=encode(solve(rs,127));rootids.set(s,id);freq[id]=(freq[id]||0)+1}
let wrong=0,unknown=0,queries=0;for(let r of rows){let id=rootids.get(r.sig);while(id>=2){let t=nodes[id-2];queries++;id=t.kids.find(([v])=>v===String(r.f[t.j]))?.[1];if(id===undefined)break}if(id===undefined)unknown++;else if(!(good(r)&(id+1)))wrong++}
console.log({roots:roots.size,plain,dag:{leaf:2,internal:nodes.length,edges:nodes.reduce((s,n)=>s+n.kids.length,0),distinctRoots:Object.keys(freq).length},uses,queries,wrong,unknown,freq});
```

## Mesures brutes du contrôle profond (ms)

```csv
core,g,rep,order,cpu_base,wall_base,cpu_geo,wall_geo,cpu_int16,wall_int16,cpu_combined,wall_combined
4,0,0,0132,143.363,143.364591,154.553,154.579662,114.204,114.220088,123.774,123.793742
4,1,0,1203,183.345,183.351128,146.676,146.670843,165.699,165.709412,153.787,153.781262
4,2,0,2310,145.269,145.264325,138.177,138.17519,135.319,135.313811,128.991,129.004909
4,3,0,3021,260.636,330.880626,170.857,170.891086,183.444,183.439254,141.121,141.20881
4,0,1,1203,116.811,116.82509,111.246,111.242367,115.504,115.519105,119.483,119.482102
4,1,1,2310,151.066,151.064212,157.516,157.528954,137.865,137.862003,131.391,131.387583
4,2,1,3021,139.726,139.756041,177.502,192.94158,148.923,148.919157,135.154,135.150925
4,3,1,0132,184.376,184.370775,162.646,162.655338,180.144,180.21258,153.971,153.966817
4,0,2,2310,149.485,149.50032,139.742,139.737709,186.583,186.577183,133.73,133.72636
4,1,2,3021,194.868,194.938454,212.179,243.240118,161.017,161.011766,176.69,176.685232
4,2,2,0132,157.307,157.305911,158.529,158.546116,125.241,125.395328,137.07,137.066737
4,3,2,1203,174.397,174.389415,162.011,162.005967,149.48,150.676831,194.122,194.130638
4,0,3,3021,158.559,158.821162,123.931,123.928151,121.5,121.49728,209.212,209.204856
4,1,3,0132,215.361,230.601898,191.461,191.46638,187.659,187.719199,168.667,168.661239
4,2,3,1203,144.9,144.89842,154.304,154.300763,139.48,139.476277,134.065,134.06188
4,3,3,2310,221.099,221.089845,250.941,250.997036,142.938,142.951162,146.904,146.900629
5,0,0,1203,126.28,126.297848,115.857,115.890202,136.615,136.644389,103.969,103.983812
5,1,0,2310,131.973,132.292055,148.364,148.359361,151.607,151.619823,148.5,148.49596
5,2,0,3021,129.853,129.967918,117.172,117.179102,122.368,123.222167,138.361,140.126434
5,3,0,0132,150.679,153.872371,135.478,135.508878,130.721,131.265296,137.937,137.979253
5,0,1,2310,102.845,102.856232,100.504,100.502914,100.151,100.14804,100.313,100.34032
5,1,1,3021,138.312,138.307154,134.092,134.096951,132.612,132.607831,131.054,131.106179
5,2,1,0132,144.366,146.397288,114.481,114.507105,120.518,120.527003,107.925,107.922815
5,3,1,1203,167.676,168.14303,157.614,157.849549,183.98,184.1447,183.782,183.777109
5,0,2,3021,121.095,121.09158,118.66,118.674591,112.124,112.133422,113.243,113.271173
5,1,2,0132,166.341,166.335378,153.815,154.075985,167.936,168.060542,188.958,198.570378
5,2,2,1203,148.67,148.66614,143.439,143.446767,137.641,137.655235,172.979,173.016908
5,3,2,2310,148.619,148.626472,135.691,135.687413,170.937,170.944179,178.214,178.302004
5,0,3,0132,100.287,100.301461,105.126,105.123672,108.215,108.213414,95.936,95.958306
5,1,3,1203,132.401,132.396303,193.586,204.921648,150.309,150.437521,121.447,121.455871
5,2,3,2310,108.54,108.54971,112.331,112.32805,109.108,109.120229,104.353,104.372824
5,3,3,3021,139.7,139.80222,128.096,128.105732,138.516,138.513434,123.29,123.286484
```

# 23 décembre 2026, 21h49 — Portefeuille minimal de politiques géométriques

**Nouveau résultat :** trois règles géométriques suffisent à couvrir toutes les 7 180 classes du corpus exhaustif h4 à trois pions, au lieu de sept identifiants de politique issus des arbres de la section 21h44. Il reste à sélectionner la règle correcte selon la classe. Un sélecteur géométrique très simple réduit de 71,4 % les erreurs sur les cases blanches tenues à l'écart (154 → 44 sur 8 878 états), mais ne les supprime pas. À h6, le portefeuille lui-même ne couvre plus cinq classes : aucune utilisation pour élagage non certifié.

## Théorème du portefeuille

Pour un ensemble fini de politiques score-blind Π, chaque politique π renvoie une étiquette de mouvement π(s) sans consulter les scores. Considérons une partition initiale σ₀ fixée et le seuil ε. Pour chaque classe C, posons H(C)={π∈Π : pour tout s∈C, π(s)∈Gε(s)}. Une bibliothèque B⊆Π permet d'attribuer une politique commune certifiée à chaque classe si et seulement si B∩H(C)≠∅ pour toute C. Preuve : une attribution admissible choisit forcément un élément de ces intersections ; si toutes sont non vides, choisir arbitrairement un élément de chacune construit l'attribution. Le minimum de politiques stockées est donc un transversal exact de la famille H(C), et H(C)=∅ est un certificat de l'insuffisance du vocabulaire Π. Si les coûts de stockage sont additifs, on minimise leur somme sous les mêmes contraintes de couverture. Différence avec le hitting set des caractéristiques : on minimise le nombre de *fonctions de décision*, pas celui des champs de la signature. Différence avec le partage structurel d'arbres : les fonctions peuvent être totalisées et réutilisées sur diverses classes, même si les arbres structuraux initiaux diffèrent.

Cette construction utilise les valeurs pour certifier l'attribution hors ligne, pas pour exécuter les politiques. Elle ne démontre ni l'absence de table d'attribution ni la généralisation des certificats à des états absents. Une garantie en ligne exige une classe exhaustivement certifiée ou un garde démontré.

## Corpus, vocabulaire et contrôle

Même corpus 29 218 états, même générateur complet, mêmes règles de coupure h4 (terminal ±1, nonterminal 0), partition S₀ case blanche et côté/rangée des deux pions noirs. Sur les mouvements calmes vers la gauche/droite on définit avant les scores quatre familles de règles :

- choisir toujours gauche ou droite ;

- F₆, distance Manhattan minimum plafonnée à six depuis chaque destination, choisir minimum ou maximum, départager à gauche ou à droite ;

- F₀, aller vers ou éviter le camp du pion noir le plus proche horizontalement ; en cas d'égalité, de même colonne ou d'indétermination, choisir gauche/droite ;

- F₅, éviter la capture immédiate adverse, départager gauche/droite ; ou départager par F₆ min/max avec les mêmes conventions. Seize règles au total.

En calculant l'intersection des politiques optimales pour chaque classe, aucune classe n'a H(C) vide ; 74 masques distincts. Énumération exhaustive des 2^16−1 portefeuilles non vides : 10 portefeuilles minimaux de taille trois, aucun de taille deux. Avec apprentissage sur w mod 3≠0 (20 340 états/4 891 classes), les mêmes dix optima sont obtenus ; sur contrôle w mod 3=0 (8 878 états/2 289 classes), les trois règles sélectionnées par le plus petit masque entier couvrent chaque classe en existence. Politique P0 = distance maximale, égalité gauche, P1 = éviter la capture immédiate, égalité gauche, P2 = éviter la capture immédiate, égalité droite (masque 8260). Ceci ne signifie pas que l'attribution aux classes de test est connue.

Sélecteur appris seulement sur la base de 4 891 classes de train : tests de seuils sur dix caractéristiques calculables de S₀ (ligne/colonne du Blanc, distance latérale au bord, deux écarts de rangée noire et côtés relatifs, écart des rangées noires, nombres à gauche et en avant). À chaque nœud, minimiser la somme des erreurs décisionnelles des feuilles par l'un des tests binaires possibles ; arrêter si aucun progrès immédiat ou limite de profondeur. Évaluer les profondeurs 0..6 sans retoucher leur apprentissage sur le contrôle.

- Profondeur 0 (P0 seul) : 367/20 340 erreurs train, 154/8 878 test.

- Profondeur 1 : 271 train, 100 test ; 2 : 183 train, 85 test.

- Profondeur 3 : 111 train, 44 test. La règle testée n'utilise que la colonne blanche c numérotée de 0 à 9 : c≤1 → P2 ; c>7 → P1 ; c>6 → P2 ; sinon P0. Très légère, mais 43 classes de test restent incompatibles avec la politique choisie.

- Profondeurs 4, 5, 6 : respectivement 101 / 90 / 85 erreurs train et 40 / 34 / 34 test. La dernière ajoute trois caractéristiques et ne garantit toujours pas les décisions.

**Falsification en profondeur :** portefeuille et sélecteur de profondeur 3 gelés de h4, rejoués à h6 (pas de réapprentissage). Cinq classes complètes / 18 états n'ont aucune des trois politiques communes ; dans le contrôle disjoint trois classes / 10 états. Exemple W33, N{1,4} contre N{2,5} ; F₅=00 et F₆=(6,6) identiques, q_h6=(0,−1) contre (−1,0). Les deux intermédiaires N{1,5}, N{2,4} sont respectivement (0,0) et (−1,−1). P0 seul est erroné 886 fois sur le corpus complet et 334 fois sur le contrôle ; le sélecteur réduit à 826 et 271, mais demeure non certifié. Aucun WDL à horizon infini n'est inféré.

**Implication Jass :** le choix de trois politiques réduit le coût de stockage des stratégies (deux bits par identifiant possible, clés et coût de lookup exclus). Le sélecteur par colonne est potentiellement un ordre de coups pour petits sous-problèmes, pas une règle d'élagage. La faible erreur h4 n'est pas même une preuve de gain de nœuds. Prochaine question : enrichir par une variable qui distingue les deux adversaires de l'exemple (distance non plafonnée/ordre relatif des lignes et colonnes), mais figer la famille avant de tester et conserver une sortie de repli ; préférer règles certifiées sur classes exhaustives.

## Programme reproductible

Reprendre la construction de rows/q4 de la section 21h jusqu'avant function dist. Les seize politiques sont énumérées avec le code suivant ; pour h6 remplacer l'appel de value à horizon 3 par horizon 5 et ne pas réapprendre.

```javascript
function good(r){return r.q4[0]>r.q4[1]?1:r.q4[1]>r.q4[0]?2:3}
function buck(rows,k){let m=new Map();for(let r of rows){let a=k(r);if(!m.has(a))m.set(a,[]);m.get(a).push(r)}return m}
const P=[];function add(n,f){P.push({n,f})}
add('gauche',r=>1);add('droite',r=>2);
function compare(a,b,far,tie){return a===b?tie:(a>b)===far?1:2}
function d6(r){return r.f[6].split(',').map(Number)}
function side(r){return r.f[0].split(',').map(Number)}
for(let tie of [1,2]){
 for(let far of [true,false]){
  add('distance '+(far?'max':'min')+' '+tie,r=>compare(...d6(r),far,tie));
  add('côté proche '+(far?'éviter':'vers')+' '+tie,r=>{let s=side(r);return s.length===1&&s[0]!==0?(s[0]<0?(far?2:1):(far?1:2)):tie});
 }
 add('prise immédiate éviter '+tie,r=>compare(...r.f[5].split('').map(Number),false,tie));
 for(let d of [true,false])add('prise puis distance '+(d?'max':'min')+' '+tie,r=>{let a=r.f[5].split('').map(Number);return a[0]!==a[1]?compare(...a,false,tie):compare(...d6(r),d,tie)});
}
function cover(R){let M=buck(R,r=>r.sig),E=new Set(),bad=0;for(let rs of M.values()){
 let g=rs.reduce((m,r)=>m&P.reduce((z,p,i)=>z|((p.f(r)&good(r))?1<<i:0),0),(1<<P.length)-1);
 if(g)E.add(g);else bad++;
 }let best=[],n=Infinity;for(let m=1;m<(1<<P.length);m++){let k=m.toString(2).replace(/0/g,'').length;if(k>n)continue;if([...E].every(e=>m&e)){if(k<n)best=[];n=k;best.push(m)}}return {classes:M.size,bad,edges:E.size,n,best}}
console.log(cover(rows),cover(rows.filter(r=>r.w%3!==0)),cover(rows.filter(r=>r.w%3===0)));
const T=[P[2].f,P[6].f,P[13].f];
function select(r){let c=G[r.w][1];return c<=1?2:c>7?1:c>6?2:0}
function report(R){let C=buck(R,r=>r.sig),bad=0,bs=0;for(let a of C.values())if(!T.some(f=>a.every(r=>f(r)&good(r)))){bad++;bs+=a.length}return {n:R.length,bad,bs,fixed:R.filter(r=>!(T[0](r)&good(r))).length,sel:R.filter(r=>!(T[select(r)](r)&good(r))).length}}
console.log(report(rows),report(rows.filter(r=>r.w%3===0)));
```

Pour reproduire les profondeurs d'arbre 0..6, remplacer select par apprentissage récursif décrit plus haut : construire une liste des classes avec leurs trois nombres d'erreurs, essayer tous les seuils observés (sauf le maximum) pour chaque caractéristique dans l'ordre donné, garder le premier seuil ayant la plus petite somme stricte des erreurs enfant (les feuilles choisissent le premier minimiseur d'erreur). Répéter jusqu'à la profondeur souhaitée ou absence de progrès.
