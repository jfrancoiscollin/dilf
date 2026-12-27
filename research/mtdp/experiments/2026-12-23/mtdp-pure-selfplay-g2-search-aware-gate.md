# G2 auto-apprentissage search-aware — qualification du premier jumeau
Protocole fixé avant résultats : [mtdp-pure-selfplay-g2-search-aware-protocol.md](mtdp-pure-selfplay-g2-search-aware-protocol.md). Uniquement les données et le modèle G2 de la lignée autonome.

960 racines, 382 194 186 nœuds de recherche H4/6/8 conservatrice avec G2 lui-même; 480 train / 123 val numériques (196 forcées, 161 terminal/mate/cap). Arbres H2 avec fermeture des rafles : 456 train / 121 val, 55 685 lectures de feuilles complètes et 10 028 lectures de témoins fixes (−82,0% nombre de feuilles; ce n'est pas un gain de temps end-to-end mesuré). 6 351 actions. Aucun chevauchement de clés de racines/feuilles avec les holdouts qui impose retrait supplémentaire. 138 228 coordonnées actives. Les six candidats ont passé parité native et certificat (aucune violation), et 847 recherches sur 121 positions ont été contrôlées indépendamment (moves, scores de référence, nœuds, hashes, stderr vides).

## Gate recherche réelle, regret centipions selon G2 conservateur H8
| Modèle | regret brut | regret clip10 | NLL native | Optima / 121 |
|---|---:|---:|---:|---:|
| G02 | 7,223 | 2,711 | 0,295680 | 74 |
| WDL301 | 8,223 | 3,273 | 0,279201 | 59 |
| MTDP301 | 6,430 | 2,628 | 0,281893 | 72 |
| WDL302 | 8,298 | 3,570 | 0,279036 | 58 |
| MTDP302 | 9,165 | 3,364 | 0,281962 | 59 |
| WDL303 | 5,413 | 2,719 | 0,278120 | 73 |
| MTDP303 | 6,669 | 3,182 | 0,280036 | 63 |

Selon le gate préenregistré, seul NATIVE10-2027060301 est éligible : brut −21,81%, clip −19,70%, NLL +0,96% vs son jumeau WDL. Ce n'est pas une amélioration systématique sur les trois graines mais un signal sélectionné en développement; pas encore un gain de force. WDL303 est un meilleur regret brut que MTDP301, mais le contraste causal porte sur la graine appariée, pas le meilleur des bras pris isolément.

## Matchs lancés
MTDP301 SHA 2bbba9b6a0a3fe8aa29350ccf39672f6623c56b3d1d12a7ba3de6c5b681d599d, WDL301 SHA 1911493732ddc7c1042304061e678adf6c1d2d4c7ddbd943132c8c6366c13205, G02 SHA ba26782c12423ccd352512b99841f19f83ad42d126e1a9697d72be1b4d471082.
1 200 parties, triangle 3×400 (MTDP/WDL, MTDP/G2, WDL/G2), 200 ouvertures nouvelles communes, seed2027060310, SHA 679eef579aa726001f4ab65980ec2d6ff9e6f61122566bec44aee9b03e25d6b3. Exclusion des traces de tous les self-plays propres, anciennes ouvertures, feuilles et enfants des arbres. 80k exact depth12, cap300, couleurs inversées, bootstrap apparié seed2027060311. Pas de professeur extérieur, ni de promotion de production. Décider G3 seulement après résultats.
