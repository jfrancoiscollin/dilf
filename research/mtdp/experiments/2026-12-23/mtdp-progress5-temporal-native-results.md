# MTDP autonome — cibles temporelles, résultats natifs (28 décembre 2026)

**Conclusion : pas de gain de force établi.** À 532623 positions strictement identiques, FUTURE est à +6,08 Elo vs ROOT statique et −2,61 contre WDL. Le rapprochement de la cible avec le résultat terminal (9,84 % d'erreur quadratique en moins) ne se traduit pas par un gain de jeu mesurable. Ne pas adopter la cible temporelle ni relancer exactement le même test ; conserver le parent autonome G5.

Les trois bras ont convergé (même initialisation G5, régularisation L2=1e-4, gtol=1e-4, limite 800, optimiseur identique). 389302 positions historiques WDL communes, 143321 nouvelles cibles sur positions de parties G5 entièrement autonomes ; ROOT = .7Y+.3 m(s), FUTURE = .7Y+.3 Σ poids m(s_{t+k}), k=1,2,4,8 poids .4,.3,.2,.1, résultat terminal au-delà de la fin de partie. Le contexte est a posteriori et n'est pas une feature à l'inférence. Aucun transfert externe ou nouvelle donnée entre les bras.

| Modèle | Itérations | Gradient final | Secondes |
|---|---:|---:|---:|
| WDL | 373 | 0.00007845 | 1070.25 |
| ROOT | 294 | 0.000099996 | 844.76 |
| FUTURE | 335 | 0.00006975 | 987.47 |

2000 duels, 200 ouvertures par contraste, couleurs inversées, seed2027060729, 80k/D12 cap300, bootstrap par paire. Garde d'indépendance 38 pools précédents/18806492 traces/120185 labels/9641 traces de rollouts ; modèle, parties et statistiques vérifiés indépendamment.

| Contraste | V/N/D | Elo [IC95] | Hors paires cap |
|---|---:|---:|---:|
| FUTURE / ROOT | 171/65/164 | +6.08 [-13.03;26.11] | +9.34 [-10.28;29.96] |
| FUTURE / WDL | 167/63/170 | -2.61 [-20.87;15.65] | +0.95 [-18.05;19.00] |
| ROOT / WDL | 163/63/174 | -9.56 [-26.98;7.82] | -4.62 [-21.28;12.02] |
| FUTURE / G5 | 169/65/166 | +2.61 [-18.26;23.49] | +0.91 [-20.94;22.77] |
| WDL / G5 | 179/43/178 | +0.87 [-20.87;22.62] | -2.70 [-24.34;18.92] |

Tous les intervalles traversent zéro. Pas de preuve d'équivalence à une marge prédéfinie, ni de supériorité intrinsèque. Les trois recettes ont été suffisamment optimisées ; cette fois la différence ne peut pas simplement être attribuée à une limite de 100/400 itérations. Les pertes de formation entre cibles différentes ne sont pas directement comparables.

Artefacts : verified-progress5-temporal-duels.json SHA9d49cabec84eac254ce3177c2e71b73a2f8ad9a15f5bae352834b2612f858c26 ; native/report.json SHAb6817ad8e074af717e0aca81d808f14b779688539314968e3944bd81903a04c5 ; pool SHA9f9a7c053e263d5de063e18c2ca1eff8e67549137b95178ed56e77be186125dd ; data vérifiée SHA8b9b3c4e078b9dc2862fd976f76b4bb74de82abd26c16fb7f979b5c836d601f0. WDL b698cd8090e83479feeb3212729f86497786338281bebfbac6f798772dafd436 ; ROOT 05593849d104513ec9b655de2c5c549a56d99945d7cf32ed8b8957990198e714 ; FUTURE a04c26923b848975bf19ac36335f7543654eb160591b742dbba637ba8a8d80ed.

Prochaine piste : exploiter mathématiquement les contrastes de décisions propres vérifiés pour sélectionner les données selon l'information marginale (et non selon le seul écart au résultat ou la rareté). À ce stade seul un diagnostic analytique est lancé, pas un entraînement lourd ni une promotion.