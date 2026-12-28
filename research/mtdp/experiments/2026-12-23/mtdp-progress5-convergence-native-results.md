# 28 décembre 2026, 08h — Convergence à corpus fixe, résultats natifs vérifiés

La convergence mathématique sur les 389 302 positions propres de G5 a été atteinte avec 103 itérations supplémentaires (4 min) ou 486 depuis zéro (19 min). Les deux améliorent très légèrement l'objectif d'entraînement ; aucune amélioration de log-loss ni Brier statistiquement établie sur les 11 147 positions scellées/567 parties. **L'épreuve décisive est le jeu réel.** Aucun changement de données, cible, pénalité ou moteur.

| Duel | V/N/D | Elo [IC95%] | Hors paires plafonnées |
|---|---:|---:|---:|
| RESTART400–G5 | 183/53/164 | +16,52 [−5,21; +38,37] | +16,56 [−5,52; +38,76] |
| ZERO800–G5 | 183/54/163 | +17,39 [−1,74; +37,49] | +15,64 [−4,60; +35,97] |
| RESTART400–ZERO800 | 161/58/181 | −17,39 [−36,62; +1,74] | −17,39 [−36,71; +1,83] |

200 paires/400 parties par contraste, couleurs inversées, 80k/D12 cap300, graine2027060725, pool 23a95fd0acccc8d8c8858b9fb697dcf4eb6dd83a535f487159a485e0e25a3b07. Vérification indépendante : 18 806 492 lignes de traces, 35 pools antérieurs, 120 185 positions annotées, 9 641 traces rollout ; SHA fd59d6c946762f0963fc7ef4671b520a4b36fde6c938910d67a951adfa1cbc6a. Fit 6beeef907becf21296803589c72d011c2c9a7d5dd8b9ebb93904d4c3ae48d114 ; données 51274efa1c3023e726a88f6dd7eeb4c84b4aaf98b8450643777d5808365519b1. Deux signaux favorables proches du seuil, mais tous les intervalles comprennent zéro. Les comparaisons entre trois modèles sur une même distribution de départ ne sont pas transitives arithmétiquement. Pas de promotion.

## Prochaines étapes
1. Le pilote de régularisation (objectif L2 1e-5 et 1e-3, même G5 propre au départ, corpus identique, référence 1e-4 convergée) s'est déclenché. 08h : premier fit en cours ; même gtol1e-4, max800, 1 200 parties prévues, seed2027060726.
2. **Réplication de convergence** mise en file après vérification de cette série : 400 nouvelles paires / 800 parties par contraste, seed2027060727, 2 400 parties nouvelles ; comparaison primaire ZERO800–G5, secondaires RESTART400–G5 et RESTART400–ZERO800 ; résultats indépendants puis agrégation par paire sur 1 200 parties par contraste. Ne pas adopter sur un seul résultat nominal positif. Aucun nouveau self-play produit pour ces essais, aucun modèle externe utilisé.
