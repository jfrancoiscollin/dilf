# Confirmation Elo 200 ms — point d'arrêt technique (24/12/2026, 13h42 CET)

**Intermédiaire, pas résultat final** : 366/400 parties, 183/200 paires complètes, aucune partie comptée deux fois. 54 632 demi-coups. Protocole gelé dans [confirmation-200ms/PROTOCOL.md](confirmation-200ms/PROTOCOL.md) ; manifestes vérifiés (binaires, poids CURRICULUM, ouvertures, scripts). Production inchangée.

| Mesure | Valeur |
|---|---:|
| V / N / D | 167 / 78 / 121 |
| Score candidat | 56,284 % |
| Elo candidat | +43,899 |
| IC95 % bootstrap par paire | [+20,909 ; +67,278] |
| Nœuds/s base | 1 012 648 |
| Nœuds/s candidat | 1 353 341 (+33,64 %) |
| Profondeur moyenne base / candidat | 18,396 / 19,130 |
| Blanc / noir, score | 56,284 % chacun |
| Strates 0–3, score | 56,25 / 60,56 / 56,91 / 51,60 % |

Les sensibilités virtuelles « première violation » 200/240/300 ms donnent respectivement +17,10 [−15,20 ; +49,70], +27,59 [−3,80 ; +59,43], +30,45 [+2,85 ; +58,45] Elo. Ce ne sont pas des parties jouées avec horloge stricte. Max temps mur base/candidat 24,03/19,16 s ; problèmes de dépassement préexistants, à corriger symétriquement avant toute promotion. Aucun arrêt séquentiel sur le score n'avait été prévu.

## Diagnostic CPU

À la reprise 13h12 puis 13h42, les recherches échouent sans compléter une partie. Les 366 lignes sont intactes. Les deux binaires originaux s'initialisent, puis sur SEARCH 200 (après OPEN) meurent par SIGILL, retour −4, sur les deux cœurs. Aucun de ces essais ne compte comme victoire, défaite ou nulle. Le CPU observé à 13h42 est AMD EPYC 9V74, /proc/cpuinfo contient avx512_vnni mais ne contient pas avx_vnni. `objdump -d` montre le VEX 256 bits `vpdpbusd` (par exemple `c4 e2 6d 50 04 06`, offsets 0x18ba9 base et 0x18e29 candidat), qui exige AVX-VNNI et n'est pas couvert par AVX512-VNNI seul. La cause d'architecture est donc très probable ; l'adresse de l'instruction fautive n'a pas été capturée par débogueur. Ce n'est pas une divergence de décision ou un échec en jeu propre au candidat.

Reproduction isolée, pas de score ajouté : avec les binaires et poids de la campagne, envoyer à chacun `OPEN 3855208453 10`, `SEARCH 200`, `QUIT` (prochaine ouverture 188 du cœur 4) ; également `OPEN 1952843919 4`, `SEARCH 200`, `QUIT` (ouverture 1 du cœur 5). Le contrôle initial de la panne a également reproduit SIGILL sur les ouvertures 140 et 189. Un simple QUIT après READY réussit.

Reprendre les 34 parties avec les binaires et hôte compatibles uniquement après smoke des deux moteurs, en préservant les résultats. Ne pas modifier le protocole ni masquer une panne en réattribuant un résultat. Si recompilation portable nécessaire, réaliser à part une validation à nœuds fixes des deux moteurs puis un nouveau contrôle de force, en distinguant CPU et binaires ; ne pas agréger naïvement ces résultats à 366 parties à temps égal. Production non promue.

Empreintes des journaux partiels :
- core4 182 : `a194a3893c074fc4149b1b1a118593b38e2f7602cac0e363bf1b8fc1ee8e09df`
- core5 184 : `f7c96e76b0321557a585f1d1c92e839c2f97a3d2b18a95d7524c32a7a1ff4e28`
