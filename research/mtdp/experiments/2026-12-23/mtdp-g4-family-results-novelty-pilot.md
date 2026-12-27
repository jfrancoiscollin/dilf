# G4 contextuel autonome — duels vérifiés, 28 décembre 2026 à 00h25

**Bilan :** +35,74 Elo face au G4 WDL historique, mais +0,87 Elo face au WDL même corpus et +0,87 face au CTX30 fixe. Le nouvel apprentissage progresse, sans démonstration isolée de l'intérêt intrinsèque du contexte enrichi. On ne promeut aucun modèle en production.

## Données et cibles

319 651 positions/12 444 parties de la même lignée véritablement from scratch, dont 144 405 positions admises G3 après génération de 256 000 positions propres. Contrôle indépendant de la provenance, ordre cumulatif, 421 760 clés holdout exclues. Validation imbriquée (5 folds extérieurs, 3 intérieurs) par génération/phase, 60 groupes : MSE sélection 0,3237000603, V1 0,3356826715, fixe 0,3421859982 ; NLL 0,2994516123 / 0,3092889625 / 0,3197729762. Delta MSE sélection−V1 -0,01198261 [-0,01311170 ; -0,01092107], sélection−fixe -0,01848594 [-0,02007271 ; -0,01676537]. Contrôle indépendant : erreur prédiction sélection 0, V1 3,55e-15, cible exacte. La sélection est admissible selon critères prédéfinis de prédiction, pas de force.

Poids initiaux nuls, L-BFGS 400, L2=.0001, gtol=.0001, même corpus et features, deux cibles contexte .70 WDL+.30 m, WDL pur. Fin à la limite itération (gradients sélection .000900421, WDL .000735357, fixe .000358110). Pas convergence certifiée.

## 2 000 parties appariées, 200 paires par comparaison

| Comparaison | V/N/D | Elo [IC95] | Sans caps |
|---|---:|---|---|
| sélection−WDL | 170/61/169 | +0,87 [-20,00 ; 21,74] | -1,89 [-24,59 ; 20,80] |
| sélection−fixe | 172/57/171 | +0,87 [-20,00 ; 21,74] | 0 [-21,39 ; 22,33] |
| sélection−parent G3 V2 | 190/48/162 | +24,36 [2,61 ; 46,31] | +19,42 [-2,77 ; 42,72] |
| sélection−G4 historique | 194/53/153 | +35,74 [14,77 ; 56,07] | +35,05 [13,79 ; 56,56] |
| WDL−parent G3 V2 | 185/56/159 | +22,62 [2,61 ; 42,78] | +25,68 [5,70 ; 45,83] |

Même 80k/D12/cap300, couleurs inversées, seed2027060716. Contrôle indépendant 16 073 143 traces, 27 pools précédents, 88 739 labels, 9 641 traces rollout ; ouverture pool SHA a1b26fc2ad1d870054e03ae3e419455d2b4fd0110ec577333be0452a1068f557. 
Rapport vérifié SHA 03cf11310d4f08002e2894ca8a6a47316a206b7189c8b0dad428f409761a708e ; fit SHA198072d6821850cd762c1963c46197b303da9bcab8be1655518bb94497d16c4d ; vérification sélection SHA65073b4971030877c2dcf299af3c3db616adfb473972efb16c668f73ae357129. Modèles sélection e418997aad07b4e49b62de7dc2d44d238fa152c1d20f5fd2652cf73f678bd513 ; WDL 9fd68b1578d836039ae35c29ab64a67ace2ec11a0332d263323b64cb3e8443a4 ; fixe 02d84ab468ded43ebc9e8f5b2362e8aedd7995a22097cc0b76b10d17be6fe220.

## Pilote Hvolume vs Hdiversité lancé à 00h30

Parent commun gelé : G4 WDL (progression confirmée même hors caps face au G3, contexte adaptatif à égalité). Les deux nouveaux lots propres NOVEL10 et NOVEL20 ont exactement 64k brutes chacun (8x8k), modèle identique deux camps, tirage légal d'ouverture 12/16/20/24, 8k nœuds par coup, décroissance exploration 60 plies ; seule variation intentionnelle epsilon10 versus epsilon20, graines fraîches distinctes (2027062500+i et 2027062600+i). Pas de transfert ni données externes. Préfixes de parties entières à coût nœuds rapproché par shard ; union des historiques holdout des deux bras et anciens holdouts, conserver même base et exactement même nombre de positions nouvelles, sélection déterministe par partie sans lire leur résultat comme critère. Mesurer fréquence/novelty de motifs et états, phase, WDL, caps, signatures contextuelles grossières ; suivre les deux fits WDL zéro L-BFGS400 et les duels natifs appariés (diversification vs standard, chacun vs parent), aucune sélection a posteriori basée sur le score. Un gain de nouveauté n'est pas une preuve de qualité. Si aucun gain décelé, préférer d'autres diversifications ciblées ou un volume plus important contrôlé, pas une escalade aveugle d'epsilon. 
