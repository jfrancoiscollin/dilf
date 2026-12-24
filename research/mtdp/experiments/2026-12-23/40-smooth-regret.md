# 40 — Lissage entropique de la perte de regret MTDP (24 décembre, 16h45)

## Objectif
La perte graduée précédente (chap. 09–11) fournit une garantie au meilleur score prédit, mais n'est pas différentiable aux changements d'argmax. Nous voulons une version lisse qui donne aussi un certificat pour une politique stochastique (éventuel self-play), sans supposer que les scores individuels sont parfaitement prédits. Ce résultat est mathématique, pas une affirmation de gain Elo ni d'originalité scientifique.

## Théorème
Soit un ensemble légal fini A, n=|A|≥1, des coûts c_a≥0 avec min c_a=0, et des scores f_a. Par exemple c_a=max(0,r_a−ε), où r_a est le regret exact de référence, ou c_a=r_G(a)−r* avec r_G la borne corrélée du chap.11. Pour τ>0, définir p_a=exp(f_a/τ)/sum_b exp(f_b/τ), et

Lτ = τ log(sum_a p_a exp(c_a/τ))
   = LSEτ(f+c) − LSEτ(f).

Alors :
1. Lτ≥E_p[c]≥0 par Jensen. En particulier E_p[r]≤ε+Lτ avec coûts exacts, ou ≤r*+Lτ avec le coût robuste.
2. Pour **chaque** action a, p_a(exp(c_a/τ)−1)≤sum_b p_b(exp(c_b/τ)−1)=exp(Lτ/τ)−1 puisque tous termes sont non négatifs. Donc c_a≤τ log(1+(exp(Lτ/τ)−1)/p_a). Cette borne est optimale à information (Lτ,p_a) donnée : l'égalité est atteinte si tous les autres coûts sont nuls (pour n=1, c=0). Pour un argmax de f, p_a≥1/n, d'où c_a≤τ log(1+n(expm1(Lτ/τ)))≤Lτ+τ log n. L'inégalité adaptative est en général plus serrée.
3. Pour z>0, P_p(c≥z)≤min(1,expm1(Lτ/τ)/expm1(z/τ)) par Markov sur expm1(c/τ). Cette borne concerne la décision tirée sous p, sur cet état étiqueté, pas les états inconnus. Si une politique top-K renormalise les probabilités, diviser la borne par la masse p(K), plafonner à 1; ne pas confondre avec une politique uniforme top-K.
4. Si ℓ=max(f+c)−max(f), alors |Lτ−ℓ|≤τ log n (chaque LSE dépasse son max de 0 à τ log n), donc Lτ→ℓ quand τ→0. Pour τ fini, Lτ=0 implique tous c_a=0 puisque p_a>0; si certains coûts sont non nuls, la perte peut tendre vers 0 en concentrant la masse sur les actions de coût nul, mais n'est pas exactement nulle avec logits finis. Il s'agit d'une différence importante avec la perte dure.
5. Le gradient par rapport à f_a est p_a^+−p_a = p_a(exp((c_a−Lτ)/τ)−1), où p^+ est softmax((f+c)/τ). Le signe est celui de c_a−Lτ. À logits indépendants, la descente baisse les scores des actions de coût supérieur à Lτ et augmente ceux de coût inférieur. La perte est invariante à une translation commune; une ancre de valeur reste nécessaire pour un évaluateur Jass. Elle n'est pas nécessairement convexe et n'offre aucune garantie de généralisation.

Implémenter logsumexp stabilisé, log1p/expm1 pour faibles écarts et utiliser une température exprimée dans les mêmes unités que les coûts. En pratique les débordements numériques des expm1 pour c/τ grands imposent un calcul log-espace.

## Contrôle synthétique
20 000 états, 99 589 actions, 21 223 argmax avec égalités incluses, 400 000 contrôles de queue, 21 223 contrôles de saturation de la borne. Seed 24122026, n 1–9, τ dans {0,25;0,5;1;2;4}, epsilon 0–2, Q entier −10..10, score prédit bruité. Zéro violation numérique à tolérance 10⁻⁸. Borne adaptative plus serrée dans 18 896/21 223 argmax; égale dans 2 327; jamais plus large. Excès moyen au-dessus du coût réel 3,877 (majorant simple Lτ+τlog n) contre 2,027 (adaptation à p_a), sur distribution artificielle uniquement. Ce n'est pas un gain de force ni de calcul.

## Pilote futur sur PC JF
Ajouter comme variante **préenregistrée** au pilote chap12 (ne pas remplacer le baseline valeur) : perte dure décisionnelle vs lisse à température fixée sur validation, puis hybride avec ancre de valeur. Même corpus et labels, mêmes seeds, split par famille de partie, mêmes budgets et nombre d'updates. Mesurer regret greedy, calibration de la queue sous politique stochastique et Elo à budget identique. Pour labels incertains n'utiliser que bornes certifiées; valeurs Scan sélectives ne sont pas bornes exactes. Pas de nouveau training cloud et pas de changement poids/production; tournoi NMP continue séparément.

## Reproduction
[Source JS](40-smooth-regret.js), résultat:
```json
{
  "states": 20000,
  "actions": 99589,
  "greedy_checks": 21223,
  "tail_checks": 400000,
  "violations": 0,
  "greedy_bound_tighter": 18896,
  "greedy_bound_equal": 2327,
  "greedy_bound_wider": 0,
  "mean_greedy_gap_log_n": 3.8772029490557967,
  "mean_greedy_gap_adaptive": 2.0269080338943377,
  "mean_expected_slack": 1.4191960946383855,
  "extremal_checks": 21223
}
```
