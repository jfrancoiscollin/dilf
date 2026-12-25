# Plan de puissance et contrôle de risque conditionnel à la coupure

25 décembre, 2026. Suite de [mtdp-adaptive-verification-risk.md](mtdp-adaptive-verification-risk.md) et [mtdp-adaptive-verification-real-pilot.md](mtdp-adaptive-verification-real-pilot.md). Le pilot réel a montré que la calibration empirique est trop petite (6,25% d'erreur sur test, aucun certificat), il faut dimensionner **les coupures indépendantes**, non les nœuds.

## Validation indépendante d'une règle choisie préalablement
Fixer le modèle, les six strates phase × menace, la règle par strate (ou abstention), la fenêtre et la procédure de génération. Ajuster sur train/dev seulement. Pour la validation indépendante, conserver au plus une occasion prédéfinie par groupe indépendant (ouverture/partie, de préférence générer des parties indépendantes), éventuellement une par strate si les groupes sont disjoints. Conditionner sur la décision de couper. Le nombre d'erreurs parmi n coupures sous p est Binomial(n,p), sous iid dans la strate. Tester p≥0,05 contre p<0,05 par la queue inférieure. Pour six strates, seuil de signification individuel delta/6=0,0083333 (Bonferroni ; pas d'hypothèse indépendance entre strates pour l'union bound). Pour un nombre k observé d'erreurs, on certifie statistiquement le risque <=5% si P_{p=0,05}(X<=k)<=delta/6. Équivalent borne supérieure exacte binomiale unilatérale (Clopper–Pearson). C'est un contrôle distributionnel avec confiance familiale 95%, non garantie par état. Une règle sélectionnée à partir des données de validation invalide la procédure ; s'abstenir ou regénérer un lot indépendant, pas retuner.

### Minimum de coupures par strate
- 0 erreur(s) : 94 coupures indépendantes
- 1 erreur(s) : 135 coupures indépendantes
- 2 erreur(s) : 170 coupures indépendantes
- 3 erreur(s) : 203 coupures indépendantes
- 4 erreur(s) : 234 coupures indépendantes
- 5 erreur(s) : 264 coupures indépendantes
### Puissance 90% par strate
- Vrai risque 1% : 234 coupures, au plus 4 erreurs (puissance 91.25%)
- Vrai risque 2% : 511 coupures, au plus 14 erreurs (puissance 90.67%)
- Vrai risque 3% : 1314 coupures, au plus 47 erreurs (puissance 90.17%)

Par exemple, 511 × 6 = 3066 coupures indépendantes pour viser 90% de puissance dans chacune des six strates si le vrai risque est 2%. Ce n'est pas 90% de puissance conjointe ; la probabilité de certifier simultanément les six peut être plus faible. Si 30% des occasions deviennent effectivement des coupures, ordre de grandeur 10220 occasions indépendantes stratifiées, avant pertes pour scores inachevés/mate ; mesurer le vrai taux. Les six strates n'ont pas la même fréquence, donc stratifier ou augmenter le volume pour catégories rares. En cas d'abstention, aucune coupure ne nécessite de certification. Pour vérifier plusieurs profondeurs/marges au même jeu de validation, corriger aussi leur multiplicité ou faire une phase indépendante de sélection. 

## Code reproductible
```javascript
function binomCDF(n,k,p){if(k<0)return 0;if(k>=n)return 1;let term=Math.exp(n*Math.log1p(-p)),sum=term;for(let i=0;i<k;i++){term*=((n-i)/(i+1))*p/(1-p);sum+=term}return sum}
function critical(n,p,a){let k=-1;while(k<n&&binomCDF(n,k+1,p)<=a)k++;return k}
const target=.05,alpha=.05/6;
let sample=[];for(let k=0;k<=5;k++){let n=1;while(binomCDF(n,k,target)>alpha)n++;sample.push({errors:k,cutoffs:n})}
let power=[];for(let p of [.01,.02,.03]){let n=1,k=-1,pr=0;while(n<=5000){k=critical(n,target,alpha);pr=binomCDF(n,k,p);if(pr>=.9)break;n++}power.push({true_rate:p,n,critical_errors:k,power:pr})}
console.log({sample,power});
```

## Implication Jass
Générer sur le PC les positions par self-play sur ouvertures indépendantes, système reproductible, poids figés avant échantillonnage, collecter aussi non-coupures et coût. Pour le vrai moteur, une fenêtre et un niveau de référence conservateur déterminés à l'avance, pas d'imputation d'échecs de recherche. Évaluer les règles de répétition et scores de mat séparément. Éventuellement ajouter contrôle groupé de risque si plusieurs probes/partie, sans traiter les nœuds corrélés comme observations indépendantes. À la fin, valider la force en Elo et coût réel à cadence égale indépendamment du contrôle de risque.
