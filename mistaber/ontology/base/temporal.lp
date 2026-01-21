% mistaber/ontology/base/temporal.lp
% Temporal reasoning predicates

% Ben yomo: vessel used within 24 hours
ben_yomo(V) :-
    vessel(V),
    hours_since_use(V, H),
    H < 24.

eino_ben_yomo(V) :-
    vessel(V),
    hours_since_use(V, H),
    H >= 24.

% Kavush: soaking for 24 hours transfers taste like cooking
kavush_complete(F, V) :-
    soaking(F, V),
    hours_soaking(F, V, H),
    H >= 24.

% Noten taam lifgam: taste that worsens (after 24 hours usually)
pagum(V) :-
    eino_ben_yomo(V),
    not used_with_davar_charif(V).

% Not pagum if used with sharp food
not_pagum(V) :-
    vessel(V),
    ben_yomo(V).

not_pagum(V) :-
    eino_ben_yomo(V),
    used_with_davar_charif(V).

% Yad soledet bo threshold (temperature that causes cooking)
% Default threshold (can be overridden by world/policy)
yad_soledet_threshold(45).  % Celsius, approximately

% Check if food is at yad soledet temperature
is_yad_soledet(F) :-
    food(F),
    temperature_celsius(F, T),
    yad_soledet_threshold(Threshold),
    T >= Threshold.
