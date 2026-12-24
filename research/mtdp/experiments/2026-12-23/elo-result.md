# Tournoi Elo Jass — résultat final (24 décembre 2026)

**400 parties / 200 paires terminées à 04 h 14 min 41 s (Europe/Paris).** Le candidat ALL+D_K obtient **+28,73 Elo**, IC95 % bootstrap par ouverture **[+4,34 ; +52,51]**. Score 54,125 % ; 158 victoires, 117 nulles et 125 défaites. Les deux moteurs utilisent exactement les mêmes poids CURRICULUM. Ce résultat valide un gain de force dans ce protocole particulier, pas une généralisation à toutes les cadences ou à d'autres adversaires.

## Protocole et vérification

- Témoin Jass commit `03c0c0b1532d08d2a262aeb240332c11f6e053d6`, candidat ALL+D_K (A/B/C/E/F/P/Q/R/L + distance géométrique D_K, voir patch et journal). Poids inchangés SHA-256 `319d174f4b548b1655aad4bb30d4c6dc86c08dd715c9c23f8b19ba1937dc0be1`.
- 200 ouvertures distinctes, 50 pour chacune des quatre longueurs 4/6/8/10 demi-coups, seeds 371318/617419/831119/991211 ; deux couleurs, même cœur pour une paire, ordre équilibré. Ouvertures dans [openings.json](openings.json), SHA-256 `dae950f1b8034cf748985c087a90fd429f7b16ca03b441c0e63e8232bb5fc77b`.
- 100 ms nominaux par coup, un thread et TT 16 Mio par moteur, profondeur maximale 64, deux cœurs, sans livre ; TT conservée au sein d'une partie et réinitialisée entre parties, cap 300 demi-coups. Légalité et concordance des états vérifiées par les deux binaires à chaque coup.
- 400 identifiants (ouverture,couleur) uniques couvrent exactement le plan ; aucun jeu manquant, 63 085 demi-coups enregistrés, longueur du journal de chaque partie égale au nombre déclaré. Empreintes du manifeste toutes vérifiées après achèvement. Pas de modification de production.

## Résultat apparié

| Mesure | Valeur |
|---|---:|
| Victoires / nulles / défaites candidat | 158 / 117 / 125 |
| Points | 216,5/400 |
| Score | 54,125 % |
| Elo = 400 log10(score/(1-score)) | +28,7287 |
| IC95 % (20 000 rééchantillonnages de paires, seed 826431) | [+4,3432 ; +52,5116] |
| IC95 % stratifié (50 paires rééchantillonnées par strate) | [+4,3432 ; +52,5116] |
| Scores blancs/noirs candidat | 52,50 % / 55,75 % |

Pentanomial (score moyen par paire : nombre) : 0:11, 0,25:32, 0,5:90, 0,75:47, 1:20. Nulles : 69 par répétition D3, 29 D25, 19 au cap expérimental (4,75 % des parties). 148 victoires des noirs, 135 des blancs. Scores par strate 4/6/8/10 : 59 %, 52 %, 55 %, 50,5 % (respectivement +63,2 / +13,9 / +34,9 / +3,5 Elo), 50 paires chacune ; tailles insuffisantes pour conclusions séparées.

## Coût et profondeur

| Mesure agrégée | Témoin | ALL+D_K |
|---|---:|---:|
| Nœuds | 3 131 477 897 | 4 083 202 308 |
| Temps réel recherche (s) | 2 595,195 | 2 548,647 |
| CPU recherche (s) | 2 591,312 | 2 545,298 |
| Nombre de coups | 31 539 | 31 546 |
| Temps réel moyen (ms/coup) | 82,285 | 80,791 |
| Nœuds/s (nœuds / temps réel) | 1 206 645 | 1 602 106 |
| Profondeur moyenne | 17,049 | 17,742 |
| Coups >120 ms | 125 | 113 |
| Coups >150 ms | 67 | 64 |
| Maximum (ms) | 22 959,9 | 17 806,4 |

**+32,77 % de débit**, +0,693 profondeur moyenne ; +30,39 % de nœuds totaux, pour −1,79 % de temps réel agrégé. Les rares dépassements sévères de temps dans les finales existent pour les deux moteurs ; le protocole mesure une cadence *nominale*, non une pendule stricte. Les nombres de coups et temps agrégés dépendent des parties jouées ; ne pas assimiler ce rapport à une économie de CPU à nœuds exactement égaux.

## Décision et suites

Ce résultat est encourageant et l'IC par paire exclut zéro sur le lot prévu. Il ne démontre ni une amélioration universelle ni une garantie de force théorique, ni l'équivalence sous contrainte de temps stricte. Le gain de débit confirme le bénéfice pratique des simplifications exactes. Recommander une validation indépendante (ouvertures disjointes, cadence plus longue, gestion stricte du temps et contrôle des dépassements), compilation du patch empaqueté contre le commit témoin et suites de régression avant déploiement. Mesurer ensuite D_COL versus D_K et les nouveaux objectifs d'apprentissage décisionnel sans confondre modification des poids et accélération du moteur. Aucune modification ni fusion de production.

## Intégrité et données de résultat

Scripts : [match.py](match.py), [report.py](report.py), [driver.cpp](driver.cpp), [manifest.sha256](manifest.sha256). Empreintes des journaux bruts conservés localement (non inclus) :

- games_4.jsonl : `1c65fc4b5a458fe5273b1a03be21a6f1520f897e442d9dc5b96783aa5cc61ba8`
- games_5.jsonl : `d6270ced3fa90c428cae4f663c6b32a16b00f6819b9f7d637808f7acffcdea81`

Scores par couleur pour chaque ouverture (données suffisantes pour reproduire W/N/P, pentanomial, Elo et bootstrap par paire ; l'ordre de rééchantillonnage peut faire légèrement varier l'IC avec la même seed) :

```csv
id,opt_white,opt_black
0,0.5,0.5
1,0.5,1.0
2,0.5,1.0
3,0.5,0.5
4,0.5,0.0
5,0.0,1.0
6,0.5,0.5
7,0.0,1.0
8,1.0,0.5
9,1.0,0.5
10,1.0,1.0
11,1.0,1.0
12,0.0,0.5
13,0.5,1.0
14,0.5,1.0
15,1.0,1.0
16,1.0,1.0
17,0.5,1.0
18,1.0,0.5
19,1.0,0.0
20,0.5,1.0
21,1.0,1.0
22,0.0,0.5
23,1.0,0.5
24,0.0,0.0
25,0.5,1.0
26,0.5,0.0
27,0.5,1.0
28,1.0,0.0
29,1.0,0.5
30,0.5,1.0
31,1.0,0.0
32,1.0,0.0
33,0.0,1.0
34,0.0,1.0
35,0.0,0.5
36,0.0,1.0
37,1.0,1.0
38,1.0,1.0
39,0.0,0.0
40,1.0,0.0
41,1.0,0.0
42,1.0,0.0
43,1.0,0.5
44,0.0,0.0
45,0.0,0.5
46,1.0,1.0
47,1.0,0.0
48,0.0,0.5
49,0.5,0.5
50,1.0,1.0
51,1.0,0.0
52,0.0,0.5
53,1.0,0.0
54,1.0,0.0
55,0.5,1.0
56,0.5,0.5
57,1.0,0.5
58,0.5,0.0
59,0.0,1.0
60,0.5,0.5
61,0.0,0.5
62,0.5,1.0
63,0.0,1.0
64,1.0,0.5
65,1.0,1.0
66,0.0,0.0
67,1.0,0.0
68,0.0,0.5
69,0.0,1.0
70,0.5,0.5
71,0.5,0.0
72,0.0,1.0
73,1.0,1.0
74,1.0,0.0
75,1.0,0.5
76,0.5,1.0
77,0.0,0.5
78,0.0,0.5
79,0.0,1.0
80,0.0,0.0
81,0.0,1.0
82,0.5,0.5
83,1.0,1.0
84,0.5,0.0
85,1.0,0.0
86,0.5,1.0
87,1.0,0.0
88,0.0,0.0
89,1.0,0.0
90,0.5,0.5
91,0.5,0.5
92,0.0,0.5
93,0.5,1.0
94,0.0,1.0
95,1.0,1.0
96,0.0,1.0
97,0.5,1.0
98,0.5,1.0
99,0.0,0.5
100,0.5,0.5
101,0.0,1.0
102,0.0,1.0
103,1.0,1.0
104,0.5,1.0
105,0.5,0.5
106,0.5,0.0
107,0.5,1.0
108,1.0,1.0
109,0.5,0.5
110,0.5,0.5
111,1.0,0.0
112,0.0,1.0
113,1.0,0.5
114,0.0,0.5
115,1.0,0.0
116,1.0,0.0
117,1.0,0.0
118,0.5,0.0
119,1.0,0.0
120,0.0,1.0
121,0.5,0.5
122,0.5,1.0
123,0.0,0.5
124,0.0,1.0
125,0.0,0.0
126,1.0,1.0
127,1.0,0.0
128,0.5,0.0
129,1.0,1.0
130,0.0,0.5
131,1.0,0.0
132,0.5,0.5
133,0.5,0.0
134,0.5,1.0
135,1.0,0.5
136,1.0,0.0
137,0.0,1.0
138,1.0,0.5
139,1.0,0.5
140,0.5,1.0
141,1.0,0.0
142,0.0,1.0
143,1.0,0.5
144,0.0,1.0
145,0.5,1.0
146,0.0,1.0
147,1.0,1.0
148,0.0,0.5
149,0.5,0.0
150,1.0,0.5
151,0.0,0.0
152,1.0,0.5
153,0.0,1.0
154,0.0,0.5
155,0.0,1.0
156,0.5,1.0
157,1.0,0.0
158,0.0,0.5
159,1.0,0.5
160,0.0,1.0
161,0.0,1.0
162,0.0,1.0
163,1.0,0.5
164,0.5,1.0
165,0.5,1.0
166,0.0,1.0
167,0.0,0.0
168,0.0,0.0
169,0.5,1.0
170,1.0,1.0
171,0.5,0.5
172,1.0,0.0
173,0.0,0.0
174,0.0,1.0
175,0.5,0.0
176,0.5,1.0
177,0.0,0.5
178,1.0,0.0
179,1.0,0.0
180,1.0,0.0
181,0.0,1.0
182,1.0,0.5
183,0.0,1.0
184,0.0,1.0
185,0.0,0.5
186,1.0,0.0
187,0.0,0.5
188,1.0,1.0
189,0.5,0.5
190,0.0,1.0
191,1.0,0.0
192,0.0,1.0
193,1.0,0.0
194,1.0,0.0
195,1.0,0.0
196,1.0,0.0
197,0.5,1.0
198,0.5,0.5
199,1.0,0.0
```
