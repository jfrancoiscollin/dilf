# Q1 · Provenance des clés fréquentes de Jass

## Résultat

Calcul exhaustif sur les mêmes 93 fichiers et 24 160 183 observations
que le [recensement des fréquences](R2_EXACT_MULTIPLICITY_2026-12-04.md).
L'histogramme complet a été reproduit à l'identique. Les mesures portent sur
les 161 857 clés du 1 % le plus fréquent.

| Couverture | Clés du top 1 % | Part |
|---|---:|---:|
| Présentes dans au moins deux fichiers | 161 669 à 161 752 | 99,88 % à 99,94 % |
| Présentes dans au moins deux familles documentaires | 157 848 à 159 261 | 97,52 % à 98,40 % |
| Présentes dans les deux snapshots | 4 426 à 4 919 | 2,73 % à 3,04 % |

Dans le top 1 %, **155 789 à 156 585 clés (96,25 % à 96,74 %)
n’apparaissent que dans le snapshot historique**. De plus, 156 771 à
158 422 clés sont présentes sur les deux hôtes historiques ccx33 et
cpx62. Le fort chevauchement entre familles repose donc surtout sur les
données historiques, pas sur une réplication entre les deux snapshots.

Les deux snapshots ont 27 122 clés en commun
sur 16 185 662 clés distinctes au total
(0,17 %), après exclusion
des trois fichiers dérivés. Les alias d'un même fichier publié ne font pas
plusieurs sources.

## Familles documentaires

| Famille | Fichiers | Observations | Clés présentes dans la famille | Clés exclusives à la famille |
|---|---:|---:|---:|---:|
| historical-ccx33 | 5 | 5 410 792 | 158 296 à 159 630 | 1 100 à 1 401 |
| historical-cpx62 | 6 | 11 200 000 | 159 183 à 159 803 | 1 296 à 2 286 |
| home-0977 | 3 | 4 000 000 | 2 477 à 2 770 | 134 à 206 |
| home-1651 | 75 | 1 494 804 | 1 211 à 1 366 | 0 à 2 |
| inputs/t1bis-adj-g1 | 4 | 2 054 587 | 3 553 à 4 188 | 66 à 114 |

Le préfixe d'archive marque une famille d'origine documentée, pas un
échantillon indépendant. Les deux campagnes récentes sont regroupées par
préfixe de run, les entrées T1bis par dossier parent et les 11 récupérations
historiques par hôte (ccx33 ou cpx62). Des reprises de données ou d'ouvertures
sont possibles entre groupes. Un écart entre les lignes « fichiers » et
« familles » ne démontre ni une copie ni une trajectoire commune.

## Ex æquo et limites

156 545 clés sont strictement au-dessus du seuil de 9 occurrences.
Il faut prendre 5 312 des 23 330 clés ex æquo au seuil pour remplir le
top 1 %. Les bornes sont exactes pour chaque propriété prise séparément :
si a clés au-dessus du seuil et b parmi T ex æquo ont la propriété, le
compte se trouve dans [a + max(0, K - (T - b)), a + min(K, b)].
On n'impose pas un ordre arbitraire entre ex æquo ; les bornes par famille
ne sont pas nécessairement atteignables simultanément.

Le jeu de données ne permet pas de confirmer l'indépendance des parties.
Avant de valider une récurrence par partie, il faut établir l'alignement
des sidecars JSM1 avec les positions, nommer les identifiants par run, et
contrôler le chevauchement des ouvertures et des trajectoires. Aucun score,
choix de coup, moteur ou nouveau corpus ne participe à ce calcul.

## Reproduction

```sh
python -m unittest discover -s research/mtdp/tests -p 'test_r2_repeat_provenance.py'
python -m research.mtdp.r2_repeat_provenance snapshot-data/data/r2_positions \
  research/mtdp/validation/r2-exact-multiplicity-2026-12-04.json provenance.json
```

[Reçu JSON](validation/r2-repeat-provenance-2026-12-05.json), SHA-256
`5f8f225949aab1b46980136163f16e161cdb6c38c4786214453ef5db6b00ec38`.
