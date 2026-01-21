% mistaber/dsl/builtins/temporal.lp
% Temporal builtin rules for HLL

% Re-export base temporal rules
#include "../../ontology/base/temporal.lp".

% Convenience predicates for HLL rules

% Check if vessel was recently used with specific food type
recently_used_for(V, Category) :-
    vessel(V),
    ben_yomo(V),
    last_used_for(V, F),
    food_type(F, Category).

% Time-based status changes
status_changed_by_time(V, ben_yomo, eino_ben_yomo) :-
    vessel(V),
    hours_since_use(V, H),
    H >= 24.
