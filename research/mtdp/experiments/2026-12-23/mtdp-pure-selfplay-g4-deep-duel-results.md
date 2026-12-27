# MTDP — résultat de la seconde variante autonome et sélection G4 (27 décembre 2026)

Le triple duel de 1 200 parties, protocolé à 80k nœuds, profondeur max 12, 200 ouvertures appariées, a été audité : 24 logs, sorties, hash des modèles et binary, paires/couleurs, recalcul bootstrap par ouverture (20k). Aucun chevauchement canonique avec cinq fichiers d'ouvertures antérieurs, 2 402 810 positions d'historiques G0–G3 consultées (doublons inclus), les labels et 193 015 feuilles du protocole.

| Comparaison | V/N/D | Elo [IC95] | hors cap |
|---|---:|---|---|
| MTDP413 vs WDL413 | 166/51/183 | −14.77 [−35.74,+6.08] | −16.05 [−37.56,+4.45] |
| MTDP413 vs G03 | 177/54/169 | +6.95 [−13.90,+27.85] | +4.45 [−16.94,+26.78] |
| WDL413 vs G03 | 185/63/152 | +28.73 [+9.56,+48.08] | +29.93 [+10.86,+50.11] |

Le regret stable de développement baisse pour les trois jumeaux MTDP, mais il n'y a **aucun gain Elo spécifique démontré**. Ne pas agréger à la première recette comme réplication identique. Le WDL continué (même G03 initial, données strictement autonomes) est le seul candidat avec gain positif établi contre G03 ; le strict-zéro G4 reste non concluant (+2.61).

G04 = WDL413, SHA256 `46b795b64af12b5c09c41bbc11a4525bfe321563e46e92b74af00bf42f934652`, parent G03. Source de sélection `verified-statistics.json` SHA256 `a534e556cbf519d94f723bcbf09624393df71a3ef2f0148f4b02ed05d6762701`. Self-play G4 512k lancé, 8 shards ×64k, 8k nœuds, 10% exploration décroissante, audit natif automatique. Aucun corpus externe, aucune modification du champion.

## Diagnostic avant de répéter la perte
Les sources RC2 confirment les seuils dépendant de l'évaluation statique RFP/NMP (et razoring). Sur un panel de 128 positions G3 validation issues de parties distinctes des 600 labels précédents, exclure clés communes des racines, alternatives, feuilles, duels. 48 autres racines scellées pour une éventuelle calibration séparée. Référence G03 gelée H8/H10 tous coups, optimum commun, exclusion terminal/mate/cap/instable uniquement pour ce diagnostic. Comparer les jumeaux à profondeur effectivement complétée 8, limite 1.6M, TT vidée, normal (0), NMP/RFP/razoring off seulement (3), version moins sélective (2). Log de nœuds, scores, coups, cutoffs, null probes/cutoffs, réductions, qnodes, eval_calls, TT. Interaction = (regret MTDP−WDL normal) − (regret MTDP−WDL ablation), bootstrap par partie (une racine par partie), conditionnel au commun valide. Si effet absent ou incertain, investiguer cible backed-up G03 plutôt que multiplier les données à l'identique. Pas de filtrage qualité ni de surinterprétation de l'Elo. 
