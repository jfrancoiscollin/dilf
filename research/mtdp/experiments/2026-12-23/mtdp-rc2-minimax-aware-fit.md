# MTDP — apprentissage minimax à deux plis + rafles obligatoires

26 décembre. Après le rejet du 256k MIX50 (−114 Elo), la comparaison native montre que le regret statique n'est pas le regret après recherche. Test : remplacer l'enfant immédiat par la valeur minimax d'un arbre exhaustif à deux plis prolongé des captures obligatoires jusqu'à une position calme. Sur arbre fini fixe et feuilles affines en poids, min/max sont affine par morceaux, gradient égal à celui de la feuille active hors frontières de tie ; recalcul de feuille à chaque pas, finite differences au point intérieur vérifiées. Inférence native reste arrondie et par morceaux ; le surrogate non arrondi est utilisé pour les gradients. Ceci n'est pas un gradient exact de la recherche sélective RC2. Historiques natifs rejoués, toutes actions/réponses légales vérifiées. 723 train/127 validation, 72 691 feuilles calmes, 8 687 actions, 20 racines exclues (terminal dans arbre). Ancien test entièrement absent. 134036 WDL train,19082 val. 124078 coordonnées train-only. 4 bras (statique/minimax × lambda .25/.50) ×3 seeds, 600 Adam, LR.001, L2 .02, ancre RMS de logit .08, ε10cp, temp.25. Douze exports authentifiés, exact-fold, parité native sur 24 FEN.

Critère préenregistré avant lecture du gate : recherche native 80k exact, max depth12, TT froide et historique, 127 racines validation, NLL WDL<=A, regret brut/clipped<=A dont un strict, sélection min brut puis clipped puis nom. 1651 recherches ; évaluation référencée aux labels A H8 (biais professeur, pas Elo). Résultat : **aucun candidat éligible**.

| Modèle | NLL | regret natif brut cp | tronqué cp | optima/127 |
|---|---:|---:|---:|---:|
| A | 0.27003 | 3.33 | 2.05 | 85 |
| STATIC25-20270182 | 0.26421 | 5.29 | 2.15 | 81 |
| STATIC25-20270183 | 0.26233 | 4.62 | 2.27 | 79 |
| STATIC25-20270184 | 0.26212 | 5.59 | 2.66 | 78 |
| TREE25-20270182 | 0.26176 | 5.52 | 2.36 | 78 |
| TREE25-20270183 | 0.26017 | 6.46 | 2.72 | 74 |
| TREE25-20270184 | 0.26008 | 3.70 | 1.84 | 85 |
| STATIC50-20270182 | 0.26938 | 6.85 | 3.01 | 70 |
| STATIC50-20270183 | 0.26785 | 7.92 | 3.32 | 67 |
| STATIC50-20270184 | 0.26738 | 6.41 | 3.21 | 65 |
| TREE50-20270182 | 0.26256 | 6.46 | 2.78 | 78 |
| TREE50-20270183 | 0.26098 | 4.95 | 2.06 | 84 |
| TREE50-20270184 | 0.26074 | 5.76 | 2.75 | 74 |

TREE25-20270184 : même 85 optima que A, clipped 2.047→1.843 (−10 %), brut3.331→3.701 (+11.1%), NLL .2700→.2601. Signal partiel mais ne franchit pas le seuil ; pas de tournoi ni promotion. Ne pas choisir ce modèle a posteriori au vu d'un seul indicateur.

Suite : enseignant Scan 3.1 indépendant (sans livre ni tablebase, budget 50k/200k nœuds, historique restauré, toutes les actions), sur mêmes racines train/validation sans ancien test, regrouper selon stabilité entre budgets, en particulier désaccords ≥50cp sur coups tranquilles intermédiaires/finales. Ne pas utiliser Scan comme oracle absolu ; vérifier la cohérence des labels et tester la force sur nouvelles ouvertures. Aucun changement de champion.
