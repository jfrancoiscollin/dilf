# MTDP — score de qualité d'une partie et intérêt pédagogique

26 décembre 2026. À la demande de JF : une partie propre ou avec erreur bien exploitée doit être bien notée, une partie de gaffes réciproques moins bien. Proposition théorique, aucune calibration Elo ni sélection de corpus réalisée. Deux axes indépendants : Q qualité de jeu (évaluation de la production), I intérêt d'apprentissage (échantillonnage futur). Ne jamais jeter une partie entière uniquement parce que Q faible.

## 1. Référence et regret
À un état p_i, inclure trait, historique, rafles majoritaires complètes, terminalité. Fixer un évaluateur/chercheur de référence avant de comparer corpus, indépendant du producteur si possible (p. ex. Scan et Jass conservateur, deux budgets H468 ou 50k/200k). Pour toutes les actions candidates légales, valeurs Q_i(a) sur même horizon et point de vue du joueur au trait. Si les scores sont en centipions, calibrer sur train seulement une application monotone phase-dépendante vers score attendu [0,1] (W+0,5D) et geler la calibration. Tablebase exacte WDL si compatible et disponible. À défaut, proxy à horizon fini explicitement étiqueté, jamais prétendu WDL exact.
r_i=max_a Q_i(a)-Q_i(coup joué). Avec bornes certifiées L_a,U_a, r^-=[max L_a-U_coup]_+, r^+=[max U_a-L_coup]_+. Preuve : max L≤max Q≤max U et L_coup≤Q_coup≤U_coup. Une gaffe est certaine si r^-≥δ ; absence de gaffe certaine si r^+<δ ; sinon indéterminée. δ=.15 de score attendu est un seuil expérimental gelé, non vérité universelle ; paliers .03/.08/.15 peuvent être rapportés en analyse de sensibilité préfixée. Deux horizons concordants sont contrôle de stabilité empirique, pas bornes formelles. Coût de référence toujours compté. Une décision forcée (1 trajet légal complet) n'est pas une occasion d'évaluation de qualité ; conserver comme donnée potentielle de valeur.

## 2. Justesse D
Pour chaque camp c : D_c=1-mean_{i∈décisions évaluables du camp} min(1,r_i/δ). D=mean des D_c disponibles avec couverture. Équilibrer les deux camps, pas une simple somme qui donnerait plus de poids aux parties longues. Rapporter taux de gaffes, erreurs, quantiles de regret, nb décisions forcées et indéterminées, par phase. D dans [0,1]. Avec intervalles regret, mêmes transformations monotones donnent D^- via r^+, D^+ via r^-. Couverture minimale préfixée 80% des décisions non forcées et ≥10 décisions évaluables au total pour score comparatif principal ; sinon noter incomplet, inclure séparément les parties courtes/forcées. Les bornes de qualité ne portent que sur les décisions évaluées, pas sur les gaffes indéterminées.

## 3. Exploitation E
Pour chaque gaffe confirmée g de sévérité r_g≥δ, l'adversaire reçoit une occasion. Examiner ses 3 prochaines décisions non forcées évaluables, arrêter la fenêtre avant la prochaine gaffe du même auteur (éviter chevauchement de fenêtres pour même bénéficiaire). Une perte de l'occasion est pénalisée par les regrets du bénéficiaire : e_g=max(0,1-(somme des r_j dans la fenêtre)/r_g). Si aucune décision non forcée disponible, e est NA ; aucun mérite fictif pour un coup obligé. Si la référence change d'horizon, cette somme est un indice d'exploitation et non une égalité télescopique de valeurs. Séparer conversion terminale vraie (WDL) et maintien d'avantage sur score de référence ; ne pas assimiler résultat seul à bonne exploitation. Pour intervalles valides, e^-=[1-somme des r_j^+/r_g^-]_+, e^+=[1-somme des r_j^-/r_g^+]_+, par monotonie si r_g^-≥δ>0. E=moyenne pondérée par gravité des gaffes confirmées (poids fixes r_g^- pour intervalles, r_g si exact), indéterminée si aucun événement évaluable. Pour suivi empirique, distinguer fenêtres complètes vs courtes et taux de gaffes sans occasion réelle. Une contre-gaffe de regret ≥r_g épuise l'occasion, e=0 ; une série de contre-gaffes alterne faible E. Un adversaire qui convertit proprement conserve e proche de 1. Fenêtres tronquées artificiellement : pas de crédit plein sans décision évaluable.

## 4. Note Q (candidat, poids à tester)
Q=100*(.75 D+.25 E) si E évaluable, Q=100 D si aucune occasion évaluable, toujours avec D/E, gaffes, couverture et incertitude séparés. En cas d'intervalle, mêmes poids fixes bornent Q pour ensemble d'événements figé ; reporter séparément gaffes ambiguës. Ne pas comparer mécaniquement Q entre états à couverture différente. La formule est invariante sous échange des couleurs à référence symétrique, ne dépend pas du gagnant ni de la longueur brute. Elle distingue une gaffe correctement punie de gaffes réciproques sans supposer que la partie parfaite est forcément la plus pédagogique.

Test synthétique 40 décisions alternées avec regrets ordinaires .005 (score attendu), δ=.15, grosses gaffes .30 :
- propre D=.9666667, E NA, Q=96.6667
- une gaffe i10, adversaire propre 3 coups D=.9425, E=.95, Q=94.4375
- gaffe i10 puis contre-gaffe i11 D=.9183333, E=.475, Q=80.75
- 6 gaffes alternées i10–15 D=.8216667, E=.1583333, Q=65.5833
- gaffe i10 suivie uniquement d'actions forcées du bénéficiaire D=.9425, E NA, Q=94.25, exploitation non évaluée.
Contrôle indépendant 10 000 tirages de vecteurs d'actions et 10 000 fenêtres d'exploitation avec bornes aléatoires valides seed20261226, zéro violation (20 000 contrôles). Largeur max E .975589 : même bornes valides peuvent être trop lâches pour classer utilement. Les scénarios démontrent propriétés de la formule, pas pouvoir prédictif.

## 5. Intérêt pédagogique I, qualité d'un corpus
Évaluer distinctement nouveauté (fréquence canonique ou signatures définies score-blind, rareté par phase), surprise (désaccord évaluation/recherche/enseignant, stable à autre budget), utilité de conversion (positions de l'événement et de sa punition, regret mesurable), difficulté réelle, intégrité des labels. Normaliser des indicateurs par quantiles train et préfixer une règle (par exemple .4 rareté + .4 surprise + .2 occasion exploitée), neutraliser cas non évaluables et rapporter coverage. Les poids sont des hypothèses, ne pas optimiser sur test. Un jeu de mauvaise qualité peut fournir une bonne position et une défaite un signal précieux. Conserver données validées, aucun effacement.
Pour self-play, score distribution (médiane, quantiles, fraction Q≥90, Q<70 provisoires), D par camp/phase, E conditionnel, taux de gaffes/contre-gaffes, nouveauté, WDL naturel, coût nodes/game et par position, coverage. Comparer producteurs sur mêmes ouvertures et budgets appariés, inverser couleurs ; bootstrap par ouverture (pas par position), stratifier phase et longueur. Ni note ni filtrage ne remplace la force Elo indépendante.
 
## 6. Validation Jass pré-enregistrable
Phase exploratoire après fin V8 sans retuner son pipeline : sélectionner 100–200 parties par source (CURRICULUM, MTDP, ultérieure Scan/Scan), score-blind par groupe d'ouverture, samples indépendants de test. Reference sur états légaux traçables ; ne pas réutiliser 189 pivots Scan historiques comme confirmation, mais comme diagnostic. Geler δ, fenêtre3, .75/.25 avant scores. Vérifier accord entre budgets, adjudications, couverture et sensibilité; mesurer temps de labels et établir si Q distingue réellement bons/mauvais groupes d'après regret indépendant et performance. Observer si score stable par phase/longueur. Quand JF constate plateau de force (pas avant), comparer deux ensembles MI à volume/compute égaux : uniform vs 50% uniform partagé, 50% I sélectif ; score Q éventuellement utilisé comme covariable, pas seuil de suppression non validé. Évaluation sur holdout naturel, WDL, regret et Elo paire indépendante, intervalle bootstrap. Aucun nouveau calcul moteur en concurrence avec V8, aucune promotion.

## Code reproductible minimal (JavaScript, exemples et bornes)
```js
const delta=.15
function score(rs,horizon=3){
 const n=rs.length, side=[[],[]];rs.forEach((v,i)=>{if(v!==null)side[i%2].push(Math.min(v/delta,1))});
 const D=1-side.reduce((s,a)=>s+(a.length?a.reduce((x,y)=>x+y,0)/a.length:0),0)/side.filter(x=>x.length).length;
 let events=[];
 for(let i=0;i<n;i++)if(rs[i]!==null&&rs[i]>=delta){
  let err=0,k=0;for(let j=i+1;j<n&&k<horizon;j+=2){
   if(rs[j]!==null){err+=rs[j];k++}
   if(j+1<n&&rs[j+1]!==null&&rs[j+1]>=delta)break;
  }
  if(k)events.push({severity:rs[i],E:Math.max(0,1-err/rs[i])});
 }
 let E=events.length?events.reduce((a,x)=>a+x.severity*x.E,0)/events.reduce((a,x)=>a+x.severity,0):null
 return {D,E,Q:100*(E===null?D:.75*D+.25*E),events:events.length}
}
let clean=Array(40).fill(.005),one=clean.slice(),bad=clean.slice(),late=clean.slice(),forced=clean.slice();
one[10]=.30;for(let i=10;i<16;i++)bad[i]=.30;
late[10]=.3;late[11]=.3;forced[10]=.3;for(let j=11;j<40;j+=2)forced[j]=null
console.log([clean,one,bad,late,forced].map(x=>score(x)))
let s=20261226;function rnd(){s=(Math.imul(s,1664525)+1013904223)>>>0;return s/2**32}
let checks=0,viol=0,maxWidth=0;
for(let t=0;t<10000;t++){
 let n=2+Math.floor(rnd()*15),a=Math.floor(rnd()*n),v=[],l=[],u=[];
 for(let i=0;i<n;i++){let q=rnd();v.push(q);l.push(Math.max(0,q-rnd()*.1));u.push(Math.min(1,q+rnd()*.1))}
 let r=Math.max(...v)-v[a],lo=Math.max(0,Math.max(...l)-u[a]),hi=Math.max(0,Math.max(...u)-l[a]);if(r<lo-1e-12||r>hi+1e-12)viol++;checks++;
 let g=.15+rnd()*.7,gl=Math.max(.15,g-rnd()*.1),gu=Math.min(1,g+rnd()*.1),rr=[],ll=[],uu=[];
 for(let i=0;i<3;i++){let x=rnd()*.2;rr.push(x);ll.push(Math.max(0,x-rnd()*.05));uu.push(x+rnd()*.05)}
 let e=Math.max(0,1-rr.reduce((a,b)=>a+b)/g),el=Math.max(0,1-uu.reduce((a,b)=>a+b)/gl),eu=Math.max(0,1-ll.reduce((a,b)=>a+b)/gu);if(e<el-1e-12||e>eu+1e-12)viol++;checks++;maxWidth=Math.max(maxWidth,eu-el)
}
console.log({checks,viol,maxWidth})
```
Références : [Stockfish NNUE filtrage](https://github.com/official-stockfish/nnue-pytorch/blob/master/data_loader/config.py), [KataGo surprise](https://github.com/lightvector/KataGo/blob/master/docs/KataGoMethods.md#policy-surprise-weighting), [Soemers et al. 2020](https://arxiv.org/abs/2006.00283). La note Q proposée est propre à MTDP, pas une méthode déjà éprouvée en dames.
