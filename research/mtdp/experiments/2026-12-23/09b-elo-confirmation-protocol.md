# Confirmation indépendante à 200 ms — protocole préenregistré

# Confirmation Elo indépendante ALL+D_K

- Hypothèse préenregistrée : le gain de force observé à 100 ms nominaux réapparaît à 200 ms nominaux.
- Même témoin, candidat et poids (binaires et poids identiques vérifiés au manifeste de la première expérience), pas de livre, TT 16 Mio par moteur, 1 thread, cap h64, partie cap 300 demi-coups, cœurs 4/5. Même règles et pilote de vérification de légalité et état. TT conservée durant chaque partie et réinitialisée entre jeux.
- 4 strates équilibrées de 50 ouvertures indépendantes (4/6/8/10 demi-coups, seeds 932611/810973/275371/563133), exclusion de toutes positions par hash et FEN de la première expérience, pas de réutilisation des 200 ouvertures. 400 jeux appariés par couleurs sur le même cœur, ordre équilibré. Analyse principale au terme des 400 jeux, pas d'arrêt par effet observé.
- Critère principal : Elo à partir des 200 paires et IC95 % bootstrap sur paires (20 000 rééchantillons, seed 826431) positif, pas de conclusion positive si IC traverse 0. Tous jeux compris (nulles de règles/cap séparées).
- Temps : les binaires existants ne permettent pas de récupérer un dernier coup valide à l'instant exact d'un délai externe. Les tuer à 200 ms détruirait leur état, et les déclarer perdants de force pour un retard ponctuel changerait le jeu. Le test principal reste nominal, avec mesure du temps réel/CPU, profondeur, NPS, dépassements. Le délai technique du pilote passe à 120 s (30 s précédemment), une panne arrête le calcul pour contrôle, jamais imputée à un résultat.
- Sensibilité temporelle secondaire prédéfinie : pour chaque jeu, le premier coup dont le wall-time interne dépasse strictement 200 ms (puis fenêtres tolérantes 240 et 300 ms) entraîne une perte virtuelle pour le moteur concerné ; sinon résultat observé. Analyse appariée de ces trois scores ombres et IC95 % ; compter les perdants par arm et jeux dont résultat change, dépassements et somme des excès. Cela constitue une mesure de robustesse au temps, pas un véritable tournoi à pendule et pas une correction rétrospective du verdict primaire : le résultat principal ne dépend pas des délais. Un vrai test à pendule stricte nécessitera un mécanisme de deadline avec retour de meilleur coup validé, appliqué symétriquement aux deux moteurs, puis une nouvelle expérience.
- Aucun déploiement. Lancement seul (après libération des deux cœurs) : `python -u match.py >> match.log 2>&1`. Reprise idempotente via verrou `match.lock` et journaux fsync par jeu.

## Fichiers exacts

- [PROTOCOL.md](confirmation-200ms/PROTOCOL.md)
- [manifest.sha256](confirmation-200ms/manifest.sha256)
- [match.py](confirmation-200ms/match.py)
- [report.py](confirmation-200ms/report.py)
- [openings.json](confirmation-200ms/openings.json)
- [driver.cpp](confirmation-200ms/driver.cpp)

Les binaires et poids ne sont pas publiés. Le manifeste enregistre leurs empreintes SHA-256. Les ouvertures sont disjointes du premier tournoi par hash et FEN. Le score primaire est le résultat nominal après 400 parties ; les analyses de dépassement sont des sensibilités, non un véritable tournoi à pendule. Résultat définitif à publier séparément.
