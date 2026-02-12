yad_soledet_threshold(45).
ben_yomo(V) :- vessel(V), hours_since_use(V, H), H < 24.
eino_ben_yomo(V) :- vessel(V), hours_since_use(V, H), H >= 24.
kavush_complete(F, V) :- soaking(F, V), hours_soaking(F, V, H), H >= 24.
pagum(V) :- eino_ben_yomo(V), not used_with_davar_charif(V).
not_pagum(V) :- vessel(V), ben_yomo(V).
not_pagum(V) :- eino_ben_yomo(V), used_with_davar_charif(V).
is_yad_soledet(F) :- food(F), temperature_celsius(F, T), yad_soledet_threshold(Threshold), T >= Threshold.