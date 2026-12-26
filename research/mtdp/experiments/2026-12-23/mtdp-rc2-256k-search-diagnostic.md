# MTDP — écart entre évaluation statique et recherche RC2

258 racines numériques complètes (129 validation + 129 test déjà consommé ; diagnostic uniquement), une par partie, historique exact rejoué. Comparaison CURRICULUM A et MIX50-20270163 B, même code et TT froide, mêmes poids authentifiés, sans livre, single-thread. Référence regret H8 évaluée par A sur tous les coups (donc favorise structurellement la reproduction du champion et ne constitue pas un oracle de force). 4 configurations (native 80k, NMP totalement off 80k, native 320k, prudente H8 cap1,6M). 2 064 recherches légales achevées au budget, aucun stderr, quatre fichiers de traces hashés. Chaque regret est max des Q de référence moins Q du coup effectivement choisi. Pas de nouveau test indépendant, pas d'inférence Elo.

| Groupe | Configuration | A regret cp | B regret cp | A/B optima sur 129 | B meilleur / pire |
|---|---|---:|---:|---:|---:|
| validation | native80 | 3.28 | 6.75 | 87/66 | 23/45 |
| validation | nmpoff80 | 5.68 | 6.57 | 77/74 | 18/31 |
| validation | native320 | 3.22 | 6.74 | 90/65 | 18/46 |
| validation | conservative8 | 0.05 | 3.46 | 128/81 | 0/47 |
| test | native80 | 5.94 | 7.26 | 75/69 | 26/37 |
| test | nmpoff80 | 4.33 | 6.32 | 82/74 | 24/34 |
| test | native320 | 5.60 | 7.33 | 78/67 | 21/41 |
| test | conservative8 | 0.00 | 4.60 | 129/74 | 0/55 |

Sur test déjà lu, l'évaluation statique B était meilleure (regret 54,81 vs69,44 cp), mais native80 B 7,26 vs5,94 cp A, 69 vs75 optima. Sur validation native80 6,75 vs3,28 et 66 vs87. NMP-off réduit l'écart validation mais l'augmente sur test; 320k ne le supprime pas. La recherche prudente H8 reproduit presque entièrement la référence de A, comme attendu ; B diverge. Ceci ne prouve pas une cause unique ; le tournoi indépendant établit la perte de force. Les objectifs statiques calculés sur l'enfant immédiat ne différencient pas la valeur effectivement utilisée après le contre-jeu. L'apprentissage par choix de feuillets minimax est une piste : sur un arbre fini fixe, valeurs feuille affines, max/min rend V piècewise affine. Hors égalités, gradient = feature signée de la feuille sélectionnée. À défaut de certificat de stabilité, recalculer la branche minimisante à chaque itération ; ne pas assimiler une PV TT tronquée à une feuille exacte. Tester arbre peu profond complet avec les mêmes cibles H8, split train/val, puis vraie recherche sur un holdout neuf avant tournoi. Ne pas augmenter le corpus aveuglément.

Rapport agrégé :
```json
{
  "status": "complete",
  "diagnostic_only": true,
  "configs": {
    "native80": [
      12,
      80000,
      0
    ],
    "nmpoff80": [
      12,
      80000,
      1
    ],
    "native320": [
      12,
      320000,
      0
    ],
    "conservative8": [
      8,
      1600000,
      2
    ]
  },
  "groups": {
    "validation": {
      "native80": {
        "A": {
          "mean_regret": 3.2790697674418605,
          "clipped": 2.0155038759689923,
          "optimal": 87,
          "mean_depth": 11.4031007751938,
          "mean_nodes": 60202.364341085275,
          "mean_abs_score": 480.49612403100775
        },
        "B": {
          "mean_regret": 6.751937984496124,
          "clipped": 3.1705426356589146,
          "optimal": 66,
          "mean_depth": 11.689922480620154,
          "mean_nodes": 53923.17054263566,
          "mean_abs_score": 535.3875968992248
        },
        "agreement": 56,
        "B_better": 23,
        "B_worse": 45
      },
      "nmpoff80": {
        "A": {
          "mean_regret": 5.682170542635659,
          "clipped": 2.511627906976744,
          "optimal": 77,
          "mean_depth": 10.945736434108527,
          "mean_nodes": 68013.6046511628,
          "mean_abs_score": 485.90697674418607
        },
        "B": {
          "mean_regret": 6.573643410852713,
          "clipped": 2.945736434108527,
          "optimal": 74,
          "mean_depth": 11.232558139534884,
          "mean_nodes": 66331.40310077519,
          "mean_abs_score": 313.4496124031008
        },
        "agreement": 71,
        "B_better": 18,
        "B_worse": 31
      },
      "native320": {
        "A": {
          "mean_regret": 3.2170542635658914,
          "clipped": 1.8449612403100775,
          "optimal": 90,
          "mean_depth": 12,
          "mean_nodes": 78185.65891472869,
          "mean_abs_score": 481.4031007751938
        },
        "B": {
          "mean_regret": 6.736434108527132,
          "clipped": 3.2248062015503876,
          "optimal": 65,
          "mean_depth": 12,
          "mean_nodes": 60689.92248062015,
          "mean_abs_score": 536.8062015503876
        },
        "agreement": 58,
        "B_better": 18,
        "B_worse": 46
      },
      "conservative8": {
        "A": {
          "mean_regret": 0.046511627906976744,
          "clipped": 0.046511627906976744,
          "optimal": 128,
          "mean_depth": 8,
          "mean_nodes": 94411.96899224806,
          "mean_abs_score": 240.68992248062017
        },
        "B": {
          "mean_regret": 3.4573643410852712,
          "clipped": 2.496124031007752,
          "optimal": 81,
          "mean_depth": 8,
          "mean_nodes": 78949.0542635659,
          "mean_abs_score": 292.4573643410853
        },
        "agreement": 78,
        "B_better": 0,
        "B_worse": 47
      }
    },
    "test": {
      "native80": {
        "A": {
          "mean_regret": 5.937984496124031,
          "clipped": 2.6511627906976742,
          "optimal": 75,
          "mean_depth": 11.581395348837209,
          "mean_nodes": 60339.023255813954,
          "mean_abs_score": 466.984496124031
        },
        "B": {
          "mean_regret": 7.263565891472868,
          "clipped": 3.503875968992248,
          "optimal": 69,
          "mean_depth": 11.69767441860465,
          "mean_nodes": 55757.348837209305,
          "mean_abs_score": 294.86046511627904
        },
        "agreement": 63,
        "B_better": 26,
        "B_worse": 37
      },
      "nmpoff80": {
        "A": {
          "mean_regret": 4.333333333333333,
          "clipped": 2.201550387596899,
          "optimal": 82,
          "mean_depth": 11.077519379844961,
          "mean_nodes": 69776.48062015504,
          "mean_abs_score": 473.4341085271318
        },
        "B": {
          "mean_regret": 6.317829457364341,
          "clipped": 3.0697674418604652,
          "optimal": 74,
          "mean_depth": 11.255813953488373,
          "mean_nodes": 67031.62015503876,
          "mean_abs_score": 525.8604651162791
        },
        "agreement": 68,
        "B_better": 24,
        "B_worse": 34
      },
      "native320": {
        "A": {
          "mean_regret": 5.596899224806202,
          "clipped": 2.434108527131783,
          "optimal": 78,
          "mean_depth": 11.992248062015504,
          "mean_nodes": 72847,
          "mean_abs_score": 696.2635658914729
        },
        "B": {
          "mean_regret": 7.333333333333333,
          "clipped": 3.550387596899225,
          "optimal": 67,
          "mean_depth": 11.992248062015504,
          "mean_nodes": 64349.04651162791,
          "mean_abs_score": 519.8139534883721
        },
        "agreement": 64,
        "B_better": 21,
        "B_worse": 41
      },
      "conservative8": {
        "A": {
          "mean_regret": 0,
          "clipped": 0,
          "optimal": 129,
          "mean_depth": 8,
          "mean_nodes": 93782.06976744186,
          "mean_abs_score": 232.1782945736434
        },
        "B": {
          "mean_regret": 4.596899224806202,
          "clipped": 2.9689922480620154,
          "optimal": 74,
          "mean_depth": 8,
          "mean_nodes": 81098.27131782945,
          "mean_abs_score": 282.8992248062016
        },
        "agreement": 69,
        "B_better": 0,
        "B_worse": 55
      }
    }
  }
}
```
Trace hashes :
```
a9460fa5e44202eabe13baf8f5ef0116f9a79a1217cfdccff2183c9375446e35  run-mtdp/diag-256k-search/rows-0.jsonl
41003bc99928051f783cb95f050e10388a15248d8eb4242ea17ad75f9ef6e4a3  run-mtdp/diag-256k-search/rows-1.jsonl
97699342473f8beb8fbe2ee2b122274351fb85260903cf37e6603528d7f99a89  run-mtdp/diag-256k-search/rows-2.jsonl
4c019df82a8217a6533ccbeeac7d9133bdfb744239ed7de0c150595c531c7ced  run-mtdp/diag-256k-search/rows-3.jsonl

```
