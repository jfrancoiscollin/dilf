# 45 — Réentraînement sur RC2 : protocole à préparer

24 décembre 2026. RC2 améliore la recherche à poids CURRICULUM inchangés. Le benchmark direct vs Scan est un point de départ, et non une prédiction d'un gain par addition d'Elo entre adversaires. Les anciens poids ont été ajustés dans un régime de recherche/paramétrisation différent. Hypothèse à tester : la nouvelle recherche produit une distribution de positions et de décisions différente, et une cible d'apprentissage ajustée peut améliorer la force.

## Contrôles

- Geler RC2, SHA des poids CURRICULUM, mêmes ouvertures et mémoire/temps/threads. Ne pas modifier le moteur pendant l'ablation.
- Constituer un corpus self-play RC2 sur le PC de JF lorsqu'il sera disponible. Trajectoires, décisions, scores des candidats, budget, seed, profondeur et terminalité enregistrés ; séparer jeu/train/validation/test par partie et ouvertures, pas par position seule. Corpus et paramètres gelés avant comparaison.
- Distinguer quatre bras : (A) CURRICULUM gelé ; (B) réentraînement de la valeur sur données RC2 ; (C) cible décisionnelle de regret/équivalence MTDP ; (D) perte combinée valeur + regret. Budgets d'entraînement et de génération égaux ; au moins 3 seeds, même architecture de poids dans tous les bras ; mesurer calibration, dégradation des décisions et taux d'erreurs tactiques par phase.
- Utiliser en diagnostic les pivots de défaites de RC2 contre Scan, comparés à témoins de phase/matériel et profondeur. Ne jamais entraîner sur un holdout de mesure de force.
- Gate de force : chaque nouveau candidat contre A à cadence fixe et ouvertures appariées inédites ; promotion seulement après validation indépendante, puis duel contre Scan dans le même protocole. Les trois pertes d'apprentissage sont à spécifier avant tout calcul. Aucune conclusion de force extrapolée d'une meilleure perte d'entraînement.

Aucun entraînement ni changement des poids n'a été exécuté ; le tournoi de référence RC2–Scan reste en cours. Voir chapitres 40 et 42 pour les résultats mathématiques.
