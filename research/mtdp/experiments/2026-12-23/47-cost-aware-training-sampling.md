# 47 — Sélection des positions d'apprentissage par information/coût

24 décembre 2026. Suite chapitre 46. La sélection des positions « difficiles » par perte brute peut sur-échantillonner le bruit et déformer l'objectif; distinguer objectif d'entraînement et stratégie de tirage. Référence à l'échantillonnage par norme de gradient : [Katharopoulos et Fleuret, ICML 2018](https://proceedings.mlr.press/v80/katharopoulos18a.html).

## Théorème (budget de calcul stochastique)
Pour un corpus fini N, g_i=∇θℓ_i(θ), µ=(1/N)∑g_i. Tirer i selon p_i>0 et former G=g_i/(N p_i). Alors E G=µ, quel que soit p : **l'objectif empirique inchangé**. Soit t_i>0 le coût fixe de traiter la position i. Le second moment de l'estimateur est M=E||G||²=∑||g_i||²/(N²p_i), le temps moyen est T=∑p_i t_i. Par Cauchy–Schwarz :

T M ≥ [∑ ||g_i||√t_i / N]².

L'égalité est atteinte par **p_i ∝ ||g_i||/√t_i** si chaque norme est positive. Pour les normes nulles, prendre la limite ou un plancher d'exploration p_i=(1−η)p*_i+η/N avec η>0; ne pas jeter irréversiblement les positions. Ce plancher conserve l'impartialité et borne le poids correcteur 1/(N p_i) ≤ 1/η. Si coûts égaux, retour à p ∝ norme. Si une phase est rare, établir un objectif pondéré explicite avant calcul plutôt que de confondre priorité de tirage et poids de la perte.

Attention : T M est la **borne supérieure** de T Var(G)=T(M−||µ||²), pas l'optimum prouvé de la variance centrée lorsque µ≠0. De même, un produit moyen temps × second moment par tirage n'est pas une garantie de convergence à budget wall-clock fixe, notamment si arrêt dépendant du coût ou en présence de coûts d'accès cache. Les coûts et gradients évoluent ; utiliser un proxy prévisible et toujours la probabilité réellement utilisée. En cas de sélection hiérarchique position puis coup, corriger la probabilité conjointe. Ne pas appliquer ce changement directement au fit L-BFGS batch d'origine; comparer à objectif identique via optimiseur stochastique distinct et contrôle de convergence.

## Contrôle synthétique
4 000 corpus artificiels de 32–128 gradients de dimension 8, norme volontairement hétérogène (amplitude exponentielle), coûts entre 2 et ~56 unités, gradients mélangés. Mesure analytique exacte sur toute la distribution, sans tirages Monte Carlo de l'estimateur. Ratios par corpus normalisés à uniformité puis moyennés (pas de coût de calcul du proxy).

| Distribution | Produit temps × second moment | Produit temps × variance centrée |
|---|---:|---:|
| Uniforme | 1 | 1 |
| Norme du gradient | 0.252 | 0.240 |
| Norme / √temps | 0.204 | 0.198 |
| Mix 90% coût + 10% uniforme | 0.219 | 0.212 |

Zéro violation de la borne ou de l'égalité prévue. La règle ajustée au coût améliore le produit second moment de 18,8 % environ par rapport à la sélection par norme dans ce test. Par rapport à l'uniformité le ratio vaut 0,204, mais **ce n'est pas 80 % de temps réel économisé**, ni preuve générale que la variance centrée s'améliore. Les gradients et temps hétérogènes ont été construits pour illustrer le théorème.

## Pilote RC2 à coût égal
Utiliser le gradient différentiel sparse (chap46) pour évaluer un proxy de norme par position au point courant; mesurer le coût réel de préparation, de backpropagation et d'étiquetage de référence séparément. Évaluer les quatre distributions sur un même lot figé, correction d'importance, et comparaison de la variance empirique du gradient à budget wall-clock identique. Pour limiter la dépendance temporelle, estimer p sur une ancienne passe ou un lot pilote; mesurer son surcoût. Priorité aux états où les décisions divergent ou où une erreur tactique est certifiée, mais protéger une proportion de positions ordinaires et finales. Comparer gradient exact sur petit corpus, objectif atteint/temps, regret sur holdout par partie, puis Elo après entraînement réellement effectué sur PC. La sélection du corpus et la perte doivent être ablatées séparément.

[Script](47-cost-aware-training-sampling.js).
```json
{
  "datasets": 4000,
  "violations": 0,
  "cost_bound_better_uniform": 4000,
  "cost_bound_better_norm": 4000,
  "cost_variance_better_uniform": 4000,
  "cost_variance_better_norm": 4000,
  "cost_variance_worse_norm": 0,
  "uniform_cost_bound": 1,
  "norm_cost_bound": 0.25167737946845103,
  "optimal_cost_bound": 0.2042896670458979,
  "mixed_cost_bound": 0.21928532513060603,
  "uniform_cost_variance": 1,
  "norm_cost_variance": 0.24043643446581123,
  "optimal_cost_variance": 0.19757358080132761,
  "mixed_cost_variance": 0.21227624349691376
}
```
Aucun fit réel ou changement des poids exécuté.