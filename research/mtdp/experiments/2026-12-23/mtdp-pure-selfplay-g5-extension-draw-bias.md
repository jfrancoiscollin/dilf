# MTDP autonome — deuxième extension G5, plateau et biais de rétention des nulles (27 déc. 17h09)

## Corpus et sélection
G05 WDL fixe SHA f5b7015116f48670723f7a4e8542ea45c2fafba58692f209a479e7f9df2067ce, aucun poids/professeur/partie externe. 8×128k, 8k nœuds/coup, graines 2027060690–97, exploration 10 % décroissante; 1 024 000 positions, 35 447 parties, 632 plafonds censurés, 4 285 916 plies légalement rejoués, 32 600 601 992 nœuds. WDL brut 421 533 V/184 955 N/417 512 D; 561 954 train, 78 676 validation, 79 285 test retenus; 1 718 533 positions propres cumulées train (g6 d'extension 561954, g5 563746, g4 278755, g3 138366, g2 69902, g1 69900, g0 35910). Pas de génération G06 adoptée; dataset index6 distinct.
Même G05 init, graine2027060612, Adam LR .001, L2delta .002, batch512, checkpoints4800 mêmes updates et7200 exposition approximativement égale. Native NLL validation G05 .22708671, WDL4800 .22221944, WDL7200 .22224134; sélection préspécifiée 4800, SHA cf8d6c0b6785f3744a6265fcf2073f00acaf0dca4eb0155d56d0f9c364171506. Parité native exacte. NLL diminue de 2,14%, ne garantit pas la force.

## Duels vérifiés, même pool indépendant de 200 ouvertures par contraste
80k nœuds exacts, D12, max300 plies, couleurs inversées, pairs bootstrap20k. Toutes empreintes des fichiers bruts/audités/poids/duels vérifiées; ouverture canonique disjointe de 13 301 551 lignes traces, 11 anciens pools et 88 739 labels.
| Candidat vs référence | V-N-D | Elo [IC95%] | hors paire plafonnée |
|---|---:|---:|---:|
| extension vs G05 | 172-56-172 | 0 [−20,87;+20,87] | +1,85 [−20,35;+23,13] 188 paires |
| extension vs première WDL | 178-50-172 | +5,21 [−14,77;+24,36] | +10,92 [−9,10;+31,01] 191 |
| première WDL vs G05 | 177-45-178 | −0,87 [−20,87;+19,13] | +2,74 [−17,39;+23,81] 190 |
Total 1 200 parties, contrastes distincts; ne pas les additionner en un Elo unique. Première extension avait +5,21 [−8,69;+19,13] sur 800 parties. Deuxième ne démontre ni progrès sur G05, ni bénéfice supplémentaire à volume augmenté. Deux paliers comparables sans gain confirmé rendent le plateau plausible (pas démonstration d'absence de petits gains). G05 inchangé, pas de filtrage qualité non validé.

## Biais mécanique de représentation
Le split disjoint utilise les états canoniques de **parties entières**, pas seulement les positions échantillonnées; un recouvrement exclut toute partie, puis déduplication et suppression des collisions entre corpus. Décrire ce biais sans interpréter les nulles comme moins utiles. 2 352 000 positions brutes des seuls shards train G0–G5+extension; 432 958 nul (18,408 %); après audit/cumul, 107 399 / 1 718 533 (6,249 %). G5 premier train 18,685→6,912 %, extension 18,451→6,309 %. Extension validation 17,221→0,866 %, test 16,569→0,999 % (consultation agrégée descriptive, aucune utilisation des labels test pour fit/sélection). Cela limite fortement interprétation NLL sur validation, pas une preuve de cause de plateau.
| Phase | brut train W/D/L (-1,0,+1) | cumul train -1,0,+1 |
|---|---|---|
| début >24 pièces | 287518,69561,288159 | 257524,22598,257954 |
| milieu 13–24 | 367826,87414,369155 | 330407,27836,331489 |
| finale ≤12 | 300634,275983,305750 | 214919,56965,218841 |

## Pilote apparié préspécifié en cours (correction distribution, pas scoring)
Contre-factuel: même corpus strict 1 718 533, mêmes poids G05, graine2027060612, mêmes batch indices, 4800 updates. Pondération fixe par phase et résultat w(p,y)=P_brut_train(y|p)/P_audité_train(y|p). Toutes fréquences brutes viennent des shards train propres uniquement. Poids moyens1 sur train, aucun choix de cible 1/3, aucun ajout/retrait de positions, aucun professeur. (début 0.9310/2.5670/0.9316; milieu 0.9314/2.6274/0.9317; finale 0.7780/2.6944/0.7770). Perte WDL pondérée + même L2; un seul checkpoint 4800, pas de réajustement sur validation ni test. Contrôle gradient différences finies, parité native ≤1cp et repli si erreur. Comparer à témoin non pondéré exact WDL4800 et G05 dans triangle 1200 parties, nouveau pool graine2027060670, exclure historiques comme avant; coût identique. Un gain direct vs témoin ET G05 répliqué est nécessaire avant toute adoption; autrement pas de promotion. Un test de pondération à partir de la distribution réellement générée est distinct d'un filtre de qualité. Scoring stratégique toujours descriptif, preuves et couverture nécessaires avant expérience à volume égal. 

Fichiers locaux: pure-mtdp/gen-05-extension manifest SHA cacca788601d598e84ab5ef33e9bea55bf772452b5b580d425b840669cfb7ab5; audit 32374a51dfaed1447396a2cec1d6bd808ed5beb11e5ade8666f6d4d93dc16e13; cumul train 4bb733e8b040754d9225a2ba7359929dc9c5f5f2c6b737e87c324bfe0fe38056; fit 88f431f5e779f13e44f56ea2e8e55830f5d40498c92de6421e6bef398c9d7120; pool 405f1a8d147debc9d66df5d58f164cfda7173ccd7bd79468629fefec76ac6019; verified-extension.json SHA 9b71f3cc8f0c22a2e69f5d6e5e5102d10cb2848ef25d0818cf1ff9a426f3e6a5. draw-retention-descriptive.json SHA 3f5d89bab88d5b5b20e11248cee8a0e5f1f7a11066a1229b6aee0fc4647e7a90. Scripts pure_mtdp_draw_weight_fit.py 661df07d1d2cea61ddb27071e79a21767c7ce344023d857a36309c27c2c23f34, pure_mtdp_draw_weight_duels.py d1e95bca8cabca98dbdfa02c3790f5d5043f85a9cbd2bd1d5e3effc6e346d21b, pipeline 17b6b891cec2b75e13386be5bc6a5f463fabb4a7b7c2e36cc9230f6167c6bd08. Aucun changement de production.
