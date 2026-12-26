# 26 décembre 2026 — RC2, pilote 256 000 positions (PC)

## Génération et contrôle

Run interrompu lors du redémarrage Windows Update de 01h09 ; traces partielles conservées, reprise des mêmes 8 graines/protocole à 08h49. Génération puis audit, étiquetage et fit achevés 10h08. RC2 développeur 037f8edd52c034edc7748bff5f0d65e63125bce4, CURRICULUM SHA256 319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1 inchangé. 8×32 000 positions, seeds 2027016002–09, 12 plies ouverture aléatoire, 80 000 nœuds par coup, sans exploration ultérieure. 8 218 parties (719 censurées au cap), 1 213 081 demi-coups rejoués, 92 225 363 865 nœuds. WDL 98 940 V/58 424 N/98 636 D sur les 256 000 positions. Aucun corpus ni poids privés publiés. 

Après dédoublonnage par position canonique couleur/rotation et séparation des parties, exclusion des anciens jeux de validation/test, et exclusion robuste des jeux antérieurs pour le nouveau test/validation :
- apprentissage 134 036 positions (4 402 parties), validation 19 082 (639), test verrouillé 20 544 (702).
- labels H4/6/8 exhaustifs par coup légal sur 1 600 racines score-blind, 344 forcées, 257 terminales/mate/cap exclues ; 741/129/129 racines numériques complètes, 473 394 983 nodes.
- 118 754 paramètres actifs (uniquement colonnes d'apprentissage), 9 fits, 3 graines × WDL, MIX25, MIX50. Adam 1200 pas, batch256 WDL/32 regret, LR .0015 L2 ancre .008, ε10cp, temp .25 pion. Parité native exacte (24 positions par modèle), symétrie exact-fold, hashes des neuf modèles et des six fichiers labels vérifiés.

## Résultat

Sélection préenregistrée : minimiser regret brut en validation sous les 3 conditions amélioration NLL WDL large, regret brut, et clipped <= référence. Sélection MIX50-20270163, SHA f64885b39fe51d4eeab1f35b28c181715d37822b390c389982d4d3fe84954890. Validation 19 082 positions/129 racines : NLL .270031→.258914 ; regret brut 46.783→31.033 cp ; clipped 5.592→5.019 cp. Test indépendant consulté uniquement pour A et candidat sélectionné :

| Metric | A | Challenger | Réduction |
|---|---:|---:|---:|
| NLL WDL sur 20 544 positions | 0.255505 | 0.238713 | 6.57 % |
| Regret brut cp 129 racines | 69.441 | 54.814 | 21.06 % |
| Regret tronqué cp | 7.315 | 6.473 | 11.52 % |
| Choix optimal | 15.76 % | 22.09 % | — |

Gain des diagnostics statiques, pas du jeu. Les trois précédents duels de poids ont été négatifs (−86, −41, −12 Elo). Prochain test 400 parties à 80k nœuds, 200 nouvelles ouvertures appariées, seed 20270171, exclusion des 3 corpus antérieurs/nouveau et enfants H4/6/8 et 600 anciennes ouvertures. Aucun changement de champion. Si le test Elo échoue, comprendre l'écart entraînement/recherche avant d'augmenter de nouveau le volume. Critère JF : x5 informatif plutôt que quantité redondante, diversité, erreurs tranquilles milieu/finale, validation de chaque palier.

Trace manifeste entrée 286cb02278eb9eed834ce38f1604e6cbf0475e6c4c556d1bcbde3c250571828f, rapport fit SHA256 329fa2f3e5c64ae2b1b1d8fa6b193b75ecff4262eb108d528978e6f5bd56a1af.
