# Correction métadonnée promotion — fusion validée

JF a explicitement autorisé la fusion après CI verte le 24 décembre à 23h08. PR [#1098](https://github.com/jfrancoiscollin/jass/pull/1098), head `483910f6a76d99883ee9490294b40c119b5b5a6a`, base RC2 `376bad580bf710944ecd14780c680dfa2629c9cc`. Trois workflows préfusion réussis : technical-incident-register (51675362979), retirement-readiness (51675363005), build (51675362983). Fusion vérifiée à 23h08:30 Paris : develop `037f8edd52c034edc7748bff5f0d65e63125bce4`. Les poids sont inchangés. CI post-fusion encore à vérifier. Les 338 parties du benchmark RC2–Scan restent attribuées au binaire original; jamais les mélanger avec ce correctif. Aucune affirmation de gain Elo.

Contrôle 23h29 Paris : workflow post-fusion build 51675672129 **success**, jobs test Python, build WASM, build & test native tous success, demo Pages skipped. Retirement-readiness 51675672126 success. JF informé, suivi terminé.
