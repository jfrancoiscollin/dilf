# Journal expérimental MTDP — 23–24 décembre 2026

Compilation des notes scientifiques de la session ; résultats historiques, non déployés et à interpréter sous les hypothèses indiquées. Les résultats isolés ou négatifs sont conservés. Les références aux opérations de connexion et aux chemins de stockage privé sont omises.

# 23 décembre 2026, 21h53 — Le plafond de distance et l'apparition de dames

**Résultat :** une distance plafonnée à huit au lieu de six réduit de cinq à deux les classes incompatibles à h6. Les deux classes restantes impliquent la promotion noire ; les deux divergences disparaissent si l'on supprime hypothétiquement cette promotion. Une garde géométrique simple écarte les promotions assez précoces pour modifier les résultats à h6 dans ce matériel. Sous cette garde, trois politiques couvrent toutes les 4 381 classes (17 734 états) au sens d'une attribution certifiée hors ligne, pas d'un sélecteur universel.

## Sensibilité du plafond

Même corpus, trois règles P0, P1 et P2 et sélecteur de colonne gelés de 21h49. On ne modifie que le plafond c de la distance minimum Manhattan des destinations (P0), en préfixant c∈{4,6,8,10,12,20}. La valeur 20 ne plafonne aucune distance sur le damier 10×10. Pour chaque horizon et chaque c, sur les mêmes partitions disjointes par case blanche, comptabiliser les classes dont aucune des trois politiques n'est commune, puis erreurs du sélecteur. Sélection sur train : minimiser classes incompatibles, erreurs du sélecteur, puis plafond.

- h4 : classes incompatibles sur corpus complet 6 / 0 / 0 / 0 / 0 / 0 pour c=4,6,8,10,12,20 ; erreurs du sélecteur 454 / 155 / 154 / 156 / 156 / 156. Sélection train c=6, 44 erreurs de contrôle.

- h6 : classes incompatibles 6 / 5 / 2 / 2 / 2 / 2 ; erreurs du sélecteur 1 384 / 826 / 698 / 700 / 700 / 700. Sélection train c=8 (zéro classe incompatible train, 476 erreurs du sélecteur) mais deux classes incompatibles et 222 erreurs sur les 8 878 états de contrôle. Les seuils de c≥8 ne résolvent pas ces deux classes.

- Exemple W33,N1+N4 ou N2+N5 : les distances des deux destinations sont indifférenciées par c=6. À c=8, elles distinguent les deux préférences. C'est l'un des échecs du plafond 6, mais pas de tous.

Relancer la construction rows/q4 de 21h avec q6 à horizon 5 pour les enfants ; calculer d_L,d_R non plafonnés depuis les destinations (r_W−1,c_W−1) et (r_W−1,c_W+1). Dans le portefeuille de 21h49 remplacer P0 par d_L plafonnée ≥ d_R plafonnée ? gauche : droite. Pour chaque c et horizon, compter l'intersection des trois politiques dans chaque S₀ ; sélectionner sans consulter les scores de contrôle.

## Les deux exceptions résiduelles et le rôle de la promotion

À c≥8, classe W33 et rangées noires 0 et 8 toutes deux dans l'aile gauche : q_h6(W33;N1,N41)=(0,−1), q_h6(W33;N2,N42)=(−1,0). Distances minimum exactes (6,8) et (4,6), toutes deux orientant la politique maximale à droite ; prise immédiate après un pas : 00. Les deux états intermédiaires N1,N42 et N2,N41 ont (0,0) et (−1,−1).

Deuxième classe W39, rangée noire 8, côtés opposés : N41,N45 donne (−1,0), N42,N45 donne (0,−1). Distances (6,4) et (4,4). Tous ces états ont h2/h4=(0,0).

Le contrôle exploratoire de dix politiques additionnelles fixées après constat des témoins, maximisant distance minimum avant (avec repli sur tous), arrière, somme, maximum, distance horizontale arrière, départage gauche/droite, ne résout pas la première classe. Une politique de distance maximum à l'adversaire le plus éloigné, départage gauche, résout la seconde mais pas la première. Il ne faut donc pas conclure qu'une simple distance plus précise suffit.

**Explication par variantes minimax exactes :**

- W33, N1+N41 après 33-29 : 41-46 (promotion), 29-24, 46-14 (dame), 24-20, 14x25, capture du dernier Blanc.

- W33,N2+N42 après 33-28 : 2-8, 28-23, 8-13, 23-19, 13x24 (capture du dernier Blanc, pas de promotion).

- W39,N41+N45 après 39-33 : 41-46 (promotion), 33-29, 46-19, 29-24, 19x30.

- W39,N42+N45 après 39-34 : 42-48 (promotion), 34-30, 48x25.

Contre-épreuve causale algorithmique (règles volontairement modifiées, pas du jeu FMJD) : interdire uniquement la transformation du pion noir en dame dans play, vider le cache et recalculer. Les q6 deviennent (0,0) pour W33,N1+N41 et (−1,0) pour W33,N2+N42 ; et (1,1) pour chacun des deux W39. Les divergences collectives disparaissent. Les anciennes paires W33,N1+N4 vs N2+N5 restent opposées, sans promotion. On sépare donc l'effet de la portée de la distance et l'effet de la nouvelle mobilité d'une dame.

## Lemme de garde de promotion sur horizon pair

Soit Blanc au trait avec une seule pièce (pion ou dame), Noir composé uniquement de pions, horizon pair 2k demi-coups, évaluation terminal ±1 et coupure non terminale 0, sans historique supplémentaire influençant la règle de nulle. Notons r_N la rangée maximale initiale des pions noirs (0 à 9). Si r_N≤9−k, aucune promotion noire ne peut modifier la valeur minimax à cet horizon.

Preuve : sur tout préfixe non terminal chaque coup noir est calme, puisque toute capture noire enlève l'unique pièce blanche et termine immédiatement la partie. Un coup noir calme de pion avance exactement d'une rangée. Au plus k−1 coups noirs avant le dernier coup noir de l'horizon, donc rangée ≤r_N+k−1≤8 : aucune promotion précoce. Au dernier coup noir, une promotion éventuelle ne modifie ni la présence ni les cases des pièces, et le fait que Blanc ait un coup légal est indépendant du type des pièces adverses (la capture internationale majoritaire compte les pièces, pas leur type). Le gain/perte terminal ou la coupure 0 est donc identique. Par induction sur l'arbre, ignorer cette promotion tardive conserve les valeurs. La formulation ne vaut pas pour une évaluation statique dépendante des dames, plusieurs pièces blanches, des dames noires initiales, ou des règles d'historique différentes.

À k=3 (h6), garde r_N≤6 : 17 734 états/4 381 classes sur 29 218/7 180 ; train 12 406/3 011 et contrôle 5 328/1 370. Comme les deux classes incompatibles de c=8 contiennent une rangée noire 8, toutes les classes sous cette garde admettent une des trois politiques communes. C'est une preuve de l'absence de promotion influente et une vérification exhaustive de la couverture, **pas** une preuve de la sélection score-blind ni un gain de recherche Jass. La garde serait peu coûteuse avec une intersection de bitboard ; réserver les classes à promotion précoce à un traitement spécifique. Prochaine direction : une signature des cases de promotion atteignables et des diagonales de sortie, testée avant consultation des valeurs.

## Reproduction du contrôle directionnel

Dans le générateur de 21h ne calculer que q6 pour les enfants (horizon 5), conserver r.f et ajouter :

```javascript
function good(r){let v=r.q6;return v[0]>v[1]?1:v[1]>v[0]?2:3}
function buck(rows,k){let m=new Map();for(let r of rows){let a=k(r);if(!m.has(a))m.set(a,[]);m.get(a).push(r)}return m}
function cmp(a,b,far,tie){return a===b?tie:(a>b)===far?1:2}
function features(r){let [wr,wc]=G[r.w],rr=wr-1;let enemies=[r.x,r.y].map(n=>G[n]);return [wc-1,wc+1].map(c=>{
 let ds=enemies.map(([ar,ac])=>({ar,d:Math.abs(ar-rr)+Math.abs(ac-c),h:Math.abs(ac-c)})),all=ds.map(z=>z.d),front=ds.filter(z=>z.ar<=rr),rear=ds.filter(z=>z.ar>rr);
 return [Math.min(...all),Math.min(...(front.length?front:ds).map(z=>z.d)),Math.min(...(rear.length?rear:ds).map(z=>z.d)),all.reduce((a,b)=>a+b,0),Math.max(...all),Math.min(...(rear.length?rear:ds).map(z=>z.h))]})}
for(let r of rows)r.fx=features(r);
const names2=['all min','front min','rear min','sum','max','rear horizontal'];
const P=[{n:'distance max cap8',f:r=>cmp(Math.min(8,r.fx[0][0]),Math.min(8,r.fx[1][0]),true,1)},{n:'capture gauche',f:r=>cmp(...r.f[5].split('').map(Number),false,1)},{n:'capture droite',f:r=>cmp(...r.f[5].split('').map(Number),false,2)}];
for(let j=1;j<names2.length;j++)for(let tie of [1,2])P.push({n:names2[j]+' max '+tie,f:r=>cmp(r.fx[0][j],r.fx[1][j],true,tie)});
function analyze(rs){let cls=buck(rs,r=>r.sig),bad=[],masks=new Set();for(let [s,a] of cls){let m=0;for(let i=0;i<P.length;i++)if(a.every(r=>P[i].f(r)&good(r)))m|=1<<i;masks.add(m);if(!(m&7))bad.push({s,m,possible:P.filter((_,i)=>m>>i&1).map(x=>x.n)})}
 let hits=[];for(let m=0;m<1<<(P.length-3);m++){let k=(m<<3)|7;if([...masks].every(e=>e&k))hits.push({n:m.toString(2).replace(/0/g,'').length,add:P.filter((_,i)=>i>=3&&(k>>i&1)).map(x=>x.n)})}hits.sort((a,b)=>a.n-b.n);
 return {n:rs.length,badOriginal:bad,uncoveredNew:[...masks].includes(0),best:hits.filter(a=>a.n===hits[0]?.n).slice(0,20)}
}
console.log({train:analyze(rows.filter(r=>r.w%3!==0)),test:analyze(rows.filter(r=>r.w%3===0)),all:analyze(rows)});
```

Pour la garde, filtrer rows avec Math.max(G[r.x][0],G[r.y][0])<=6 et compter les valeurs distinctes de r.sig. Pour les témoins, tirer une variante qui conserve value à chaque demi-coup ; vérifier le terminal par absence de mouvements légaux. Dans la contre-épreuve seule, remplacer play par la version qui conserve −1 lorsque l'ancien pion noir −1 aurait été promu à −2, et réinitialiser memo.

# 23 décembre 2026, 21h56 — Frontière de promotion et transfert à quatre pièces

**Nouveau résultat :** un masque de cinq bits représentant les cases de promotion noire accessibles en un coup résout les deux exceptions restantes du portefeuille à h6. Trois politiques couvrent désormais en existence 8 807 classes sur 29 218 états à trois pions (69,86 % de classes en moins que le nombre d'états). Transfert du même masque et des mêmes politiques sans réapprentissage vers 3 850 positions à quatre pions : trois classes incompatibles deviennent une (76 états → 6). Le résidu implique la promotion et l'interaction de deux dames, puis une rafle. Il n'y a pas de sélection universelle certifiée pour autant.

## Théorème de la frontière de promotion

Coordonnées FMJD (r,c) dans 0..9, seules cases sombres. Pour un pion noir initial en (r,c), distance verticale d=9−r. Sur damier vide à l'exception de ce pion, il existe une suite de d déplacements calmes qui le promeut en colonne e si et seulement si 0≤e≤9, |e−c|≤d et d−|e−c| est pair. Nécessité : chaque pas augmente r de 1 et modifie c de ±1. Suffisance : atteindre la colonne e par |e−c| pas dans la bonne direction ; allonger de d−|e−c| pas, par paires d'allers-retours entre deux colonnes adjacentes, sans franchir le bord. La rangée augmente à chaque pas ; le déplacement n'est pas un retour en arrière sur le damier. Chaque case intermédiaire est sombre. Appliquer le changement de couleur et r↦9−r pour un pion blanc.

L'union des cases finales e pour les pions à d≤k−1 donne un masque de promotion possible avant le dernier coup noir de l'horizon 2k. Dans une partie où Noir affronte une unique pièce blanche, toute capture noire termine la partie ; sur les préfixes non terminaux avant promotion, tous ses pas sont calmes. Les obstacles et coups adverses peuvent empêcher des trajectoires, mais ne peuvent pas créer une destination hors de ce masque. C'est donc une surapproximation sûre, et non une prédiction exacte des promotions du jeu. Si elle est vide, le lemme de garde précédent s'applique. Les cinq bits de la dernière rangée permettent une table des masques par case d'origine. Vérification indépendante par génération ligne par ligne pour les 45 cases de pion noir et les neuf limites de coups : 405/405 résultats identiques.

## Application au portefeuille h6

Corpus et politiques précédents inchangés : F₆ distance max plafonnée à huit, égalité gauche, et les deux politiques d'évitement de capture immédiate. Comparer les refinements de S₀ par plusieurs variables fixées avant consultation des scores h6 : cardinalité du masque (≤2 coups), masque exact d'un coup M₁, masque exact à ≤2 M₂, signe relatif des destinations, distance horizontale minimum à chaque destination blanche, distance minimum aux diagonales depuis ces destinations, couple M₁:M₂. Résultat (classes / classes incompatibles / états associés) :

- S₀ seule : 7 180 / 2 / 6.

- Cardinalité M₂ : 8 621 / 2 / 6.

- M₁ (candidat privilégié avant le calcul) : 8 807 / 0 / 0.

- M₂ : 10 290 / 0 / 0.

- Signe relatif : 8 128 / 2 / 6.

- Distance horizontale : 9 904 / 0 / 0.

- Distance diagonale : 9 192 / 0 / 0.

- Couple M₁:M₂ : 10 442 / 0 / 0.

Sur l'échantillon d'origine disjoint en case blanche, M₁ donne 6 026 classes train et 2 781 contrôle, sans incompatibilité. Il encode bien l'information perdue dans les deux témoins. Par exemple, N41 → promotion en 46/47, masque 3 ; N42 → en 47/48, masque 6. Même cardinalité, même côté relatif, diagonales différentes. Le résultat est exploratoire sur ce corpus déjà inspecté ; ne pas présenter cette partition comme un nouveau jeu de validation vierge. Le contrôle de transfert ci-dessous constitue un test sur un nouveau matériel.

## Transfert gelé : un pion blanc et trois pions noirs

Même générateur légal, mêmes valeurs h4/h6 (terminal ±1, coupure non terminale 0), aucun réapprentissage ni changement du seuil 8. Six cases blanches fixées {12,18,23,27,34,39}, huit triplets de rangées noires {0,2,8},{0,6,8},{1,4,8},{2,5,7},{0,7,8},{3,6,8},{1,1,8},{7,8,8}. Énumérer toutes les combinaisons de cases de ces rangées, dédupliquer et conserver racines à deux coups calmes. 3 850 états, 930 239 entrées de cache minimax tous horizons confondus. Extension naturelle de S₀ = case blanche + lignes/côtés des trois pions noirs triés.

- h4 : 575 classes initiales et 1 027 après ajout de M₁ ; zéro incompatible dans les deux cas.

- h6 : 575 classes / 3 incompatibles / 76 états ; après M₁, 1 027 classes / 1 incompatible / 6 états.

- La classe résiduelle W12, lignes noires 3 côté droit, 6 côté droit, 8 même colonne : N{19,33,42} donne (−1,0) ; N{20,34,42} donne (0,−1). Même M₁=6, F₅=00, même politique F₆ choisie à gauche. Ce sont des positions de **promotion des deux camps** et de rafles. PV de perte pour 12-7 dans le premier témoin : 42-47 (dame), 7-2 (dame), 33-38, 2x24x42 (prises 19 et 38), 47x38 (prise du dernier Blanc). Pour 12-8 dans le second : 42-48 (dame), 8-3 (dame), 34-39, 3x25x43 (prises 20 et 39), 48x39 (prise du dernier Blanc). Dans la contre-épreuve hypothétique désactivant la promotion noire, les deux vecteurs deviennent (0,0). Ce n'est pas une règle FMJD alternative : le contrôle sert exclusivement à isoler le mécanisme causal.

**Implication :** le masque de promotion immédiate est un candidat calculable par bitboard sans exploration, mais il n'assure pas à lui seul l'équivalence. Le résidu suggère précisément une signature d'interaction des futures dames avec les pions capturables et les cases de fin de rafle. Le panneau de politiques reste prévu pour l'ordre des coups ; aucune branche élaguée sans preuve.

## Reproduction du test à trois pions

Conserver le générateur et les lignes de construction rows de la section 21h, supprimer les calculs q2/q4 et ajouter :

```javascript
function maskFor(n,limit){let [r,c]=G[n],d=9-r;if(d<1||d>limit)return 0;let m=0;for(let q=46;q<=50;q++){let e=G[q][1];if(Math.abs(e-c)<=d&&(d-Math.abs(e-c))%2===0)m|=1<<(q-46)}return m}
function slow(n,lim){let [r,c]=G[n],d=9-r;if(d<1||d>lim)return 0;let cells=new Set([c]);for(let z=0;z<d;z++){let out=new Set();for(let x of cells)for(let y of [x-1,x+1])if(y>=0&&y<10)out.add(y);cells=out}let m=0;for(let q=46;q<=50;q++)if(cells.has(G[q][1]))m|=1<<(q-46);return m}
let checks=0;for(let n=1;n<=45;n++)for(let lim=1;lim<=9;lim++){if(maskFor(n,lim)!==slow(n,lim))throw Error('mask parity');checks++}
function pc(x){let n=0;while(x){n+=x&1;x>>=1}return n}
function feature(r,lim){let [wr,wc]=G[r.w],m1=maskFor(r.x,1)|maskFor(r.y,1),m2=maskFor(r.x,lim)|maskFor(r.y,lim),a=[];for(let j=0;j<5;j++)if(m2>>j&1)a.push(G[46+j][1]);let sign=0;for(let c of a)sign|=c<wc?1:c>wc?4:2;
let near=[wc-1,wc+1].map(c=>a.length?Math.min(...a.map(e=>Math.abs(e-c))):99);
let diag=[wc-1,wc+1].map(c=>a.length?Math.min(...a.map(e=>Math.abs(Math.abs(e-c)-(10-wr)))):99);
return [pc(m2),m1,m2,sign,near.join(','),diag.join(','),m1+':'+m2]}
for(let r of rows){let [wr,wc]=G[r.w];r.d=[wc-1,wc+1].map(c=>Math.min(...[r.x,r.y].map(n=>Math.abs(G[n][0]-(wr-1))+Math.abs(G[n][1]-c))));
 r.pf=feature(r,2);r.q6=r.succ.map(b=>value(b,-1,5));delete r.succ}
function good(r){let v=r.q6;return v[0]>v[1]?1:v[1]>v[0]?2:3}
function maskPolicy(r){let [a,b]=r.f[5].split('').map(Number);let p=[Math.min(8,r.d[0])>=Math.min(8,r.d[1])?1:2,a<=b?1:2,a<b?1:2];return p.reduce((m,x,i)=>m|((x&good(r))?1<<i:0),0)}
function test(rs,j){let m=new Map();for(let r of rs){let k=r.sig+(j<0?'':'|'+r.pf[j]),z=m.get(k)||{mask:7,n:0,states:[]};z.mask&=maskPolicy(r);z.n++;z.states.push([r.w,r.x,r.y,r.q6,r.pf]);m.set(k,z)}let d=[...m.entries()].filter(x=>!x[1].mask);return {classes:m.size,bad:d.length,states:d.reduce((s,x)=>s+x[1].n,0),example:d[0]}}
let train=rows.filter(r=>r.w%3!==0),testRows=rows.filter(r=>r.w%3===0),out=[];
for(let j=-1;j<7;j++)out.push({j,train:test(train,j),test:test(testRows,j),all:test(rows,j)});
console.log({n:rows.length,checks,memo:memo.size,out})
```

## Reproduction du transfert à quatre pions

Conserver le générateur gen/play/key/value de la section 21h, jusqu'avant const names ; ajouter :

```javascript
function maskFor(n,limit){let [r,c]=G[n],d=9-r;if(d<1||d>limit)return 0;let m=0;for(let q=46;q<=50;q++){let e=G[q][1];if(Math.abs(e-c)<=d&&(d-Math.abs(e-c))%2===0)m|=1<<(q-46)}return m}
const rows=[],triples=[[0,2,8],[0,6,8],[1,4,8],[2,5,7],[0,7,8],[3,6,8],[1,1,8],[7,8,8]],white=[12,18,23,27,34,39];
let seen=new Set;for(let w of white)for(let [i,j,k] of triples)for(let x=i*5+1;x<=i*5+5;x++)for(let y=j*5+1;y<=j*5+5;y++)for(let z=k*5+1;z<=k*5+5;z++){let N=[x,y,z].sort((a,b)=>a-b),key=w+'|'+N.join(',');if(N.includes(w)||new Set(N).size!==3||seen.has(key))continue;seen.add(key);let a=Array(51).fill(0);a[w]=1;for(let n of N)a[n]=-1;let ms=gen(a,1);if(ms.length!==2||ms.some(m=>m.dead.length))continue;ms.sort((a,b)=>G[a.z][1]-G[b.z][1]);let sig=[w,...N.map(n=>G[n][0]+':'+Math.sign(G[n][1]-G[w][1])).sort()].join('|'),succ=ms.map(m=>play(a,m)),d=ms.map(m=>Math.min(8,...N.map(n=>Math.abs(G[n][0]-G[m.z][0])+Math.abs(G[n][1]-G[m.z][1])))),cap=succ.map(b=>+gen(b,-1).some(m=>m.dead.length)),mask=N.reduce((a,n)=>a|maskFor(n,1),0);
 let pol=[d[0]>=d[1]?1:2,cap[0]<=cap[1]?1:2,cap[0]<cap[1]?1:2];rows.push({w,N,sig,mask,pol,succ})
}
for(let r of rows){r.q4=r.succ.map(b=>value(b,-1,3));r.q6=r.succ.map(b=>value(b,-1,5));delete r.succ}
function good(r,q){let v=r[q];return v[0]>v[1]?1:v[1]>v[0]?2:3}
function report(q,withMask){let m=new Map();for(let r of rows){let k=r.sig+(withMask?'|'+r.mask:''),z=m.get(k)||{mask:7,n:0,states:[]};let v=r.pol.reduce((a,p,i)=>a|((p&good(r,q))?1<<i:0),0);z.mask&=v;z.n++;z.states.push([r.w,r.N,r[q],r.mask,r.pol]);m.set(k,z)}let d=[...m.entries()].filter(x=>!x[1].mask);return {classes:m.size,bad:d.length,states:d.reduce((s,x)=>s+x[1].n,0),example:d[0]}}
console.log({roots:rows.length,memo:memo.size,full4:report('q4',false),mask4:report('q4',true),full6:report('q6',false),mask6:report('q6',true)});
```

# 23 décembre 2026, 22h01 — Certificat géométrique de piège en fin de rafle

**Résultat :** avec une seule pièce blanche, une capture noire terminale se détecte sans générer les coups noirs : quatre sondes diagonales suffisent. Sur 8 000 états inédits (pions et dames, jusqu'à cinq adversaires), 32 007 enfants vérifiés, zéro divergence avec le générateur. Le certificat reconnaît 667 des 698 pertes h2 non terminales dès la vérification des cases finales. Un contrôle de recherche exacte indépendant sur 6 000 états réduit de 3,89 % les appels au générateur complet, sans changement de valeurs. Il reste à mesurer les coûts en C++ réel ; ce n'est pas le gain temporel du moteur Jass.

## Lemme exact de la capture unique

Soit w l'unique pièce blanche sur un damier FMJD au trait noir. Pour chacune des quatre directions diagonales d, notons b le premier occupant sur le rayon issu de w dans la direction d, et z la première case dans la direction opposée (−d). Noir peut capturer le dernier Blanc si et seulement si, pour au moins une direction,

- z est une case légale et vide ;

- b existe et est noir ;

- b est une dame, ou b est un pion adjacent à w.

Preuve : tout coup noir capturant le seul Blanc a nécessairement une trajectoire d'arrivée sur une case située au-delà de w. Une dame doit suivre une diagonale sans obstacle entre sa case de départ et w ; un pion doit être adjacent et peut capturer dans les quatre directions. La première case au-delà doit être libre (sinon aucune case d'atterrissage n'est légale). Réciproquement, les conditions produisent une capture légale jusqu'à z. Le premier occupant suffit, car une pièce plus éloignée est bloquée ; avec une seule cible blanche, une capture a toujours exactement une prise et satisfait la majorité. Elle termine immédiatement la partie. Le type de w est indifférent, sauf que les coups blancs précédant l'état en dépendent.

Corollaire : à un nœud où Blanc est au trait avec une seule pièce et au moins un mouvement, si chaque successeur d'un coup blanc légal complet satisfait le test, le minimax à deux demi-coups vaut −1 pour Blanc (terminal ±1, nonterminal 0). Il peut y avoir des pertes supplémentaires par immobilisation sans capture, donc la réciproque ne vaut pas pour le certificat de nœud. En revanche le test est une équivalence exacte de l'existence de la capture noire au nœud enfant.

**Point important sur les fins de rafle :** le rayon est évalué sur l'occupation après le trajet complet, en retirant toutes les pièces effectivement capturées. Deux rafles arrivant à la même case mais retirant des ensembles distincts ne sont pas nécessairement équivalentes. C'est l'ensemble (arrivée, occupation résiduelle, type de la pièce et trait) qui permet la vérification, pas l'arrivée seule. Pour Jass, rayons précalculés, intersection avec le bitboard d'occupation et recherche du premier bit selon l'orientation donnent une implémentation sans générateur de coups. Le résultat suppose une seule pièce cible ; avec plusieurs cibles la majorité peut interdire une capture et celle-ci ne serait pas terminale.

## Validation indépendante

Deux cohortes de 4 000 états chacune, seeds xorshift32 58309 et 90173, toutes racines distinctes. Un Blanc aléatoire pion ou dame, 1..5 Noirs aléatoires pions ou dames, pas de pion sur sa rangée de promotion. Générateur FMJD complet avec majorité. Pas de sélection sur les résultats. Sur chaque racine comparer le minimax h2 exact à un calcul spécialisé qui teste le rayon dans chaque enfant, recherche les coups noirs seulement en l'absence de capture terminale, et tient compte des immobilisations. Contrôler chaque rayon également contre le générateur même si le calcul spécialisé peut faire un arrêt anticipé.

- Cohorte 1 : 15 928 enfants dont 3 151 captures géométriquement détectées, zéro divergence ; 342 pertes h2, quatre terminaux, 323 certifiées par toutes les réponses capturables, 15 pertes par immobilisation non reconnues par ce certificat.

- Cohorte 2 : 16 079 enfants dont 3 266 captures détectées, zéro divergence ; 365 pertes h2, cinq terminaux, 344 certifiées, 16 autres pertes.

- 6 417 / 32 007 enfants (20,05 %) avec capture détectable directement ; 667/698 pertes h2 non terminales certifiées (95,56 %). Sur 1 959 racines avec rafle blanche obligatoire, 126 pièges certifiés. 45 des pièges ont une dame blanche. Zéro divergence de valeur h2 sur les 8 000 racines.

- Témoins de la section 21h56 : W dame 2, N pions 19 et 38 + dame 47. Unique rafle 2x24x42, rayon vers 47 et case 38 disponible ; certificat −1. W dame 3, N pions 20 et 39 + dame 48 : unique rafle 3x25x43, rayon vers 48 et case 39 disponible ; certificat −1.

## Mesure réelle des appels dans le minimax de référence (JavaScript)

Deux nouvelles cohortes de 3 000 racines (seeds 63179, 23747). Modifier uniquement le minimax exact au nœud Noir avec h=1 : si le rayon est positif, écrire −1 dans la même table de transpositions puis revenir directement ; sinon le code originel s'exécute. Même générateur, ordre, coupures, memo initialement vide. 6 000 valeurs exactes concordantes. Comptes :

- 121 594 → 116 887 appels au générateur, 11 559 tests de rayon, 2 426 positifs.

- 117 792 → 113 182 appels au générateur, 11 233 tests de rayon, 2 383 positifs.

- Ensemble : 239 386 → 230 069 appels (9 317 évités, 3,89 %). La première implémentation naïve sans cache commun faisait *augmenter* les appels (121 594→126 445, 117 792→123 587) et n'est pas retenue. La mesure de temps JavaScript unique est 1 868→1 868 ms et 1 858→1 772 ms : pas de conclusion temporelle robuste. Tester l'implémentation bitboard sous garde une pièce, mesurer fréquence d'éligibilité en Jass et coût réel avant considération d'intégration ; une base de finales peut rendre ce chemin redondant.

## Reproduction du certificat

Conserver le générateur de la section 21h jusqu'avant const names ; ajouter :

```javascript
function ray(a){let w=a.findIndex(v=>v>0);if(w<0)return false;let [r,c]=G[w];for(let [dr,dc] of D){let z=id(r-dr,c-dc);if(!z||a[z])continue;let i=1,b=id(r+dr,c+dc);while(b&&!a[b]){i++;b=id(r+i*dr,c+i*dc)}if(b&&a[b]<0&&(i===1||a[b]===-2))return true}return false}
function h2exact(a){let ms=gen(a,1);if(!ms.length)return -1;let best=-1;for(let m of ms){let b=play(a,m),v=0;if(ray(b))v=-1;else{let ops=gen(b,-1);if(!ops.length)v=1;else if(ops.some(o=>!gen(play(b,o),1).length))v=-1}
best=Math.max(best,v);if(best===1)break}return best}
let global=new Set();
function test(seed,n){let next=()=>{seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return seed>>>0},roots=0,terminal=0,loss=0,cert=0,child=0,rayYes=0,rayMiss=0,wrong=0,queenSites=0,queenChildren=0,queenRay=0,captureRoot=0,captureTrap=0,blockedLoss=0,withKing=0,queenTrap=0;
while(roots<n){let a=Array(51).fill(0),w=1+next()%50,whiteKing=(next()%3===0)||w<=5;a[w]=whiteKing?2:1;
 let nb=1+next()%5;while(nb){let b=1+next()%50;if(a[b])continue;a[b]=(next()%3===0||b>=46)?-2:-1;nb--}
 let k=key(a,1,0);if(global.has(k))continue;global.add(k);roots++;if(whiteKing)queenSites++;if(a.includes(-2))withKing++;
 let ms=gen(a,1),v=value(a,1,2),z=h2exact(a);if(z!==v)wrong++;
 if(v===-1)loss++;if(!ms.length){terminal++;continue}
 let all=true,cap=ms[0].dead.length>0;if(cap)captureRoot++;
 for(let m of ms){let b=play(a,m),r=ray(b),g=gen(b,-1).some(o=>o.dead.length>0);child++;if(whiteKing)queenChildren++;if(r!==g)rayMiss++;if(r){rayYes++;if(whiteKing)queenRay++}all&&=r}
 if(all){cert++;if(whiteKing)queenTrap++;if(cap)captureTrap++;if(v!==-1)throw Error('false cert')}
 else if(v===-1)blockedLoss++;
}return {roots,withKing,queenSites,terminal,loss,cert,captureRoot,captureTrap,queenTrap,blockedLoss,child,rayYes,queenChildren,queenRay,rayMiss,wrong}
}
let out=[test(58309,4000),test(90173,4000)];
function shown(w,N,Q){let a=Array(51).fill(0);a[w]=2;for(let n of N)a[n]=-1;for(let q of Q)a[q]=-2;let ms=gen(a,1);return {w,N,Q,v:value(a,1,2),children:ms.map(m=>({path:m.path,dead:m.dead,ray:ray(play(a,m))}))}}
console.log({out,distinct:global.size,special:[shown(2,[19,38],[47]),shown(3,[20,39],[48])]});
```

## Reproduction du contrôle des appels

Même générateur jusqu'avant const names ; ajouter :

```javascript
function ray(a){let w=a.findIndex(v=>v>0);if(w<0)return false;let [r,c]=G[w];for(let [dr,dc] of D){let z=id(r-dr,c-dc);if(!z||a[z])continue;let i=1,b=id(r+dr,c+dc);while(b&&!a[b]){i++;b=id(r+i*dr,c+i*dc)}if(b&&a[b]<0&&(i===1||a[b]===-2))return true}return false}
function h2exact(a){let ms=gen(a,1);if(!ms.length)return -1;let best=-1;for(let m of ms){let b=play(a,m),v=0;if(ray(b))v=-1;else{let ops=gen(b,-1);if(!ops.length)v=1;else if(ops.some(o=>!gen(play(b,o),1).length))v=-1}
best=Math.max(best,v);if(best===1)break}return best}

let genCalls=0,rayCalls=0,raySucc=0;const g0=gen,r0=ray;gen=function(...args){genCalls++;return g0(...args)};ray=function(...args){rayCalls++;let v=r0(...args);raySucc+=v;return v};
function sample(seed,n){let next=()=>{seed^=seed<<13;seed^=seed>>>17;seed^=seed<<5;return seed>>>0},A=[],seen=new Set();while(A.length<n){let a=Array(51).fill(0),w=1+next()%50;a[w]=(next()%3===0||w<=5)?2:1;let nb=1+next()%5;while(nb){let b=1+next()%50;if(a[b])continue;a[b]=(next()%3===0||b>=46)?-2:-1;nb--}let k=key(a,1,0);if(seen.has(k))continue;seen.add(k);A.push(a)}return A}
function accelerated(a,t,h){let k=key(a,t,h),v=memo.get(k);if(v!==undefined)return v;if(t===-1&&h===1&&ray(a)){memo.set(k,-1);return -1}let ms=gen(a,t);if(!ms.length)v=-t;else if(!h)v=0;else{v=-t;for(let m of ms){let u=accelerated(play(a,m),-t,h-1);v=t===1?Math.max(v,u):Math.min(v,u);if(v===t)break}}memo.set(k,v);return v}
function test(A){let base=[],candidate=[],t0=Date.now();genCalls=0;memo=new Map();for(let a of A){base.push(value(a,1,2))}
 let b={genCalls,time:Date.now()-t0};genCalls=0;rayCalls=0;raySucc=0;t0=Date.now();memo=new Map();for(let a of A){candidate.push(accelerated(a,1,2))}
 let c={genCalls,rayCalls,raySucc,time:Date.now()-t0};return {n:A.length,b,c,mismatch:base.filter((v,i)=>v!==candidate[i]).length,baseDist:base.reduce((m,v)=>(m[v]=(m[v]||0)+1,m),{})}
}
console.log([test(sample(63179,3000)),test(sample(23747,3000))]);
```
