# Premier duel de la lignée autonome G1 contre G0 — 27 décembre 2026

Le protocole et les résultats de G0→G1 sont dans [mtdp-pure-selfplay-g0-g1.md](mtdp-pure-selfplay-g0-g1.md). Aucun modèle, poids, échantillon ou cible externe.

## Résultat apparié
100 ouvertures inédites légales aléatoires (graine 2027060200) rejouées en inversant les couleurs, 200 parties, 80 000 nœuds maximum par coup, profondeur maximum 12, 300 plies cap. G1 remporte **199 parties sur 200** : 199V/0N/1D, score 99,5 %, 99% avec les Blancs et 100% avec les Noirs. 14 177 coups, 410 969 369 nœuds, zéro cap. Score bootstrap par ouverture (20 000 réplications) IC95 [98,5%;100%]. Différence Elo descriptive +919,5, borne inférieure bootstrap +726,9; borne supérieure non finie lorsque le score bootstrap atteint 100%, ne pas interpréter le clipping numérique comme une borne statistique. La différence mesure la force relative à un évaluateur nul, en aucun cas la proximité avec CURRICULUM ou Scan.

Vérification indépendante des 4 journaux (SHA, exits 0, stderr vide), 100 ouvertures et 200 clés paire/couleur uniques, hashes G0/G1; zéro cap. G1 a 89 128 coefficients non nuls, SHA d2703ebcb695d7e94bfd7a486d49e85ee2d0db4dc5688324ecea778c33fde9c8. G0 entièrement nul SHA a9ce7e821c05f822f6a1f7008c118eabdd0194bff556590bfe124066f2dc1481.

## Suite réellement lancée
G1 génère maintenant ses propres 128 000 positions (8 lots de 16k, 4 workers max, 8k nœuds, epsilon 10% décroissant sur 60 plies, graines 2027060100–107). Le parent de la génération a été vérifié SHA strictement égal à G1. Une boucle de supervision enchaîne audit → entraînement G2 sur la lignée propre cumulée → 200 parties G2/G1 appariées → génération suivante s'il n'y a pas de recul observé. Examiner les résultats et le biais de sélection avant la suite ; aucun filtre qualité, pas de promotion de production. Une perte MTDP search-aware devra ensuite être comparée à une jumelle WDL sur les mêmes propres arbres et parties, sans professeurs externes.
