# CONTEXT30 + MTDP: high-n independent replication

Frozen same three V3 models, exact80k/depth12, one thread, cap300, 800 fresh common opening pairs seed20270381 SHA 86633dac8c7d95950535ca7d13d76c8b694b2055f17853e0e3937ffc43b81263. Both colors. 419184 excluded tree leaf occurrences. Explicit canonical board/trait color-rotation overlap audit against previous pool: zero. SHA check all game files for both cohorts, eight exits0 per match, zero stderr. Frozen candidate SHA588e1c4fec18e92bfc034718b277672ee0f3e88751b613ccebdc663b314e8ab7; native comparator611fe5f810cd9598bf2b4de6c9a1925155e9f8b2a696bfcbe143264548f42385; shuffle0444698be94e45c28a59a128cd07ba005c5c266bd927a7e89ee6c9fed2582ba5.

| Contrast | New 1600 W/D/L | Elo [95% paired CI] | Pooled 2000 W/D/L | Elo [95% stratified paired CI] |
|---|---:|---:|---:|---:|
| Aligned vs native without context |703/201/696|+1.52 [−8.25,+11.30]|886/246/868|+3.13 [−5.56,+11.82]|
| Aligned vs shuffled context |778/193/629|+32.45 [+22.18,+42.78]|960/237/803|+27.33 [+18.26,+36.62]|

20k pair resamples Python Random(20270382); pooled stratified resampling 200 original plus 800 replication pairs; remove whole cap-pairs for sensitivity. Replication uncapped both 771 pairs: +1.58 [−8.34,+11.50] and +31.18 [20.75,41.66]. Pooled uncapped respective965 and962 pairs: +2.88 [−5.94,11.53] and +26.60 [17.35,36.06]. New matches nodes 6,348,671,937 and 6,368,524,604; plies 193665 and194237.

Conclusion: aligned context contains useful state information compared to a marginal-matched permutation, but its incremental benefit relative to MTDP alone is not demonstrated. Do not equate causal alignment with useful net strength. Keep V2 as confirmed objective result and V3 as marginal evidence only. No promotion. Next target coverage/quality of search-aware labels with a matched low-label baseline and expanded training-only cohort, not blind retuning.
