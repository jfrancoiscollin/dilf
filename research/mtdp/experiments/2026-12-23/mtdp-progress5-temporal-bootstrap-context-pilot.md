# 28 décembre 2026, 08h36 — Enrichir les cibles par la trajectoire effectivement jouée

Au lieu de sélectionner encore des positions jugées rares ou surprenantes, exploiter la trajectoire autonome pour enrichir la cible de chaque position du nouveau self-play. Le résidu et l'incertitude statique n'ont pas donné de gain natif ; ici, on change l'information de la cible, pas la sélection.

## Définition fixée avant entraînement
Soit Y dans [0,1] le score terminal vu des Noirs (WDL), V(s)=sigmoid(score natif G5 en POV Noirs /100), gelé avant l'apprentissage. Pour une position à t :
- WDL : cible Y.
- ROOT : 0,7Y + 0,3V(s_t), témoin d'auto-distillation statique.
- FUTURE : 0,7Y + 0,3[0,4V(s_{t+1}) + 0,3V(s_{t+2}) + 0,2V(s_{t+4}) + 0,1V(s_{t+8})].
- Pour une partie résolue qui se termine avant un horizon, V futur est remplacé par le résultat terminal connu. Pour une partie censurée/cap, ne pas introduire de nouvelle cible : chacun conserve son WDL baseline. Les 5 930 parties retenues ici sont toutes résolues, aucune censurée.

Ce n'est pas une valeur minimax ni une preuve que l'information future est disponible à l'inférence. Les cibles sont construites a posteriori et les poids appris ne reçoivent que les mêmes features de la position courante. Aucun modèle ou donnée externe, pas de nouveau self-play, aucune utilisation de l'ensemble test ou validation pour fabriquer les cibles. ROOT contrôle l'effet de simple auto-distillation ; FUTURE teste spécifiquement la temporalité.

## Données et audit
Même corpus propre 532 623 positions (389 302 historiques WDL inchangées +143 321 nouvelles, 5 930 parties). Toutes les lignes nouvelles vérifiées octet par octet contre leurs propres JNNW et FEN/rejeu de trace. Toutes les positions des parties admises disjointes de l'union 851 804 clés des historiques de validation/test. 427 667 états futurs distincts ou racines, scorés par le G5 gelé. Une évaluation native indépendante reproduit le fichier à l'octet et un deuxième parseur réassocie toutes les positions/horizons puis reconstruit les deux cibles float32 exactement. À horizons 1/2/4/8, substituts terminaux 1 393/2 801/5 659/11 332. Aucun cap conservé dans la partie enrichie.

Corrélation descriptive avec Y (MSE, 143 321 lignes) : contexte ROOT .07258272 ; FUTURE .06544381 (−9,84 %). Écart −.00713891, bootstrap par partie IC95 [−.00747456;−.00678860], moyenne jeu-égal −.00677828. Cette baisse est attendue en se rapprochant du résultat terminal et n'est pas une preuve d'amélioration de la prédiction de la position courante, ni de force. À .30, le changement absolu moyen de cible vaut .0495476 pour ROOT et .0473182 pour FUTURE.

SHA préparation 39ec783763176746bc6c7682e35ab667dd0abf971682f1e4767ca7237bb01ce4, vérification 8b9b3c4e078b9dc2862fd976f76b4bb74de82abd26c16fb7f979b5c836d601f0. Train 1d3bd43d6e272a5dae77bc3f8fc795a99bde0b0f39d3272000229f8f9fde4bed, features dce1c7cf34c8ef4e0a08738f8f17f29bd02d2da800bcb926a133b233d9c67ebd, cibles ROOT 54b83a4996b69f999cc49f196cde2d8731afca54e517d4a8f4afa8415018cd88, FUTURE 76e6eed72b6d16b450a0835c7c7396e7879e8c0c6f4bc329c7900c79292bdd67.

## Test natif mis en file
Trois fits à partir des mêmes poids G5 propres gelés, initialisation fichier sans changement du centre du prior (zéro), L2=1e-4, gtol1e-4, max800 itérations, configuration identique ; différences exclusivement de cible. Mesurer convergence et coût. 2 000 parties, 200 paires/400 parties par contraste, 80k/D12 cap300, ouvertures fraîches seed2027060729. Contrastes primaires FUTURE–ROOT et FUTURE–WDL ; secondaires ROOT–WDL, FUTURE–G5, WDL–G5. Exiger confirmation indépendante si gain, sans promotion de production. Pipeline conditionné à la fin de la réplication en cours, une seule tâche lourde à la fois.
