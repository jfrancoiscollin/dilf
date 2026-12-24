## 24 décembre, 09h55 — Certificat de regret par différences corrélées

**Résultat théorique :** les comparaisons entre coups peuvent certifier une décision même si les intervalles individuels ne permettent pas de la certifier. On ne suppose pas que les évaluations sont indépendantes.

Soit Q le vecteur des valeurs au même horizon, trait, historique et convention. Pour chaque action a, L_a ≤ Q_a ≤ U_a. Ajouter seulement des contraintes certifiées Q_b − Q_a ≤ c_ab. Introduire le sommet 0 de valeur 0 et les arêtes 0→a de poids U_a, a→0 de poids −L_a, a→b de poids c_ab. Le graphe est fortement connexe si les intervalles sont finis. D(a,b) désigne le plus court chemin. La faisabilité implique aucun cycle négatif (si un cycle négatif apparaît, les bornes sont incompatibles : abandonner le certificat). Toute somme sur un chemin majore Q_b − Q_a, donc r_G(a)=max(0,max_b D(a,b)) majore le regret. Cette borne est **exacte pour l'ensemble des vecteurs satisfaisant ces contraintes** : fixer a et choisir Q_i=D(a,i)−D(a,0), y compris Q_0=0. L'inégalité triangulaire garantit chaque contrainte, D(a,a)=0, et Q_b−Q_a=D(a,b) simultanément pour tout b. Sans arêtes de comparaison, on retrouve exactement la borne boîte (max des U_b−L_a, b≠a). Ajouter des arêtes valides ne peut qu'améliorer la borne. La contrainte peut être transitive : si B est au plus 1 pion meilleur que A et C au plus 1 meilleur que B, alors C est au plus 2 meilleur que A, sans connaître leurs valeurs.

**Contrôle reproductible :** 4 000 instances synthétiques, 11 985 actions, 131 319 vecteurs entiers faisables énumérés. Zéro divergence entre formule et maximum réellement énuméré ; 1 968 bornes strictement améliorées ; 783 instances avec meilleur regret robuste strictement inférieur. Certificats ε=0, boîte 1 546 → graphe 1 966 ; ε=1, 2 489 → 2 944. Ces chiffres sont artificiels, ni économie de nœuds ni Elo mesurés. L'exactitude sur les réels découle de la preuve, non de l'énumération.

**Apprentissage MTDP :** si r*=min_a r_G(a), poser c_a=r_G(a)−r* et ℓ=max_a(f_a+c_a)−max_a f_a. Pour tout a maximisant f, c_a≤ℓ, d'où regret réel ≤r*+ℓ. Les cibles peuvent donc être des préférences certifiées à partir de bornes plutôt que des valeurs exactes. Risque : des contraintes heuristiques fausses rendent le certificat invalide, et obtenir les comparaisons peut coûter davantage que la recherche économisée. Ne pas utiliser les scores Scan comme contraintes certaines.

**Suite falsifiable :** sur les 16 pivots/16 témoins, après le tournoi, relever à horizon fixé les intervalles valides produits par une recherche de référence ; ne créer d'arête additionnelle que si un calcul partagé ou une preuve de dominance établit réellement Q_b−Q_a≤c_ab. Mesurer coût d'acquisition, couverture et regret, nœuds et CPU économisés à qualité égale contre la boîte. Ne pas compter les arêtes dérivables exclusivement de L et U comme une nouvelle information. Si aucun gain net, conserver la mathématique et tester en supervision de préférences, sans modification moteur. Comparer apprentissage de valeur, regret certifié et hybride sur mêmes données et familles de jeux séparées ; génération future de self-play sur PC personnel.

### Reproduction (JavaScript, aucun corpus réel)
```js
let seed=572917;function ri(n){seed=(Math.imul(seed,1664525)+1013904223)>>>0;return Math.floor(seed/4294967296*n)}
const stats={instances:0,actions:0,feasible:0,strict_tighter:0,strict_best:0,certified_box_0:0,certified_graph_0:0,certified_box_1:0,certified_graph_1:0,violations:0};
for(let t=0;t<4000;t++){
 const n=2+ri(3),q=Array.from({length:n},()=>ri(7)-3),L=q.map(x=>Math.max(-3,x-ri(4))),U=q.map(x=>Math.min(3,x+ri(4)));
 let D=Array.from({length:n+1},(_,i)=>Array.from({length:n+1},(_,j)=>i===j?0:Infinity));let edges=[];
 for(let i=0;i<n;i++){D[0][i+1]=U[i];D[i+1][0]=-L[i]}
 for(let i=0;i<n;i++)for(let j=0;j<n;j++)if(i!==j&&ri(4)===0){let c=q[j]-q[i]+ri(4);D[i+1][j+1]=Math.min(D[i+1][j+1],c);edges.push([i,j,c])}
 for(let k=0;k<=n;k++)for(let i=0;i<=n;i++)for(let j=0;j<=n;j++)D[i][j]=Math.min(D[i][j],D[i][k]+D[k][j]);
 let R=Array.from({length:n},(_,i)=>Math.max(0,...D[i+1].slice(1))),B=L.map((v,i)=>Math.max(0,...U.filter((_,j)=>j!==i).map(x=>x-v)));
 let E=Array(n).fill(0),v=Array(n).fill(0),cnt=0;function rec(i){if(i===n){if(edges.some(([a,b,c])=>v[b]-v[a]>c))return;cnt++;let m=Math.max(...v);for(let a=0;a<n;a++)E[a]=Math.max(E[a],m-v[a]);return;}for(let x=L[i];x<=U[i];x++){v[i]=x;rec(i+1)}}
 rec(0);stats.instances++;stats.actions+=n;stats.feasible+=cnt;
 for(let a=0;a<n;a++){if(R[a]!==E[a]||R[a]>B[a])stats.violations++;if(R[a]<B[a])stats.strict_tighter++;}
 if(Math.min(...R)<Math.min(...B))stats.strict_best++;
 for(let e of [0,1]){if(Math.min(...B)<=e)stats["certified_box_"+e]++;if(Math.min(...R)<=e)stats["certified_graph_"+e]++;}
}
console.log(stats);
```
Résultat observé :
```json
{
  "stats": {
    "instances": 4000,
    "actions": 11985,
    "feasible": 131319,
    "strict_tighter": 1968,
    "strict_best": 783,
    "certified_box_0": 1546,
    "certified_graph_0": 1966,
    "certified_box_1": 2489,
    "certified_graph_1": 2944,
    "violations": 0
  },
  "examples": [
    {
      "q": [
        -2,
        -3,
        -1,
        -2
      ],
      "L": [
        -3,
        -3,
        -3,
        -3
      ],
      "U": [
        -1,
        -3,
        2,
        -2
      ],
      "edges": [
        [
          0,
          2,
          2
        ],
        [
          1,
          0,
          1
        ],
        [
          2,
          0,
          0
        ],
        [
          3,
          0,
          1
        ]
      ],
      "B": [
        5,
        5,
        2,
        5
      ],
      "R": [
        2,
        3,
        1,
        3
      ],
      "E": [
        2,
        3,
        1,
        3
      ],
      "cnt": 12
    },
    {
      "q": [
        -1,
        1,
        1,
        1
      ],
      "L": [
        -1,
        -1,
        -1,
        -2
      ],
      "U": [
        0,
        1,
        1,
        3
      ],
      "edges": [
        [
          0,
          1,
          2
        ],
        [
          2,
          0,
          -1
        ],
        [
          3,
          0,
          -2
        ],
        [
          3,
          2,
          2
        ]
      ],
      "B": [
        4,
        4,
        4,
        3
      ],
      "R": [
        4,
        4,
        3,
        0
      ],
      "E": [
        4,
        4,
        3,
        0
      ],
      "cnt": 24
    }
  ]
}
```
