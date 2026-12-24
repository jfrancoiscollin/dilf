# MTDP — résultat sur marges relatives

32 nouvelles positions (ouvertures disjointes), toutes évaluables. Seuil 13 gelé sur 24 exemples de calibration : 32/32 meilleurs à 150ms conservés, 107/128 candidats (16,4 % d'approfondissements potentiellement évités). Top3 fixe : 29/32, 96/128. Seuil 5 : 26/32, 76/128, regret moyen 1,344 unités Jass; seuil 24 : 32/32, 121/128. 32/32 ne prouve pas l'absence de risque (borne exacte bilatérale 95% de couverture ≈ 89,1 %). Surtout, le stress-test préexistant de 24 chutes/témoins donne 18/24 au seuil13; la couverture nominale n'est pas valide sous ce changement de distribution, et la marge seule n'est pas suffisamment sûre pour la production. Le seuil 24 n'y donne encore que 21/24. Le budget réellement économisé n'a pas été mesuré. Comparaison limitée à argmax 150 ms parmi quatre candidats, pas qualité absolue.

Conclusion : préférer allocation adaptative et non suppression définitive, traiter les états à forte instabilité tactique comme une strate distincte en utilisant des observables avant décision. Pour entraînement, calibrer par phase et risque sur un corpus indépendant plus vaste, avec couverture constatée et regret, pas seulement moyenne de score. Aucune modification du moteur/poids.

Rapport exact (suivi du SHA et log gzip/base64; décoder puis décompresser pour retrouver le JSONL original) :
```text
CALIBRATION SCORES [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 2, 2, 3, 4, 4, 5, 6, 6, 13, 24]
ALPHA 0.2 Q 5 QUANTILE 20
dev {'N': 24, 'coverage': 20, 'actions_retained': 55, 'all_actions': 96, 'mean_size': 2.292, 'avg_mid_regret': 5.125, 'worst_mid_regret': 106, 'miss_ids': [58, 39, 2, 118]}
holdout {'N': 24, 'coverage': 13, 'actions_retained': 38, 'all_actions': 96, 'mean_size': 1.583, 'avg_mid_regret': 15.25, 'worst_mid_regret': 99, 'miss_ids': [47, 95, 115, 44, 10, 50, 104, 144, 161, 36, 16]}
gated {'N': 17, 'coverage': 15, 'actions_retained': 25, 'all_actions': 68, 'mean_size': 1.471, 'avg_mid_regret': 3.647, 'worst_mid_regret': 40, 'miss_ids': [100, 152]}
random {'N': 32, 'coverage': 26, 'actions_retained': 76, 'all_actions': 128, 'mean_size': 2.375, 'avg_mid_regret': 1.344, 'worst_mid_regret': 17, 'miss_ids': [65, 79, 114, 69, 60, 74]}
ALPHA 0.1 Q 13 QUANTILE 23
dev {'N': 24, 'coverage': 23, 'actions_retained': 76, 'all_actions': 96, 'mean_size': 3.167, 'avg_mid_regret': 0.5, 'worst_mid_regret': 12, 'miss_ids': [58]}
holdout {'N': 24, 'coverage': 18, 'actions_retained': 64, 'all_actions': 96, 'mean_size': 2.667, 'avg_mid_regret': 4.708, 'worst_mid_regret': 70, 'miss_ids': [47, 95, 115, 44, 50, 144]}
gated {'N': 17, 'coverage': 16, 'actions_retained': 46, 'all_actions': 68, 'mean_size': 2.706, 'avg_mid_regret': 2.353, 'worst_mid_regret': 40, 'miss_ids': [152]}
random {'N': 32, 'coverage': 32, 'actions_retained': 107, 'all_actions': 128, 'mean_size': 3.344, 'avg_mid_regret': 0, 'worst_mid_regret': 0, 'miss_ids': []}
ALPHA 0.05 Q 24 QUANTILE 24
dev {'N': 24, 'coverage': 24, 'actions_retained': 87, 'all_actions': 96, 'mean_size': 3.625, 'avg_mid_regret': 0, 'worst_mid_regret': 0, 'miss_ids': []}
holdout {'N': 24, 'coverage': 21, 'actions_retained': 74, 'all_actions': 96, 'mean_size': 3.083, 'avg_mid_regret': 0.917, 'worst_mid_regret': 11, 'miss_ids': [115, 44, 144]}
gated {'N': 17, 'coverage': 17, 'actions_retained': 57, 'all_actions': 68, 'mean_size': 3.353, 'avg_mid_regret': 0, 'worst_mid_regret': 0, 'miss_ids': []}
random {'N': 32, 'coverage': 32, 'actions_retained': 121, 'all_actions': 128, 'mean_size': 3.781, 'avg_mid_regret': 0, 'worst_mid_regret': 0, 'miss_ids': []}
FIXED TOP 1
dev {'N': 24, 'coverage': 10, 'actions_retained': 24, 'all_actions': 96, 'mean_size': 1, 'avg_mid_regret': 17.75, 'worst_mid_regret': 205, 'miss_ids': [130, 181, 31, 137, 58, 39, 2, 83, 109, 67, 96, 164, 118, 134]}
holdout {'N': 24, 'coverage': 9, 'actions_retained': 24, 'all_actions': 96, 'mean_size': 1, 'avg_mid_regret': 17.458, 'worst_mid_regret': 99, 'miss_ids': [47, 95, 115, 44, 10, 50, 104, 144, 161, 36, 26, 112, 16, 94, 33]}
gated {'N': 17, 'coverage': 11, 'actions_retained': 17, 'all_actions': 68, 'mean_size': 1, 'avg_mid_regret': 4.588, 'worst_mid_regret': 40, 'miss_ids': [100, 152, 146, 18, 102, 27]}
random {'N': 32, 'coverage': 14, 'actions_retained': 32, 'all_actions': 128, 'mean_size': 1, 'avg_mid_regret': 4.656, 'worst_mid_regret': 50, 'miss_ids': [65, 79, 29, 169, 140, 114, 69, 160, 82, 117, 127, 60, 147, 74, 103, 77, 87, 22]}
FIXED TOP 2
dev {'N': 24, 'coverage': 19, 'actions_retained': 48, 'all_actions': 96, 'mean_size': 2, 'avg_mid_regret': 1, 'worst_mid_regret': 12, 'miss_ids': [130, 58, 96, 118, 134]}
holdout {'N': 24, 'coverage': 18, 'actions_retained': 48, 'all_actions': 96, 'mean_size': 2, 'avg_mid_regret': 3, 'worst_mid_regret': 20, 'miss_ids': [47, 95, 115, 144, 16, 94]}
gated {'N': 17, 'coverage': 17, 'actions_retained': 34, 'all_actions': 68, 'mean_size': 2, 'avg_mid_regret': 0, 'worst_mid_regret': 0, 'miss_ids': []}
random {'N': 32, 'coverage': 24, 'actions_retained': 64, 'all_actions': 128, 'mean_size': 2, 'avg_mid_regret': 2.312, 'worst_mid_regret': 50, 'miss_ids': [65, 79, 169, 114, 160, 117, 127, 147]}
FIXED TOP 3
dev {'N': 24, 'coverage': 24, 'actions_retained': 72, 'all_actions': 96, 'mean_size': 3, 'avg_mid_regret': 0, 'worst_mid_regret': 0, 'miss_ids': []}
holdout {'N': 24, 'coverage': 20, 'actions_retained': 72, 'all_actions': 96, 'mean_size': 3, 'avg_mid_regret': 1.625, 'worst_mid_regret': 20, 'miss_ids': [47, 95, 115, 16]}
gated {'N': 17, 'coverage': 17, 'actions_retained': 51, 'all_actions': 68, 'mean_size': 3, 'avg_mid_regret': 0, 'worst_mid_regret': 0, 'miss_ids': []}
random {'N': 32, 'coverage': 29, 'actions_retained': 96, 'all_actions': 128, 'mean_size': 3, 'avg_mid_regret': 0.281, 'worst_mid_regret': 6, 'miss_ids': [65, 114, 127]}
FIXED TOP 4
dev {'N': 24, 'coverage': 24, 'actions_retained': 96, 'all_actions': 96, 'mean_size': 4, 'avg_mid_regret': 0, 'worst_mid_regret': 0, 'miss_ids': []}
holdout {'N': 24, 'coverage': 24, 'actions_retained': 96, 'all_actions': 96, 'mean_size': 4, 'avg_mid_regret': 0, 'worst_mid_regret': 0, 'miss_ids': []}
gated {'N': 17, 'coverage': 17, 'actions_retained': 68, 'all_actions': 68, 'mean_size': 4, 'avg_mid_regret': 0, 'worst_mid_regret': 0, 'miss_ids': []}
random {'N': 32, 'coverage': 32, 'actions_retained': 128, 'all_actions': 128, 'mean_size': 4, 'avg_mid_regret': 0, 'worst_mid_regret': 0, 'miss_ids': []}
---SHA---
b92c59874c5edaa55d74fe6b6886ed544257ab8a0d3d8a61bfb3ad56bf2e08c2  relative_margin_random.py
1c7ef155541fb700042e3c6299806894f1028ea2319c7357c47772c7cb313199  relative_margin_random.log
887f3a87a9151cf9a6753231b53566a9eb054e46df7e63676d4b9bbfb834049e  relative_margin_report.py
---GZIPBASE64---
H4sIAAAAAAAAA+V9Ta9mt43mvn/Fhde5BxJFSdRsB9n1qj9Wg0YQdNyTBpw4nTjTGDTy34d6y2nr
ocijW6hTgINxFnHsNywdiuLnQ/Iff/n3v/yf//T2v/7rm3//zTf/462XX7x98/0ffvjVf/7233/4
Vv/Bv/36uz99q//sD9/9X/1fZfzlF28//rRV89Mf/vjn5Zf80y/7uCXK+aef0v1Pc/3pp7nZ38IB
iJafcrr7KS9nzZlvP0sWBhw+az2r3DKrLWft7Z4DfeXA7Wfltvz0QJZWsuNeCGisv6W7I1RZj3B7
X3U5bbs/QF0ERm7/fGBB7h8Ww0z2t0h2ERi2BzBnXaXgXggWonTPgLYQbXL/07L89FZcaOUV3/Nq
lUK+vdb1bfXbp7U+gpzuGcDLn3/7x5flo/rh/hdOye31r99E9/LHf/mXv/uHX/7jP//9P719VMPq
33737f/+9Xe/+tfv//z7H17CqP/oX7//9R//NH+umvp33/+f+Xff0Ft/S/M/3+gP/mPS1v/+/fe/
+fZP8+8l10nrN9/+4YffTirzz/3PX3/33ev6rpH7J37/lZjon4PU3stCTlouLSInV0tSgVxO+vGG
Hi309DX2lzz+N0H6iSDVq43KSLC+UUKCeSXYubxUt0cvt6vXPJCe6N0hvbSQa7VTir+XUjLkhj5a
JDfgc6lxRE8/t1Ixn3t3t1UkwWXk5XBFL+NHDflXYk1/gdTayrnBra/UGDhHpSO1sd0sXCyRni6+
2DpS2S6i3EqK1Jc6cFlHV628X4UVvReH/kpx1NaAYAOCaTQBgqWpcTAEhW9vl+Gbexvyl3/Rf/TD
939gfMOPi/XPWQ6/WGFNHv7upUYPLISnnDoVCu4713T1H63EDQ/XgzbqPQM9QXrNqi772asw8qiF
4bv7Qk0/vLYDE2W9kZGEJaI2zyb84uK3v//Nr374/lfzv343/4+Ui1xcaOQy9K+mLDGG6+Tv73Yr
B3arkPqb9oGuHM7JPvlVh+RLMqEOKeWNBCmu73P0IaHxGlcjNIWF1cc151sfUR+jU3C6XK/RRkd6
9a2kG3pSuYMELM+I+KJakV5N6oLcmC6hGr5KVnkSFKiS9+tYb2OkXCXinppCaaiC5vWKvV5aT5hJ
UrrRQq2Ntt2vvZGCFHmQRBKjFHmwvePtTjLo9NR6jTSvyuDgjmfkos5brHmlDAahSaDIK2e8FR7b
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

```
