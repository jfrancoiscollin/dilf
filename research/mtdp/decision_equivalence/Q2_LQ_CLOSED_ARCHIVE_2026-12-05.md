# Q2 · Témoins L/Q sur l'archive close des deux arènes

Diagnostic **rétrospectif et sans lecture de scores**, sur les mêmes 38
positions calmes (374 coups légaux, 31 parties sources) que le diagnostic
relatif à l'action. Les 38 reçus à 10 000 nœuds ont servi à établir les
propriétaires. L'exporteur E/L/LCB/Q existant a régénéré les catalogues
complets à partir des FEN avec les [règles épinglées](https://github.com/jfrancoiscollin/draught-master/tree/0e5189fbb251bf5eaf2e613d0f878bb17c740311),
sans appel de recherche ou d'évaluation. Les 374 identités de coups retrouvées
correspondent exactement aux identités archivées.

| Contrôle d'état | Signatures distinctes / 38 | Paires de FEN aux propriétaires disjoints et au même catalogue légal | Positions couvertes / 38 | Coups dans ces positions / 374 | Dont coups couverts entre arènes |
|---|---:|---:|---:|---:|---:|
| E : état exact | 38 | 0 | 0 | 0 | 0 |
| L : catalogue légal complet | 34 | 5 | 7 | 67 | 33 |
| LCB : L + effectif et bloqueurs | 35 | 4 | 5 | 49 | 33 |
| Q : structure des pions, cas calme | 38 | 0 | 0 | 0 | 0 |

Une position est comptée une seule fois quel que soit le nombre de correspondances.
Aucune des paires en collision ne possède de catalogue légal différent sur ce panel.
L couvre 17,91 % des coups et LCB 13,10 %, mais ce sont des correspondances à
l'échelle de la position **entière**. À l'échelle d'un coup, le motif relatif
de rayon 1 retrouve 301/374 actions (80,48 %) et le rayon 2, 101/374
(27,01 %). Les unités de correspondance diffèrent : ce gain descriptif de
couverture ne vaut ni transfert légal de tous les coups ni gain de qualité.
L'absence de correspondances de Q ne se généralise pas au-delà du panel.
Aucun meilleur coup, regret ou gain de calcul n'est estimé.

## Décision pour le test indépendant

Les deux arènes sont closes et réservées : aucune réutilisation comme cohorte
D1 indépendante, aucun réglage de signature ou de seuil à partir de ce rapport.
L'événement candidat uDIrrl1c reste en quarantaine : 145 parties rejouables
sur 152, mais la preuve de réutilisation des données et la couverture historique
restent à établir. Les [termes publics](https://lidraughts.org/terms-of-service)
ne constituent pas à eux seuls un reçu d'autorisation associé à ce jeu de données.
Voir [rejeu](../FRESH_uDIrrl1c_ADMISSION_EVIDENCE_2026-11-25.md),
[preuve de provenance et termes](../FRESH_MEMBERSHIP_EVIDENCE_2026-11-25.md)
et [porte d'admission](INDEPENDENT_CORPUS_PROVENANCE_GATE.md).
Pour la prochaine mesure, préférer des parties originales avec provenance et
droit d'usage explicites, par exemple un corpus autojoué nouveau et propre au
projet. Geler les identifiants, ouvertures, trajectoires, exclusions et partitions
avant les scores ; comparer ensuite meilleur coup à optimum multiple, regret et
couverture, avec une analyse par partie. Un corpus autojoué ne validerait pas
la généralisation aux humains sans test distinct.

## Reproduction

Depuis la branche, ajouter les règles épinglées à PYTHONPATH avec la racine
du dépôt. Exécuter :

```sh
python -m research.mtdp.decision_equivalence.lq_archive_control
```

[Reçu](../validation/q2-lq-closed-archive-2026-12-05.json), SHA-256
`2f99c31bfe1f3f4909c089b8664267919eb66d67b39ddd0278bfdf9ab7490de5`.
La sortie est identique avec les graines de hachage par défaut et 731.
