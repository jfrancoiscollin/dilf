# MTDP — Contrôle de l'optimisation et interaction cible × corpus (G2)
27 décembre 2026, 20h05 (Paris). Toutes les données d'apprentissage proviennent des lignées autonomes initialisées à zéro ; aucun poids, position ou jugement de Scan ou Curriculum n'est incorporé. Les poids de production ne changent pas.

## 1. Contrôle du budget d'optimisation
Même train CTX1 : 103 772 positions canoniques (G0 35 999 + G1 67 773), SHA 05bf1058f4f584666e14298b993c08f662a743fec143b293b1fe449d9fcf96f1. Même extraction, même OOF par partie, même cible .30 (SHA d0f3a7fcf00067676bb2f135a71139b077d263aafdd9de54461e5cbadcd992e6) que le précédent essai. Réinitialisation à zéro, logistic L-BFGS, L2=1e-4, maxcor20, gtol1e-4, 400 itérations (contre 100). WDL400 SHA 6764833eca52b4a7261cd3b994dc2c6fb963ee566d41a7368cee567ee4ee6739, CTX30400 SHA 33e4b3cb75ca3f92ee7ff3a49a0f30e3e7cb48f31e3a376fc449385a01436e0c. Les deux s'arrêtent à la limite des 400 itérations, gradients infinis respectifs 0,00195854 et 0,00125251, donc **pas de convergence établie**.

200 ouvertures appariées, couleurs inversées par contraste, seed 2027060708, SHA pool 76a3a884a0194e5f7e46071ed4beca3ca8281367ebc78b17e925910f41a4200f, recherche 80k nœuds, D12, cap300, bootstrap par paire 20 000.
| Duel | V/N/D | Elo [IC95%] | Elo hors caps |
|---|---:|---:|---:|
| CTX30 400–WDL 400 | 193/48/159 | +29,60 [7,82;51,62] | +28,26 |
| CTX30 400–CTX30 100 | 198/39/163 | +30,48 [7,82;53,40] | +33,76 |
| WDL 400–WDL 100 | 191/47/162 | +25,23 [1,74;48,96] | +22,09 (IC recouvre zéro) |
| CTX30 400–G2 WDL historique | 188/55/157 | +26,98 [6,95;48,08] | +29,50 |

## 2. Contrôle de distribution du self-play
Quatrième cellule : corpus WDL historique propre G0/G1, 106 312 positions (36 002+70 310), réassemblées octet pour octet, SHA eaef8b964682040b01461e93a26ae8223f6f3f874a16b7b17ade7893a34d82d9 ; mêmes modalités 100 itérations, cible CTX30 recalculée par OOF indépendant sur ce train, SHA eea8a165b7b5ce2119200a058cfeef4ab0793894ba4e1d0e36b03355cd942851, modèle f600e15d00b769b84447719c4383120dbafc0f46dba2750ff0221960b2701929. Seed 2027060709, pool 1ea716f019c780f93dc7efc6e352e0b868ebc2e4f11a8c8ade2a1ac740fb36be, protocole de duels identique.
| Duel | V/N/D | Elo [IC95%] | Elo hors caps |
|---|---:|---:|---:|
| CTX30 corpus WDL–WDL corpus WDL | 156/60/184 | −24,36 [−44,54;−4,34] | −21,28 |
| CTX30 corpus WDL–CTX30 corpus CTX | 168/52/180 | −10,43 [−31,35;10,43] | −15,47 |
| WDL corpus CTX–WDL corpus WDL | 159/40/201 | −36,62 [−60,54;−13,03] | −37,95 |

Contraste antérieur répliqué sur corpus CTX : +55,63 [39,25;72,25] à 100 itérations. La cible a un effet dépendant de la distribution des trajectoires ; passer à 400 réduit le gain relatif mais augmente la force absolue. La différence entre contrastes est une hypothèse d'interaction, pas une estimation causale d'Elo (pools différents et distribution endogène). Les effets Elo ne sont pas additifs. Des itérations supplémentaires peuvent aussi bénéficier au WDL ; l'objectif contextuel reste supérieur sur le corpus CTX à même budget d'optimisation testé. La meilleure lignée CTX dépasse ici G2 historique, pas le champion Curriculum ni G5.

## 3. Audit et décision
2 800 parties, modèles/binaires/worker et ouvertures hachés, statistiques et bootstrap recalculés indépendamment, cibles float32 exactes recalculées sur les deux corpus, garde canonique sans recouvrement sur 14 412 505 traces historiques, 21 autres pools, 88 739 positions de labels de recherche et 9 641 traces rollouts. Rapport vérifié SHA 59475d3358d5039b5d9437f42a61408ff68f518f51407606aafbb22ec5aebb39.
La nouvelle branche CTX400 utilise son G0/G1 déjà audité (aucun ajout extérieur) et le G2 contextuel optimisé, 128 000 nouvelles positions, 8k nœuds, exploration 10 % décroissante, seeds 2027061400..1407. G3 compare CTX30/WDL à 400 itérations sur le même corpus cumulatif, contre son parent et le G3 historique. Pas d'adoption anticipée. Script d'orchestration SHA 7d50c7c779b87dfdae6780cf64b4092e9a7ac7d1d74dbb63bcdd554ceb401bac. Garde explicite de vérification avant lancement. La génération a effectivement démarré à 20h05.
