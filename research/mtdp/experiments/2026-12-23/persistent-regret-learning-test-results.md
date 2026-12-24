# MTDP — premier entraînement expérimental du regret persistant

192 positions légales inédites, split 128 (1539 actions; 477 mauvaises finales et 281 déjà mauvaises à tous horizons) / 64 (819; 237 mauvaises finales dont 146 persistantes), FEN disjointes, 5 seeds par objectif, 600 updates par run. Les actions références sont issues du proxy minimax matériel à h0..3 + quiescence. Pas de modification des vrais poids, ni self-play de production/Elo.

| Objectif | Regret final greedy moyen | Taux meilleur coup | Regret probabiliste | Erreurs persistantes |
|---|---:|---:|---:|---:|
| MSE valeur relative |0,218750|82,50%|0,291449|6,56%|
| Regret final seul λ=0|0,190625|82,81%|0,192307|6,25%|
| Regret persistant λ=.5|0,187500|82,81%|0,189214|6,25%|
| Regret persistant λ=1|0,193750|82,50%|0,195061|6,25%|

Les objectifs décisionnels paraissent meilleurs que MSE sur ce petit lot : regret final moyen −12,86 % (delta −0,028125, bootstrap conditionnel 95% [−0,1;+0,04375], non concluant). Le poids λ=.5 donne −1,64% supplémentaire par rapport à regret final, soit delta −0,003125, IC descriptif [−0,009375;0], une seule position favorable moyennée sur les cinq seeds; λ=1 donne +0,003125, une position défavorable. **Aucune preuve de supériorité robuste du composant persistant**. Il doit rester une variante à tester, pas un hyperparamètre choisi à partir du holdout. L'effet éventuel de λ sur les cas persistants est faible : taux d'erreurs persistantes identique 6,25% pour les trois variantes. Résultat principal : les quatre fonctions apprennent, et les garanties mathématiques ne suffisent pas à assurer un gain empirique. Retenir la perte de regret final et la composante persistante en ablation pour le futur entraînement sur PC, corpus beaucoup plus grand, labels de Jass à profondeur/budget fixe, contrôle Elo out-of-sample, séparation par partie et seed. Le lot actuel n'est pas un test de force du moteur.

Résumé exact, hashes et rapport brut compressé :
```text
SUMMARY value 0 {'greedy_regret': 0.21875, 'optimal_rate': 0.825, 'expected_regret': 0.2914489346374674, 'persistent_bad_rate': 0.065625}
SUMMARY regret 0 {'greedy_regret': 0.190625, 'optimal_rate': 0.828125, 'expected_regret': 0.19230724847620842, 'persistent_bad_rate': 0.0625}
SUMMARY regret 0.5 {'greedy_regret': 0.1875, 'optimal_rate': 0.828125, 'expected_regret': 0.18921385166078739, 'persistent_bad_rate': 0.0625}
SUMMARY regret 1 {'greedy_regret': 0.19375, 'optimal_rate': 0.825, 'expected_regret': 0.19506102040385928, 'persistent_bad_rate': 0.0625}
PAIRED 0.5 delta -0.0031249999999999993 CI95 [-0.009374999999999998, 0.0] favorable positions 1 unfavorable 0
PAIRED 1 delta 0.003125 CI95 [0.0, 0.009375000000000001] favorable positions 0 unfavorable 1
3502809ba0912355aae92adffe42d93346119ffe1ebb3c896bd8b65dd5eade3b  persistent_training_test.log
149a6b36c89f8f7a02514734e543afdb96cbcb4568f52077248a5ddcb7f3565d  persistent_training_test.py
622e1c7af38180b73e6bd089d029f24e07ce6d74100952703e92eb9f2e6d58d5  persistent_train_data_train.log
24bef533b1fc0f1f24620e93548646e40dd1c5aea0143a98562feb1e1a158ee6  persistent_train_data_test.log
---RAW---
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

```
