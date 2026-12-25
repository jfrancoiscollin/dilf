# MTDP : marge adaptative et allocation optimale de vérification

25 décembre 2026. **Résultat théorique et expérience synthétique, pas gain moteur ni Elo.** La vérification réduite de Scan 3.1, [code source](https://github.com/rhalbersma/scan/blob/master/src/search.cpp#L1084-L1105), recherche la même position à 40% de la profondeur, seuil beta augmenté de 10 points par niveau de profondeur. Notre objectif est de substituer une règle fondée sur le risque et le coût ; maintien du trait et de l'historique, pas de coup nul.

## 1. Certificat déterministe (conditionnel à une borne valide)
Soit V_d(s) la valeur du modèle de référence pour une profondeur entière d et règles/historique donnés. V_r(s), r<d, est la valeur de recherche courte. La recherche courte produit une borne basse L_r <= V_r (une valeur fail-high ne doit pas être interprétée comme score exact). Si l'on dispose d'une borne valide E(s) >= V_r(s)-V_d(s), alors

V_d(s) >= V_r(s)-E(s) >= L_r-E(s).

Donc L_r-E(s)>=beta suffit pour une coupure beta exacte dans le modèle de référence. Si la borne manque, aucun certificat : rechercher normalement. La marge fixe de Scan n'est pas cette preuve ; elle est une approximation. Un score de recherche sélective n'est lui-même une borne fiable sur le minimax complet que si les hypothèses du modèle le garantissent.

## 2. Contrôle statistique sélectif du risque (pas garantie par état)
Choisir avant calibration une partition g(s) (phase, menaces, mobilité, profondeur, etc.), des budgets r et une grille finie de marges m. Pour chaque triplet préfixé (g,r,m), définir A=1 si L_r>=beta+m et F=1 si A et V_d<beta. Le taux de coupures erronées p=P(F=1|A=1,g). Sur une calibration composée de cas iid dans chaque strate et avec la même procédure de vérification et de fenêtre beta que celle prévue, conditionnellement au nombre n de coupures, leur nombre erroné k est binomial(n,p). (En jeu, préférer des groupes ouvertures/parties indépendants, voire un cas par groupe ; ne pas prendre les nœuds corrélés comme iid.) Par Hoeffding, pour n>0 :

U = min(1, k/n + sqrt(log(K/delta)/(2n))),

où K compte tous les triplets. Une union bound assure avec probabilité >=1-delta sur le tirage de calibration que tous les p de ces règles sont <= leurs U simultanément, y compris si on choisit ensuite une règle par strate en fonction des résultats. Aucune activation si n=0 ou U>alpha. La sélection par strate assure un risque conditionnel <=alpha pour chaque strate active, donc aussi global parmi les coupures, sous la même distribution ; pas de garantie point par point ou après changement de modèle, d'architecture, de fenêtres ou de distribution. Une borne de couverture marginale de type conformal ne suffit PAS à garantir le taux conditionnel parmi les seules coupures.

## 3. Décision coût/risque
Pour une vérification coût C_v, coût de recherche complète C et probabilité p_cut d'obtenir une coupure acceptée, en supposant aucun réemploi du travail : E[coût]=C_v+(1-p_cut)C. Gain attendu = p_cut*C-C_v. Choisir la règle éligible qui maximise le gain attendu; si max <=0, ne pas lancer de vérification. Pour coûts hétérogènes, mesurer E[1_A*C - C_v], non produit des moyennes ; coût réemployé et effet downstream du TT doivent être inclus dans un benchmark moteur. Ne pas traiter une fausse coupure comme un bénéfice de qualité ; seuil alpha à définir avec un protocole de non-infériorité Elo et validation hors échantillon.

## 4. Contrôle synthétique
180000 cas de calibration, 90000 de test disjoints, 6 strates phase × menace, deux profondeurs réduites 25%/40% et 16 marges, K=192, alpha=5%, delta=5%. Scores synthétiques à dispersions et biais dépendants des strates; beta=0 sans perte de généralité (scores centrés sur beta), C=1, C_v=0,08/0,20 selon bras. Les profondeurs 25%/40% sont **étiquettes** de modèles de bruit artificiel, pas des mesures de CPU. L_r=V_r exact dans ce test. L'algorithme choisit 3 strates actives et renonce aux autres, seuils 60/20/60 et profondeur 40%. Test indépendant : 14226 coupures, 283 erronées (1,989%), gain de coût synthétique +5,807%. Règle fixe calibrée sous contrainte dans **chaque** strate : aucune marge de la grille ne satisfait simultanément le plafond avec gain attendu positif, donc abstention. Scan nominal d=10, marge100 : 16780 coupes, 671 erreurs (3,999% global, mais 13,324% dans une strate), perte de coût 1,356%. Ces chiffres illustrent seulement l'intérêt de calibrer le risque conditionnel et le coût local; ils ne démontrent pas un gain réel pour Jass et le bruit artificiel a été choisi pour être hétérogène.

## 5. Prochaine expérience Jass
Enregistrer fenêtre beta, borne fail-high, profondeur réelle, vrai score de référence à budget complet sans coupures spéculatives, phase/mobilité/menace, coût de la vérification et coût du fallback. Échantillonner une occurrence par ouverture/partie ou utiliser un modèle groupé. Geler ensemble de marges/profondeurs et protocole de validation avant calcul. Définir références et risque (incluant les cas mate et règles de répétition) avec score à profondeur achevée, utiliser holdout disjoint. Si aucun groupe atteint le risque cible, s'abstenir. Tester d'abord sans production, puis Elo temps égal sur ouvertures inédites, avec poids inchangés. Le post-entraînement PC intervient après architecture validée.

## Code JS reproductible
```javascript

function rng(seed){let s=seed>>>0;return ()=>{s=(Math.imul(s,1664525)+1013904223)>>>0;return (s+.5)/4294967296}}
function data(n, seed){const u=rng(seed), normal=()=>Math.sqrt(-2*Math.log(u()))*Math.cos(2*Math.PI*u());let R=[];for(let i=0;i<n;i++){let g=i%6, phase=Math.floor(g/2), threat=g%2;let d=100*normal()-10;let sd=[75,48,30][phase]*(1+0.65*threat), bias=[13,8,2][phase]+12*threat;let z=normal(),z2=normal();let s25=d+bias+sd*1.35*z;let s40=d+0.65*bias+sd*(0.48*z+0.55*z2);R.push({g,d,s:[s25,s40]})}return R}
const C=data(180000,20261225), T=data(90000,20261226), margins=Array.from({length:16},(_,i)=>20*i),cost=[.08,.20],delta=.05,target=.05,K=6*2*margins.length;
function stats(R,g,arm,m){let n=0,c=0,f=0;for(let x of R){if(g>=0&&x.g!==g)continue;n++;if(x.s[arm]>=m){c++;if(x.d<0)f++}}return{n,c,f,rate:c?f/c:0,upper:c?Math.min(1,f/c+Math.sqrt(Math.log(K/delta)/(2*c))):0,saving:(c/n)-cost[arm]}}
let configs=[],fixed=[];
for(let g=0;g<6;g++){let cand=[];for(let arm=0;arm<2;arm++)for(let m of margins){let st=stats(C,g,arm,m);if(st.upper<=target)cand.push({g,arm,m,...st})}cand.sort((a,b)=>b.saving-a.saving);configs.push(cand[0]?.saving>0?cand[0]:{g,arm:-1,m:Infinity,saving:0,upper:0});}
for(let m of margins){let rs=Array.from({length:6},(_,g)=>stats(C,g,1,m));if(rs.every(x=>x.upper<=target))fixed.push({m,saving:rs.reduce((s,x)=>s+x.saving,0)/6})}
fixed.sort((a,b)=>b.saving-a.saving);
function evaluate(R,policy){let n=0,c=0,f=0,work=0,groups=[];for(let g=0;g<6;g++){let {arm,m}=policy[g];let gs=arm<0?{n:R.filter(x=>x.g===g).length,c:0,f:0}:stats(R,g,arm,m);n+=gs.n;c+=gs.c;f+=gs.f;work+=arm<0?gs.n:(gs.n-gs.c)+gs.n*cost[arm];groups.push({g,arm,m,c:gs.c,f:gs.f,risk:gs.c?gs.f/gs.c:0})}return{n,c,f,risk:c?f/c:0,saving:1-work/n,groups}}
const fixedPolicy=Array.from({length:6},(_,g)=>fixed.length&&fixed[0].saving>0?{g,arm:1,m:fixed[0].m}:{g,arm:-1,m:Infinity})
const result={K,configs,selected_fixed:fixed[0],fixed:evaluate(T,fixedPolicy),adaptive:evaluate(T,configs),scan_nominal:evaluate(T,Array.from({length:6},(_,g)=>({g,arm:1,m:100})))};

console.log(JSON.stringify(result,null,2))
```

## Sortie
```json
{
  "K": 192,
  "configs": [
    {
      "g": 0,
      "arm": -1,
      "m": null,
      "saving": 0,
      "upper": 0
    },
    {
      "g": 1,
      "arm": -1,
      "m": null,
      "saving": 0,
      "upper": 0
    },
    {
      "g": 2,
      "arm": 1,
      "m": 60,
      "n": 30000,
      "c": 8135,
      "f": 90,
      "rate": 0.011063306699446834,
      "upper": 0.033585886567390796,
      "saving": 0.07116666666666666
    },
    {
      "g": 3,
      "arm": -1,
      "m": null,
      "saving": 0,
      "upper": 0
    },
    {
      "g": 4,
      "arm": 1,
      "m": 20,
      "n": 30000,
      "c": 11601,
      "f": 291,
      "rate": 0.02508404447892423,
      "upper": 0.04394437072506209,
      "saving": 0.18669999999999998
    },
    {
      "g": 5,
      "arm": 1,
      "m": 60,
      "n": 30000,
      "c": 8525,
      "f": 160,
      "rate": 0.0187683284457478,
      "upper": 0.04076969823192564,
      "saving": 0.08416666666666667
    }
  ],
  "fixed": {
    "n": 90000,
    "c": 0,
    "f": 0,
    "risk": 0,
    "saving": 0,
    "groups": [
      {
        "g": 0,
        "arm": -1,
        "m": null,
        "c": 0,
        "f": 0,
        "risk": 0
      },
      {
        "g": 1,
        "arm": -1,
        "m": null,
        "c": 0,
        "f": 0,
        "risk": 0
      },
      {
        "g": 2,
        "arm": -1,
        "m": null,
        "c": 0,
        "f": 0,
        "risk": 0
      },
      {
        "g": 3,
        "arm": -1,
        "m": null,
        "c": 0,
        "f": 0,
        "risk": 0
      },
      {
        "g": 4,
        "arm": -1,
        "m": null,
        "c": 0,
        "f": 0,
        "risk": 0
      },
      {
        "g": 5,
        "arm": -1,
        "m": null,
        "c": 0,
        "f": 0,
        "risk": 0
      }
    ]
  },
  "adaptive": {
    "n": 90000,
    "c": 14226,
    "f": 283,
    "risk": 0.019893153381133136,
    "saving": 0.05806666666666671,
    "groups": [
      {
        "g": 0,
        "arm": -1,
        "m": null,
        "c": 0,
        "f": 0,
        "risk": 0
      },
      {
        "g": 1,
        "arm": -1,
        "m": null,
        "c": 0,
        "f": 0,
        "risk": 0
      },
      {
        "g": 2,
        "arm": 1,
        "m": 60,
        "c": 3994,
        "f": 51,
        "risk": 0.012769153730595895
      },
      {
        "g": 3,
        "arm": -1,
        "m": null,
        "c": 0,
        "f": 0,
        "risk": 0
      },
      {
        "g": 4,
        "arm": 1,
        "m": 20,
        "c": 5978,
        "f": 152,
        "risk": 0.02542656406825025
      },
      {
        "g": 5,
        "arm": 1,
        "m": 60,
        "c": 4254,
        "f": 80,
        "risk": 0.018805829807240243
      }
    ]
  },
  "scan_nominal": {
    "n": 90000,
    "c": 16780,
    "f": 671,
    "risk": 0.039988081048867696,
    "saving": -0.013555555555555543,
    "groups": [
      {
        "g": 0,
        "arm": 1,
        "m": 100,
        "c": 2832,
        "f": 63,
        "risk": 0.022245762711864406
      },
      {
        "g": 1,
        "arm": 1,
        "m": 100,
        "c": 3655,
        "f": 487,
        "risk": 0.1332421340629275
      },
      {
        "g": 2,
        "arm": 1,
        "m": 100,
        "c": 2353,
        "f": 2,
        "risk": 0.0008499787505312367
      },
      {
        "g": 3,
        "arm": 1,
        "m": 100,
        "c": 3067,
        "f": 116,
        "risk": 0.03782197587218781
      },
      {
        "g": 4,
        "arm": 1,
        "m": 100,
        "c": 2221,
        "f": 0,
        "risk": 0
      },
      {
        "g": 5,
        "arm": 1,
        "m": 100,
        "c": 2652,
        "f": 3,
        "risk": 0.0011312217194570137
      }
    ]
  }
}
```
