# Triangle G2 autonome — résultat et décision G3, 27 décembre 10h30
Les 1 200 parties (3×400, 200 ouvertures communes nouvelles, rôles couleur inversés, 80k exact depth12, cap300) sont terminées. Les 24 fichiers, sorties, SHA poids/ouvertures, couleurs/IDs, nœuds, résultats, zéro stderr ont été vérifiés indépendamment. Bootstrap par paire 20k seed2027060311.

| Match | V/N/D | score | ΔElo | IC95 apparié | hors paires cap |
|---|---:|---:|---:|---:|---:|
| MTDP301 vs jumeau WDL301 | 165/51/184 | 47,625% | −16,52 | [−39,25;+6,08] | −12,74 [−35,60;+10,01], 191 paires |
| MTDP301 vs G2 | 206/58/136 | 58,75% | +61,43 | [+40,13;+83,20] | +62,12 [+40,27;+84,48], 195 paires |
| WDL301 vs G2 | 201/52/147 | 56,75% | +47,19 | [+24,36;+71,34] | +47,51 [+24,09;+71,36], 195 paires |

Le gain des deux modèles vs G2 est établi sur ce protocole; le gain spécifique de MTDP vs WDL ne l'est pas. Les rapports d'Elo du triangle ne sont pas transitifs exactement pour ce nombre de parties, même pool : le résultat direct MTDP/WDL est le critère du contraste objectif. Ne pas conclure que MTDP est universellement inférieur, ni que sa supériorité est démontrée parce que son écart à G2 est numériquement plus grand. Le proxy regret et le match différent sont instructifs. L'objectif MTDP devra explorer une interaction plus fidèle avec la recherche profonde, sans introduire d'enseignant externe.

## Décision de lignée G3
WDL301 (SHA 1911493732ddc7c1042304061e678adf6c1d2d4c7ddbd943132c8c6366c13205) choisi provisoirement comme G03, parent G02 SHA ba26782c12423ccd352512b99841f19f83ad42d126e1a9697d72be1b4d471082. Entraîné sur 176596 positions strictement propres, initialisation G02 et objectif WDL uniquement. Aucun poids, position ou cible de Scan/Curriculum. G3 génère 256 000 positions (8×32k, 4 workers max, 8k nœuds / 10% epsilon décroissant sur 60 plies, graines 2027060300–307; conserver budget comparable), vérification automatique ensuite. La progression G3 et les données de G3 ne constituent pas une preuve de l'objectif MTDP. Aucun changement de production.
 
En parallèle, réplication isolée MTDP301 vs WDL301, 400 nouvelles parties/200 nouvelles ouvertures appariées seed2027060312, exclusion de toutes anciennes ouvertures et des positions/feuilles de la lignée G0-G2. 4 workers. Ce test n'influence pas les 256k de G3, déjà lancées, et servira à déterminer la direction de recherche G4. Sur le PC, le prochain palier de volume est 512k/G4 sous condition de progression, puis 1M.
