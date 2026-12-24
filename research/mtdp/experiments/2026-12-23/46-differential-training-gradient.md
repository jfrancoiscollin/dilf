# 46 — Gradient différentiel exact pour l'apprentissage décisionnel

24 décembre 2026. Suite aux chapitres 40 et 45. L'objectif : apprendre des différences entre coups, sans recalculer/accumuler les contributions qui leur sont communes. C'est l'analogue côté apprentissage des simplifications géométriques MTDP, et non une affirmation de nouveauté scientifique.

## Contrat et identité
Soit une racine s avec actions a, scores f_a = θᵀφ_a dans une représentation de caractéristiques fixe (par exemple les motifs catégoriels de l'évaluation linéaire). La cible décisionnelle c_a ≥ 0 est fixe et la perte lisse du chapitre 40 vaut Lτ = LSEτ(f+c) − LSEτ(f). Poser p=softmax(f/τ), p⁺=softmax((f+c)/τ), d_a=p⁺_a−p_a. Alors ∑d_a=0. Pour n'importe quel vecteur de référence b, le gradient exact est :

∇θLτ = ∑_a d_a φ_a = ∑_a d_a (φ_a−b).

Choisir b=φ_a0 (une action légale de référence déterministe) annule sa contribution, et tout motif identique entre actions s'annule aussi. Si M motifs catégoriels, encoder chaque motif par une caractéristique one-hot de son état. Pour une action modifiant k indices par rapport à la référence, accumuler +d_a sur les k nouveaux indices et −d_a sur les k anciens : **2k mises à jour de gradient**, au lieu de M. Le gradient complet n'est pas nécessairement dense dans les poids. Aucun poids n'est modifié et aucune approximation de la cible ni choix du meilleur coup n'intervient. Si les features partagent des poids entre emplacements, les accumulations sont simplement fusionnées par index.

Plus généralement, pour un modèle différentiable quelconque, remplacer φ_a par ∇θf_a ; l'identité de translation reste exacte mais l'économie de calcul exige des dérivées réellement partagées. Dans Jass, figer le trait, la convention de score, la phase/interpolation et le régime de scaling ou inclure leur Jacobien exact; ne pas assimiler arbitrairement une évaluation non linéaire à θᵀφ. La perte d'ancrage de valeur garde son propre gradient, non annulé. Ne jamais omettre la contribution commune pour un objectif de valeur absolue.

## Contrôle synthétique
Distribution de test explicitement construite, 2–9 coups, 32 motifs à 64 catégories, une action de référence, chaque concurrent modifie 1–8 emplacements. 20 000 états, coûts aléatoires entiers et températures prédéfinies. Le code calcule les deux gradients sur les mêmes logits, puis compare toutes les coordonnées. Résultat :

```json
{
  "states": 20000,
  "actions": 109906,
  "full_feature_visits": 3516992,
  "delta_feature_visits": 809220,
  "delta_pairs": 404610,
  "common_motif_slots": 343816,
  "motif_slots": 640000,
  "violations": 0,
  "max_abs_error": 8.881784197001252e-16,
  "smaller": 20000,
  "equal": 0,
  "larger": 0,
  "reduction": 0.7699113333212018
}
```

3 516 992 accumulations complètes contre 809 220 différentielles : **76,99 % de mises à jour de gradient évitées**, zéro divergence au seuil 10⁻¹², erreur maximale 8,88 × 10⁻¹⁶ (arrondis). 53,7 % des emplacements de motif sont communs à tous les coups dans cette distribution. Les données sont artificielles et volontairement clairsemées, donc ni gain CPU, ni taux réel de différences, ni Elo mesurés. L'extraction initiale des motifs peut coûter M·n, et la recherche du delta peut coûter autant que les mises à jour évitées. Une optimisation utile doit exploiter les indices modifiés déjà fournis par la transition du moteur; les cas de rafle étendue peuvent justifier le gradient classique. La perte lisse, les probabilités et le coût de référence demeurent nécessaires.

## Expérience suivante
Sur un corpus de positions RC2 de self-play, instrumenter les actions candidates réellement comparées et enregistrer le nombre de features modifiées, la phase, les prises et le coût de construction des deltas. À mêmes poids, mêmes gradients et même ordre des mises à jour, comparer implémentations complète et différentielle, mesurer temps d'extraction + accumulation + optimiseur, non seulement le nombre de visites. Préenregistrer deux bras à objectif identique, ancre de valeur commune; test de gradient fini et contrôle de convergence. Ensuite seulement envisager une perte de regret combinée à l'ancre valeur et faire un vrai benchmark Elo.

Autre piste de calcul : échantillonnage importance selon norme du gradient plutôt que perte brute (cf. [Katharopoulos et Fleuret, ICML 2018](https://proceedings.mlr.press/v80/katharopoulos18a.html)). Pour des gradients par position g_i et coûts c_i>0, échantillonnage p_i avec correction g_i/(N p_i) conserve le gradient moyen; le produit temps moyen × second moment est minimisé, par Cauchy–Schwarz, par p_i ∝ ||g_i||/√c_i (support non nul, norme et coûts mesurés au même état des poids). Ce n'est pas nécessairement le minimiseur du produit temps × variance centrée; importance sampling requiert un optimiseur stochastique, et le fit L-BFGS batch d'origine doit rester le témoin. Tester la variance et le coût à objectif égal avant de retenir un changement d'optimiseur.

[Source JS](46-differential-training-gradient.js). Aucun entraînement réel ni modification de production exécuté.