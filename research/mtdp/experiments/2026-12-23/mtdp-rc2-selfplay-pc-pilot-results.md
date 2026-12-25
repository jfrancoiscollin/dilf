# MTDP — premier vrai entraînement RC2 local, résultats et suite

26 décembre 2026, 00h07 Europe/Paris. **Les 16 000 positions sont générées et authentifiées ; neuf poids candidats ont été réellement ajustés, aucun n'est promu.** Le premier fit est exploratoire, et non une mesure Elo.

## Audit du corpus
Référence [protocole](mtdp-rc2-selfplay-pc-pilot.md). Huit shards de 2 000 records, 509 parties (73 censurées par le plafond, donc non émises), **83 999 coups rejoués légalement** par le moteur, FEN et compteur identiques à chaque avant-coup, 6 357 328 411 nœuds totaux. Alignement exact JNNW/JSM2 par index, game_id/opening_id/ply, résultat côté au trait. 5 473 pertes, 5 454 gains, 5 073 nulles parmi les 16 000 records. Les traces comprennent les parties censurées. SHA256 manifeste source 6c0fbe53933de03945c987ee3083435c362fefac0254186618129e2a45facf99. Aucune position ni état individuel n'est transféré dans GitHub.

Contrôle de non-fuite : clés canonisées par rotation 180° + échange des couleurs/trait, inclut toutes les positions jouées et l'ouverture (et pas simplement les échantillons), priorité du split test > validation > train. Tout groupe de partie qui chevauche un split de priorité supérieure est retiré en entier, sans reroutage. Résultat :

| Split | Parties retenues | Records retenus | Parties exclues | Records exclus |
|---|---:|---:|---:|---:|
| Train |265|9 146|62|2 854|
| Validation |43|1 586|9|414|
| Test |57|2 000|0|0|

## Labels décisionnels
Sélection aveugle aux valeurs, seed20270112, une racine/partie, équilibrage des phases, 200 train / 40 validation / 40 test. 280 racines, 56 avec un seul coup, 42 non numériques ou incomplètes (terminal/mate/cap) exclues des comparaisons, restent **127 / 30 / 25**. Tous les coups légaux avec identités complètes de capture, labels H4/6/8 par recherche enfant 3/5/7, état/historique exact, TT froide et profondeur égale, cap1,6M, paramètres prudents sans élagages sélectifs. 97 331 583 nœuds. Pour ce pilote toutes les actions retenues sont labelisées profondément : on n'introduit pas le biais de sélection adaptative. Le teacher est le modèle de recherche prudent, pas un oracle Scan ou WDL exact.

## Apprentissage réel
Architecture PJTW v3 CURRICULUM intacte, 4 251 528 motifs par phase, 120 extras, échelle1000. Caractéristiques natives, interpolation tempo, symétrie exacte rotation/couleur, mise à jour des 7 184 coordonnées canoniques observées en train uniquement. Contrôle de reconstruction score natif 24/24 identités, erreur max0 ; différences finies des gradients OK. Les 9 fichiers de poids quantifiés ont conservé la symétrie, leurs SHA correspondent au rapport et le moteur charge les 9 sans erreur. Aucune écriture du champion. Premier essai de pipeline échec purement technique tableau non contigu, corrigé avant lecture des résultats, aucun changement de protocole.
- A : CURRICULUM gelé.
- B : BCE sur la cible WDL au parent (gain1/nulle0,5/perte0).
- C : perte décisionnelle differentiable : politique softmax des valeurs statiques enfant (perspective parent, facteur de nul du moteur), température 0,25 pion, coût c_a=min(10,r_H8(a))/10. Objectif E_p[c] ; gradient par logit p_a(c_a−E[c])/τ, pondération égale des racines.
- D : moyenne des deux.
Même 127 racines train, mêmes 32 racines par batch et 300 étapes Adam, LR0,003, L2 d'ancrage0,002, graines 20270113/14/15. Finite-difference checks, évaluation après quantification. Budget = mêmes étapes/minibatches, pas même CPU exact. Pas de tuning après accès au test. Les logos WDL utilisent la sortie linéaire en unités pion, décision utilise l'évaluation statique reproduisant l'arrondi et le scaling natifs. Mesures **statiques** à horizon de teacher H8, pas moteur en tournoi.

| Bras (moyenne 3 seeds) | NLL val | Regret moyen val (cp) | NLL test | Regret moyen test (cp) | Regret tronqué test (cp) | Optimum statique test |
|---|---:|---:|---:|---:|---:|---:|
| A gelé |0,3970|89,23|0,4099|55,20|5,960|26,00%|
| B WDL |0,4370|68,11|0,4226|58,11|6,147|23,33%|
| C regret |0,4641|64,25|0,5265|55,61|5,587|27,33%|
| D mixte |0,4187|67,41|0,4278|61,04|6,467|25,33%|

C réduit le coût tronqué de **6,26 %** sur ce test (mesure exploratoire de 25 positions), mais détériore fortement la valeur WDL et ne gagne pas en regret absolu. Les baisses de regret de validation ne se reproduisent pas nettement. Aucun candidat globalement meilleur que le champion. Les 9 poids restent des artefacts diagnostiques ; pas de tournoi ou promotion. [Code du fit](mtdp-rc2-fit-pilot.py) et [résultats individuels / SHA](mtdp-rc2-fit-pilot-results.json).

## Confirmation bornée : 64 000 positions, lancée à 00h08
Même architecture et champion, 8 producteurs × 8000, graines 2027011202..1209, 80k nœuds, mêmes paramètres. Huit processus actifs vérifiés. Même organisation train/validation/test par shard. Rejeter les groupes val/test partageant une clé canonique avec toute position observée du premier corpus ; train rejette les clés du premier val/test ; puis exclusion inter-splits par partie entière. Jusqu'à 800/160/160 racines de nouvelles parties choisies avant labels (seed 20270121), si disponibles. Refaire le même fit h4/6/8, même objectif et paramètres, nouvelles graines 20270122/23/24. Aucun réglage fondé sur le nouveau test, aucune promotion. Scripts d'audit, labels et fit préparés localement, exécution conditionnelle à la complétude, contrôle automatisé. Le modèle de production est resté CURRICULUM.
