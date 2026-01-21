% mistaber/dsl/builtins/measures.lp
% Measurement builtin rules for HLL

% Re-export shiur definitions
#include "../../ontology/base/shiur.lp".

% Convenience predicates for checking shiurim

% Check if amount is halachically significant
shiur_significant(F, achiila) :-
    food(F),
    above_shiur(F, k_zayit).

shiur_significant(M, taarovet) :-
    mixture(M),
    not nullified(M).

% Check taste threshold
has_taam(M, F) :-
    mixture(M),
    contains(M, F),
    not nullified(M),
    noten_taam(M, F).

% Noten taam check (simplified - would need actual taste data)
noten_taam(M, F) :-
    mixture(M),
    contains(M, F),
    ratio(M, R),
    R < 60.
