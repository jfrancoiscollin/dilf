# 42 — Choisir quelle valeur approfondir sans oracle : réduction minimax du regret

24 décembre 2026, 17h. Suite chapitres 09–11 et 40. Une recherche de référence coûte cher : peut-on décider à l'avance quel coup analyser pour garantir le meilleur raffinement de la décision ?

## Contrat et théorème
Soit Q_a∈[L_a,U_a] à horizon, trait, historique et règle fixes; seule l'information boîte (produit cartésien) est disponible. La borne robuste de regret est r(a)=max(0,max_{b≠a} U_b−L_a), et le risque de la meilleure décision certifiable est R=min_a r(a). Toute requête révèle **exactement** la valeur d'un coup k, à coût uniforme et sans changer les autres bornes. Noter x=Q_k, inconnu au moment de la décision de requête.

Choisir k minimisant W(k)=max_{x∈[L_k,U_k]} R_k(x), le pire risque résiduel après cette révélation. Cette règle est optimale pour **une seule** requête de coût uniforme relativement à la boîte, sans oracle et pour le pire cas, pas nécessairement pour le regret moyen ni les coûts réels.

Formule fermée : pour n≥2, M=max_{b≠k}U_b. Pour chaque b≠k, C_b=max(0,max_{j∉{b,k}}U_j−L_b), avec max vide remplacé par 0 après clipping. Le regret de k après révélation est A(x)=max(0,M−x); celui de b est B_b(x)=max(C_b,x−L_b). Alors R_k(x)=min(A(x),min_{b≠k} B_b(x)). A décroît, G=min_b B_b croît. Pour x≤M, A(x)≥B_b(x) ssi x≤min(M−C_b,(M+L_b)/2). Donc A≥G jusqu'au seuil

t_k = max_{b≠k} min(M−C_b,(M+L_b)/2).

Le min de A,G est croissant avant le seuil et décroissant après (éventuel plateau nul au-delà de M). Son maximum sur l'intervalle de requête est atteint en x*=clamp(t_k,L_k,U_k). Ainsi W(k)=R_k(x*). Si n=1, R=W=0. Pas besoin de sonder les valeurs inconnues ni d'échantillonner x. En cas d'intervalles entiers, les seuls points critiques sont entiers ou demi-entiers; pour un domaine **strictement entier**, tester floor/ceil du seuil dans l'intervalle au lieu de prendre l'enveloppe réelle. Toute information supplémentaire valide resserre la boîte et ne peut augmenter R. Les plus grands et seconds plus grands U permettent de calculer C_b sans parcourir tous les concurrents pour chaque b.

Exemple : l'intervalle le plus large n'est pas forcément le coup à sonder si un concurrent peut encore battre le meilleur après cette seule révélation. Les contraintes de différence du chap.11 peuvent resserrer davantage, et le coût de révéler exactement un score peut varier énormément : le théorème ne modélise ni l'un ni l'autre ; il est une référence de décision pour un futur sélecteur. Une requête à fenêtre seulement, qui renvoie un intervalle, a un autre contrat.

## Test synthétique reproductible
15 000 états, 74 789 choix possibles de requête, 1 271 729 points de grille demi-entière exhaustifs (tous points critiques possibles dans la distribution testée). Seed 24121700; 2–8 actions, Q entiers −10..10, chaque marge d'incertitude 0–8. **Zéro divergence** entre formule et maximum exhaustif sur la grille. Aucune valeur vraie n'est lue pour choisir les requêtes. Comparateurs : plus grande largeur U−L, maximal U, incumbent min regret ; égalités par premier index, fixé.

| Choix | Risque résiduel pire cas moyen | Risque résiduel observé moyen |
|---|---:|---:|
| Aucune requête | 4,613 | 4,613 |
| Minimax W | 3,005 | 1,883 |
| Plus grande largeur | 3,593 | 2,683 |
| Maximal U | 3,251 | 1,609 |
| Incumbent | 3,739 | 2,023 |

Minimax diminue de 34,9 % le risque pire cas par rapport à aucune requête, 16,4 % contre la largeur, 7,56 % contre maximal U, 19,6 % contre incumbent. En revanche l'optimisme maximal U est meilleur sur les valeurs effectivement tirées : il n'existe pas ici de preuve de supériorité moyenne de la règle minimax. Le certificat zéro regret est possible dans 2869 états avant requête; garanti dans 2981 après requête minimax, contre 2931 largeur et 2981 maximal U. Ce sont des unités synthétiques, pas des pions, nœuds, temps CPU ou Elo de Jass.

## Prochain test falsifiable
Construire à horizon exact (petit minimax, pas une recherche sélective assimilée à une preuve) des intervalles enfants à partir d'un même budget de fenêtres, et contrôler le coût pour révéler un enfant. À mêmes valeurs initiales et budgets totaux, comparer ordre minimax W, maximal U, plus grande largeur et incumbent : couverture à ε fixé, risque certifié, regret réel (calculé uniquement en aval par oracle), nœuds/CPU somme, coût de repli quand la révélation est trop coûteuse. Utiliser échantillons disjoints et conserver la comparaison optimiste comme référence forte. Si exact reveal est trop coûteux, développer ensuite un contrat de requête binaire Q≥t ; ne pas prétendre que le résultat actuel suffit. Aucune modification moteur ou entraînement.

[Source JS](42-one-query-minimax.js).
```json
{
  "states": 15000,
  "queries": 74789,
  "half_grid_checks": 1271729,
  "violations": 0,
  "strict_vs_widest": 3961,
  "strict_vs_optimistic": 2776,
  "strict_vs_incumbent": 5623,
  "certified_before": 2869,
  "certified_after_minimax": 2981,
  "certified_after_widest": 2931,
  "certified_after_optimistic": 2981,
  "certified_after_incumbent": 2914,
  "mean_before": 4.613133333333334,
  "worst_minimax": 3.0049,
  "worst_widest": 3.5925333333333334,
  "worst_optimistic": 3.2507333333333333,
  "worst_incumbent": 3.7393666666666667,
  "observed_minimax": 1.883,
  "observed_widest": 2.683,
  "observed_optimistic": 1.6094666666666666,
  "observed_incumbent": 2.022866666666667
}
```
