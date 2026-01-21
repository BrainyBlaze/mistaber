% mistaber/ontology/base/context.lp
% Context-related predicates and rules

% Default context is normal
context(ctx_normal).
context(ctx_hefsed).
context(ctx_shaat_hadchak).

% Context hierarchy (hefsed and shaat_hadchak allow more leniency)
more_lenient_context(ctx_hefsed, ctx_normal).
more_lenient_context(ctx_shaat_hadchak, ctx_normal).
more_lenient_context(ctx_shaat_hadchak, ctx_hefsed).

% Transitive leniency
more_lenient_transitive(C1, C2) :- more_lenient_context(C1, C2).
more_lenient_transitive(C1, C3) :- more_lenient_context(C1, C2), more_lenient_transitive(C2, C3).

% Context-based permission inheritance
% What's permitted in stricter context is permitted in more lenient
permitted(W, A, F, C_lenient) :-
    permitted(W, A, F, C_strict),
    more_lenient_transitive(C_lenient, C_strict).

% Context applicability
context_applies(ctx_hefsed) :- hefsed_condition_met.
context_applies(ctx_shaat_hadchak) :- shaat_hadchak_condition_met.
context_applies(ctx_normal) :- not context_applies(ctx_hefsed), not context_applies(ctx_shaat_hadchak).
