# Diagnostic des défaites — première cohorte (24 décembre, 09h24)

Discovery sur le tournoi 100 ms complet (400 parties, 125 défaites du candidat), aucun nouveau calcul moteur. Les 63 085 demi-coups ont été rejoués, trait et FEN final exacts. Scores du point de vue du trait. Deux évaluations propres successives ≤ −150 sont un signal de déficit durable, non une preuve de perte. Le dernier score ≥ −50 avant le premier signal sert à isoler les décisions à réexaminer. Ne pas déduire une faute ou sa cause d'une chute de score.

| Mesure | Candidat, 125 défaites | Témoin, 158 défaites |
|---|---:|---:|
| Déficit durable détecté | 107 | 139 |
| Score ≥ −50 avant ce signal | 54 | 88 |
| Dernier score ≥ −50 à un tour du signal | 16 | 23 |
| Score initial ≤ −150 | 31 | 27 |
| Première alerte durable avec >24 pièces | 46 | 43 |
| 13–24 pièces | 43 | 62 |
| ≤12 pièces | 18 | 34 |
| Dépassement 150 ms sur le pivot sélectionné | 1 | 0 |

Les contrôles rappellent qu'une alerte n'est pas certaine : le candidat a 12 nulles et 3 victoires marquées par un déficit durable ; 7 défaites reviennent ensuite à un score ≥ −50. Dans les 16 pivots à un tour, 13 sont des paires de coups sans prise, 14 coups du candidat sont tranquilles. Trois cas ont le coup noir 13–18, sans preuve de motif commun. Exemple 52 blanc : 48–43 évalué +127, 24–29 en réponse, puis −307 ; cas 68 blanc : 3–26 évalué −20, 30–8 en réponse, puis −29990 (score de mat au sens du moteur). Ce sont des candidats, pas des erreurs validées.

## Dénominateurs

Parmi toutes les transitions admissibles (score propre initial ≥ −50, non mate, deux scores ultérieurs disponibles), alertes abruptes durables :

| Bras | Deux coups tranquilles | Au moins une prise |
|---|---:|---:|
| Candidat | 17 / 17 285 (0,098 %) | 4 / 6 506 (0,061 %) |
| Témoin | 30 / 17 094 (0,176 %) | 1 / 6 207 (0,016 %) |

Le grand nombre de coups tranquilles explique une partie de l'effet brut. Le candidat a même moins d'alertes dans cette strate que le témoin. Petits effectifs, observations corrélées, pas de test causal. Ne pas désigner une faiblesse systématique à partir de ces seules proportions.

## Prochain test

16 pivots, 16 contrôles non perdants appariés par phase, score, matériel, profondeur et ply, ouvertures de contrôle distinctes ; le cas 173 est présent dans les deux couleurs, traiter par cluster d'ouverture. Rejouer avec historique, comparer à budget croissant les deux Jass, puis **Scan 3.1** comme référence indépendante (meilleur coup et score relatif de l'action jouée, PV et motifs). Lancement approfondi après le tournoi à 200 ms pour préserver la mesure Elo. Priorité aux cas 52, 68, 195 et 47. Ne pas assimiler un désaccord entre moteurs à une preuve ; tablebase de finale seulement si convention compatible, puis validation sur les 200 ouvertures nouvelles. Le protocole est gelé avant analyse des motifs du tournoi indépendant.

## Artefacts

- [Protocole](loss-diagnostics/PLAN.md)
- [Crible descriptif](loss-diagnostics/diagnose.py), [dénominateurs et contrôles](loss-diagnostics/opportunities.py)
- [Résultats](loss-diagnostics/summary.txt), [dénominateurs](loss-diagnostics/opportunities.txt)
- [16 pivots](loss-diagnostics/shortlist.json), [16 contrôles associés](loss-diagnostics/matched_controls.json)
- Journaux complets 100 ms conservés dans le laboratoire d'expérience ; SHA-256 core4 `1c65fc4b5a458fe5273b1a03be21a6f1520f897e442d9dc5b96783aa5cc61ba8`, core5 `d6270ced3fa90c428cae4f663c6b32a16b00f6819b9f7d637808f7acffcdea81`. Les scripts attendent ces journaux et les ouvertures originelles, non inclus ici. Les positions présélectionnées et reçus sont inclus.
