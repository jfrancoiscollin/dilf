# MTDP — premier self-play RC2 sur poste local
25 décembre 2026, 23h49 Europe/Paris. **Lancement réel effectué, pas encore un résultat d'apprentissage.**

## Référence gelée
- Jass develop, `037f8edd52c034edc7748bff5f0d65e63125bce4` (RC2 corrigé PR1098). Copie isolée ; aucune modification des poids ou du dépôt de production.
- CURRICULUM authentifié SHA256 raw `319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1`.
- CMake Release native, ENDGAME_FEATURES, KING_MOBILITY, SCAN_PARITY, TEMPO_STAGE, DRAWISH_SCALING et SCAN_EXACT_EVAL ON. Tests 27 891 assertions passées.
- Ryzen 7 PRO 4750U, 16 threads WSL, 15 GiB de RAM. 8 producteurs indépendants, priorité réduite nice5.

## Provenance
Instrumentation strictement locale de `run_gen_data_wdl_mode` : après remise en place de l'ouverture, sortie JSONL mtdp_opening (game_id, opening_id, FEN, compteur). À chaque coup : FEN et compteur AVANT réponse, move complet [from,to,num_captures,promotes,captured], en plus de la télémétrie existante. Aucune modification du choix de coup, du RNG ou des paramètres de recherche. JSM2 et JNNW alignés par index ; namespace des game_id/opening_id = seed du shard. Un historique peut être rejoué depuis l'ouverture conformément à la remise à zéro de l'Engine. Vérifier la légalité et le compteur de chaque coup et la correspondance des samples avant extraction.

Smoke distinct, seed20270111 : 128 positions, 4 parties, 547 recherches, 42 644 000 nœuds, moyenne profondeur effective 17,192, zéro plycap et aucune contamination exploration. Les résultats utilisent les poids authentifiés ; logs incluent FEN/compteur/coup complet. Le smoke est exclu des splits.

## Lot pilote préenregistré
8 shards x 2 000 records = 16 000 positions (ce ne sont pas 16 000 parties).
Chaque shard i=0..7, seed 2027011102+i, 80 000 nœuds exacts/coup, max 260 plies, 8 plies aléatoires d'ouverture, pas d'exploration additionnelle, WDL score zéro, suppression des parties censurées par plycap, JSM2 et trace JSONL. Lancer en environnement vide, une recherche thread par processus. Aucun mélange de position à niveau d'individu : train shards0..5, validation6, test7. Vérifier absence de doublons d'ouvertures/positions entre partitions et retirer les groupes entiers contaminant val/test avant tout entraînement. Aucun ajustement sur test.

```bash
./build/jass --gen-data-wdl 2000 shard/positions.jnnw 4 8 260 SEED \
  --nnue curriculum.pjtw --wdl-zero-score --random-open-plies 8 \
  --search-limit nodes --node-budget-fixed 80000 --node-budget-sample-per move \
  --node-budget-log shard/trace.jsonl --sample-meta-out shard/meta.jsm2 \
  --sample-meta-format jsm2 --drop-plycap
```

Critère de complétude : statut exit0, magic JNNW/JSM2, 2000 records et tailles 8+38N / 8+25N, manifest/summary de chaque trace, nœuds ≤80k, opening/game events appariés, empreintes des trois fichiers et moteur/poids. Le launcher vérifie ces invariants ; validation détaillée de replay et de split séparée à faire à la fin.

## Étape suivante
Comparer A CURRICULUM inchangé, B perte WDL/valeur classique, C regret décisionnel et D hybride, à budget et architecture identiques, au moins trois seeds ; fixer hyperparamètres et population avant mesure. Pour le regret tronqué, gate calme >12 pièces, full fallback ailleurs; validation explicite de la référence et des décisions. Ne pas inventer les regrets absolus omis. Les premiers fits sont exploratoires sur petit corpus ; aucune promotion avant tournoi de force indépendant puis comparaison Scan. Le suivi du lot est automatisé. 
