# Q1 · Audit de l’alignement des sidecars JSM1

## Contrôle effectué

Les six paires JNNW/JSM1 de `home-0977` ont été appariées par chemin source
exact dans le manifeste publié. Les empreintes SHA-256 avant et après
décompression concordent pour les douze fichiers. En-têtes, nombres de
lignes, tailles exactes et les 10 millions de champs `seeded` ont été relus.
Le total compte aussi trois transformations des mêmes données.

| Paire | Lignes | Identifiants de partie distincts dans le fichier | Statut |
|---|---:|---:|---|
| f2m-common | 500 000 | 19 312 | Entrée de la fusion |
| f2m-extra | 1 500 000 | 58 058 | Entrée de la fusion |
| m2-d8 | 2 000 000 | 78 036 | Entrée fraîche du mélange |
| f2m.raw | 2 000 000 | 77 370 | Fusion reproduite à l’octet près |
| turnover1to1 | 2 000 000 | 155 403 | Mélange reproduit à l’octet près |
| m2.fit | 2 000 000 | 155 403 | Découpage par ouverture reproduit à l’octet près |

Pas de changement d’identifiant d’ouverture ou de drapeau `seeded`
à l’intérieur d’un même identifiant de partie dans un fichier. Ce contrôle
ne rend pas les identifiants comparables entre producteurs ni les parties
statistiquement indépendantes.

## Preuve d’alignement et limites

Le [script de transformation de l’exécution](https://github.com/jfrancoiscollin/jass/blob/336bb98451a205266d6646c4d801027af4b30294/tools/selfplay_frontier.py)
et sa [recette](https://github.com/jfrancoiscollin/jass/blob/336bb98451a205266d6646c4d801027af4b30294/jobs/templates/l3-pure-m2-train-v1.sh)
ont servi à refaire uniquement trois opérations locales : fusion des sources
F2M, mélange d’un million de lignes de chaque source avec préfixes distincts
pour les identifiants (seed 141421), puis réordonnancement train/test par
ouverture (seed 577215, modulo 10). Les six sorties reconstruisent **exactement**
les octets publiés, pour les positions et les sidecars. Le dernier découpage
donne 1 800 796 lignes train et 199 204 holdout.

Cela vérifie la conservation de l’association par indice **à partir des
trois paires d’entrée authentifiées**, sans reconstituer les parties jouées.
Les trois entrées représentent 4 millions des 24 160 183 observations de Q1.
Le manifeste historique épinglé contient 11 JNNW et **aucun sidecar**.
D’après [le recensement de provenance](R2_REPEAT_PROVENANCE_2026-12-05.md),
au plus 2 770 des 161 857 clés du top 1 % (1,71 %) se trouvent dans cette
famille récente. L’audit ne permet donc pas d’établir l’indépendance des
parties pour la population qui explique l’essentiel du signal Q1.
Il faudrait retrouver les métadonnées ou journaux des 11 fichiers historiques
et en vérifier l’identité et l’ordre des lignes. En leur absence, conserver
ce corpus comme descriptif et utiliser une source traçable pour tester
l’équivalence décisionnelle.


Les [11 recettes historiques](https://github.com/jfrancoiscollin/jass/tree/03c0c0b1532d08d2a262aeb240332c11f6e053d6/jobs/queue) ont aussi été relues : les appels archivés à `--gen-data-wdl` ne demandent pas de sidecar (`--sample-meta-out`) et ne consignent pas leurs graines calculées à partir de `RANDOM`. Aucun fichier de métadonnées ni journal de partie n’est référencé par ces recettes. La reconstruction des parties historiques n’est donc pas étayée par les artefacts vérifiés.

## Reproduire

Après récupération des deux manifestes et des six paires référencées dans
le reçu, télécharger le script historique épinglé ci-dessus et exécuter :

```sh
python -m unittest discover -s research/mtdp/tests -p 'test_r2_jsm1_audit.py'
python -m research.mtdp.r2_jsm1_audit snapshot-data/data/r2_positions/2026-11-21 \
  selfplay_frontier.py new-audit-dir audit.json
```

[Reçu JSON](validation/r2-jsm1-audit-2026-12-05.json), SHA-256
`6d1735669bcfdec3f429490c0b4ece2ed4dfbfb4f75b70fa8a58dc0adbf23262`.
Aucune génération de parties, exécution de moteur ou modification des données.
