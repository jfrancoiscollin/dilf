# MTDP — apprentissage autonome : candidats G4 (27 décembre, 12h)

## Lignée et contrôle WDL strict
Seules les parties autonomes G0–G3 sont utilisées, cumul train 315 719 positions, G3 parent SHA256 `1911493732ddc7c1042304061e678adf6c1d2d4c7ddbd943132c8c6366c13205`. Aucun poids, label ou corpus externe. L'optimisation logistique repart à zéro, L2=1e-4, L-BFGS 100 itérations (limite atteinte, non convergence affirmée), 165 586 coordonnées actives, objectif .319669. Candidat SHA256 `c4bbb1bc91a1f17ec04e30a625c380183d2d70353060631d963fe5dc896745b1`. Parité native exacte sur validation/test ; NLL native validation .270183→.254695, test .243317→.230542.

Duel 400 parties, seed 2027060403, 200 ouvertures appariées, 80k nœuds, profondeur max 12, 4 workers. Vérification indépendante des 4 logs/manifestes/hashs, couleurs et paires, rééchantillonnage par ouverture :
- 173V/57N/170D, **+2.61 Elo** IC95 [−19.13,+24.36], 50 968 plies, 1 941 873 333 nœuds.
- Hors 10 paires plafonnées : +7.32 [−15.55,+30.25].
- Gain prédictif, aucun gain Elo établi. G03 reste le checkpoint de référence ; ne pas proclamer un plateau à partir d'une seule extension.

## Recherche-aware stable G3
600 racines propres, sélection sans score par partie et phase ; 386 labels H8/H10 admissibles, 195 train et 66 validation avec optimum commun stable et arbre H3 complet + fermeture captures. 193 015 feuilles, 2 812 actions, 1 600 685 107 nœuds de labellisation. 15 414 lectures témoins (contre 193 015 feuilles dans le calcul complet), propriété de borne vérifiée sans violation dans les 14 agrégats train/validation de sept modèles, ce n'est pas une accélération intégrale mesurée. 3 seeds appariées, même G03 initial, WDL vs λ=.10, 1 200 Adam. Test réservé. Contrôle du choix réel RC2 à 80k sur les mêmes 66 racines, regret persistant = min des regrets H8/H10 :

| seed | WDL brut / tronqué / NLL | MTDP brut / tronqué / NLL |
|---|---|---|
| 411 | 3.712 / 1.894 / .261373 | 2.333 / 1.530 / .261634 |
| 412 | 2.424 / 1.773 / .260501 | 2.364 / 1.288 / .261165 |
| 413 | 2.394 / 1.591 / .258183 | 2.258 / 1.273 / .258428 |

Les trois franchissent le gate de développement, 413 choisi **par le critère préannoncé** (regret brut minimal, puis tronqué). Ses regrets baissent respectivement 5.7% et 20.0% par rapport au jumeau, NLL +0.095%. N=66, sans preuve Elo ; le précédent objectif avait franchi un gate et perdu −19.6 Elo sur 800 parties, donc prudence. Hashes arbre, labels, modèles, traces de gate, mouvements et recomputation indépendante de tous les regrets, bornes déclarées et paires strict WDL vérifiés. Résultat local `verified-gate-and-strict.json` SHA256 `0c3eee96dcae4c0bbec058c5f8dd9bad44ece7c665117b318f69453f47b381bb`.

## Épreuve indépendante lancée
Triple comparaison MTDP413/WDL413/G03, 3×400 parties, 200 nouvelles ouvertures appariées, seed 2027060420, exclusion canonique des historiques G0–G3, des ouvertures des duels antérieurs et des racines/alternatives/feuilles du nouveau protocole. Budget 80k, profondeur 12, cap 300, 8 workers. Aucun G4 officiel avant résultat. Si échec du signal MTDP, séparer interaction score/recherche sélective et objectif d'apprentissage avant extension ; pas de mélange avec Scan ou Curriculum. Aucune modification production, aucun filtrage de qualité.
