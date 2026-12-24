# Propagation de contrastes entre sous-arbres minimax, et couplage clairsemé

24 décembre 2026. **Résultat mathématique, expérience synthétique, pas de gain Jass mesuré.**

Considérons deux nœuds de même trait (max ou min), horizon restant identique, enfants légaux exhaustifs X=(x_i), Y=(y_j), leurs valeurs bornées par L,U. On possède des bornes valides l_ij ≤ x_i−y_j ≤ u_ij ; à défaut utiliser [L_xi−U_yj,U_xi−L_yj]. Tous les scores sont dans le même référentiel (pas de changement implicite de signe).

## Théorème

Pour un nœud max, max X−max Y = max_i min_j(x_i−y_j) = min_j max_i(x_i−y_j), car le terme x dépend uniquement de i et y uniquement de j. On en déduit :

- borne supérieure max_i min_j u_ij ;
- borne inférieure min_j max_i l_ij.

Pour un nœud min, min X−min Y = max_j min_i(x_i−y_j) = min_i max_j(x_i−y_j), d'où :

- borne supérieure max_j min_i u_ij ;
- borne inférieure min_i max_j l_ij.

**Preuve :** chaque min/max est monotone coordonnée par coordonnée. Substituer les bornes, puis appliquer les deux expressions égales de la matrice séparable exacte. Les limites restent valides lorsqu'on intersecte avec la boîte indépendante [L_X−U_Y,U_X−L_Y]. On peut propager récursivement jusqu'aux feuilles. Le regret certifié d'une action a est max(0,max_{b≠a} borne supérieure de Q_b−Q_a). Une feuille terminale doit respecter gain/règle/historique ; une coupure fixe une fonction de valeur explicite, non pas WDL. Sans borne de contraste réellement valide aux feuilles, aucune garantie nouvelle.

## Éviter le produit cartésien

Supposons un codage des actions fixé sans scores, avec au plus une correspondance par label à chaque nœud. Les seules bornes additionnelles utilisées sont entre feuilles au même chemin de labels ; les autres paires de feuilles utilisent les bornes indépendantes. Les enfants de labels différents ne peuvent jamais retrouver un chemin identique : leurs bornes resteront celles de la boîte, par induction (une matrice de différences séparables donne exactement la boîte). Pour un couple au même chemin, on ne visite récursivement que les enfants de même label.

Par exemple pour max :
`U'=max_i min(U_xi−max_j L_yj, u_i,match)`, avec u_i,match=+∞ en absence de correspondant. Symétriquement `L'=min_j max(max_i L_xi−U_yj, l_match,j)`, avec l=−∞ si absent. Pour min, échanger la quantification i et j en conservant les dérivations ci-dessus : `U'=max_j min(min_i U_xi−L_yj,u_match,j)`, `L'=min_i max(L_xi−min_j U_yj,l_i,match)`. Intersection avec la boîte racine. **Ces formules clairsemées reproduisent exactement la propagation dense sous les hypothèses**, en évitant les appels aux couples sans information corrélée. La bijection n'est pas exigée : un coup non apparié garde son intervalle indépendant. La correspondance n'autorise jamais un coup illégal.

## Contrôle reproductible

[Script JS](contrast-coupling-test.js), LCG seed 20261224 ; 4 000 arbres synthétiques à 2–3 actions racine, profondeur restante 2–3, branches 1–3, alternance min/max, feuilles associées à des chemins légaux. Chaque feuille Q=latente commune à son chemin dans [−20,20]+d, d∈[−6,6] connu. L'ajout d'une différence exacte d_x−d_y est fondé sur cette hypothèse construite, **non sur le score latent**, qui n'est lu que pour l'assertion de sûreté. Pour des chemins différents, boîte seule. Aucun apprentissage ou recherche Jass dans ce test.

| Mesure | Boîte indépendante | Dense | Clairsemé |
|---|---:|---:|---:|
| Appels récursifs de couples | — | 1 418 910 | 134 222 |
| Couples feuilles à chemin commun | — | 72 888 | 72 888 |
| Arêtes racine resserrées sur 16 016 | 0 | 7 400 | 7 400 |
| Actions dont borne de regret s'améliore | 0 | 4 115 | 4 115 |
| Instances certifiées ε=0 | 0 | 22 | 22 |
| Instances certifiées ε=2 | 0 | 73 | 73 |
| Violations de validité | 0 | 0 | 0 |

90,54 % d'appels de couples évités par la variante clairsemée contre dense, **résultats identiques** pour ce générateur. La boîte seule ne certifie rien car les intervalles synthétiques sont très larges ; le taux absolu des certificats demeure faible. Aucun gain CPU ni nœud Jass déduit de cette mesure.

## Suite utile

Dans les frères issus d'un coup Jass, fixer avant scores les labels (source/arrivée, trajets intégraux des rafles et règle majoritaire, trait, historique et horizon). Rechercher surtout transpositions exactement égales avec historique compatible, ou contrastes démontrables des évaluations de coupure, p.ex. contribution partagée qui s'annule. Les bornes de coupures issues d'alpha-beta peuvent être indépendantes : leur différence ne crée pas une arête supplémentaire. Sur les cas 52,68,195,47 et témoins Scan/Jass, mesurer taux de correspondances légales, coût d'extraction des bornes, certificats supplémentaires et coût net (temps/nœuds). Comparer au même horizon et même modèle ; si les couples ne permettent pas de vrais contrastes, la méthode retombe proprement sur la boîte. Ne pas modifier le moteur avant validation.
