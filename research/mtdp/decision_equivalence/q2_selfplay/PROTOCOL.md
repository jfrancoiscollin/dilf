# MTDP Q2 · Cohorte autojouée originale, avant scores (v1)

256 parties, deux couleurs permutées par ouverture, 128 ouvertures de 10
demi-coups tirés depuis la position standard. Les 64 ouvertures par partition
sont affectées par hachage du plateau canonique au 4e demi-coup ; pas de
famille partagée entre référence et test. Rejeter les mêmes positions de
sortie d’ouverture et les ouvertures se terminant trop tôt. Générateur sur
règles épinglées king-origin-v1 ; deux politiques jouant les coups légaux,
poids matériels et de placement explicites, une part de variété aléatoire.
Pas d’archives, de livre ni de réseau entraîné pour générer les coups.
Graines et paramètres fixés dans le script ; pas de remplacement selon un score.

Journaliser tous les FEN et chemins complets de prises ; vérifier chaque
transition. Arrêt sans coup, répétition, 50 demi-coups de dames sans prise,
ou plafond à 160 demi-coups. Ne pas traiter les arrêts au plafond comme une
nulle ni employer le résultat des parties pour Q2.

Positions candidates aux demi-coups 24, 30, …, 90 inclus, seulement si un
coup a été joué après. Inclure les prises, dames et coups forcés dans les
dénominateurs du futur fallback. Exclure les FEN présents dans la partition
opposée même hors des cibles, dans le registre historique conservateur
acquis et dans les deux snapshots R2 (y compris les fichiers dérivés).
Dédupliquer par FEN avant scores. Écarter une partie entière si sa trajectoire
complète correspond à une empreinte publiée. Registre historique connu,
pas une assertion sur toute l’histoire des parties. Si cache indisponible
ou contradictoire, corpus reste en préadmission ; pas de lecture de scores.

Le futur Q2 est une évaluation prospective **autojouée**, pas humaine.
La comparaison doit conserver toutes les actions, fixer avant score
la stratégie de transfert, le fallback, la référence et ses budgets, puis
rapporter couverture, optimum avec ex æquo et regret. Un motif local
sans bijection valable s’abstient ; les intervalles sont regroupés par
famille d’ouverture, jamais par position. Aucun réglage à partir du test.
