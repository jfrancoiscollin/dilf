# MTDP Q2 — verdict négatif pour l’ajout de motifs locaux R1

**Verdict préenregistré : no-go.** Sur 1 376 positions de test des deux couleurs, issues de 45 familles d’ouverture, le modèle enrichi de motifs locaux R1 choisit moins souvent un meilleur coup de Scan que le modèle utilisant seulement les cases de départ et d’arrivée. La baisse du top-1 est présente pour les deux couleurs. Ce résultat porte sur cette représentation et ce protocole, pas sur tous les motifs ni sur la force de jeu de Jass.

| Mesure (test, toutes positions principales) | A : cases seules | B : cases et motif R1, repli A |
|---|---:|---:|
| Un meilleur coup de Scan choisi (top-1 avec ex æquo) | 26,24 % | 20,06 % |
| Au moins un meilleur coup de Scan dans le top-3 | 48,98 % | 46,51 % |
| Regret moyen (unités Scan, plus bas = mieux) | 41,07 | 44,85 |
| Regret ≥ 300 | 3,27 % | 3,63 % |
| Pertes forcées évitables selon Scan | 0 | 0 |
| Couverture propre de B avec au moins deux familles de référence | — | 86,89 % blanc ; 87,45 % noir |

Différence top-1 B−A : −6,18 points, IC95 % apparié par famille [−8,61 ; −3,73]. Écart blanc : −6,59 points [−10,45 ; −2,70] ; noir : −5,75 points [−8,78 ; −2,64]. B augmente le regret de 3,78 unités [0,41 ; 7,24]. L’écart pour les regrets ≥ 300 est de +0,36 point [−0,57 ; +1,31]. Bootstrap de 10 000 tirages, familles entières, moyenne pondérée par positions. Les critères conjoints sont manqués ; aucune Q3 ni intégration moteur recommandée.

## Contrôles et reproductibilité

- 512 parties synthétiques, 128 familles, 46 675 demi-coups, légalité et trajectoires rejouées. 41 familles exclues par correspondance historique (22 référence, 19 test), 4 173 positions restantes avant application du filtre structurel. Une clé candidate R2 exclue ; les 30 160 183 lignes des deux instantanés ont été vérifiées comme données positionnelles, pas comme 30 millions de parties indépendantes. Les quatre sources réservées connues et la précédente cohorte de 256 parties sont couvertes ; le registre historique ne prétend pas être exhaustif.
- Test principal : 698 positions côté blanc et 678 côté noir, toutes dans 45 familles. Les seuils de taille et de support de B sont satisfaits. Les contrôles de correspondance complète comptent 5 positions L et 2 LCB.
- Le gel du corpus a été publié au commit `6a5ec0d3b59a3f446606be0e7cdabb14b5699bbe` ; l’empreinte des prédictions de test, produites uniquement à partir des scores de référence, au commit `5082fdd105faa48bf8b1ce4968f509b0a32a61c2` avant tout score du test.
- Scan 3.1 profondeur 8 : 15 975 actions de référence et 16 479 de test, sans score manquant ni sous-profondeur. Les 1 376 positions du test principal ont été vérifiées par un second calcul indépendant des totaux, sans rouvrir ni répéter un calcul Scan. A : 361 choix optimaux ; B : 276.
- Le catalogue JSON des clés du test principal occupe 133 197 octets pour A, 1 014 838 pour B, et le catalogue des actions 211 764 octets séparément. Le détail des coûts mesurés, des métriques secondaires, des empreintes et des diagnostics figure dans l’archive de reproductibilité. Les nœuds Scan ne sont pas instrumentés ici.
- Ce test est synthétique et Scan est une référence empirique. Il ne valide ni une performance en parties humaines ni un gain de recherche moteur.
