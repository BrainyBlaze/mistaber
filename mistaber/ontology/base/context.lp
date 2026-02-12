context(ctx_normal).
context(ctx_hefsed).
context(ctx_shaat_hadchak).
more_lenient_context(ctx_hefsed, ctx_normal).
more_lenient_context(ctx_shaat_hadchak, ctx_normal).
more_lenient_context(ctx_shaat_hadchak, ctx_hefsed).
more_lenient_transitive(C1, C2) :- more_lenient_context(C1, C2).
more_lenient_transitive(C1, C3) :- more_lenient_context(C1, C2), more_lenient_transitive(C2, C3).
permitted(W, A, F, C_lenient) :- permitted(W, A, F, C_strict), more_lenient_transitive(C_lenient, C_strict).
context_applies(ctx_hefsed) :- hefsed_condition_met.
context_applies(ctx_shaat_hadchak) :- shaat_hadchak_condition_met.
context_applies(ctx_normal) :- not context_applies(ctx_hefsed), not context_applies(ctx_shaat_hadchak).