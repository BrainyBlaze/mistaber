commentator(shach).
commentator(taz).
commentator(pri_megadim).
commentator(pri_chadash).
interprets(shach, mechaber).
interprets(taz, mechaber).
interprets(pri_megadim, shach).
interprets(pri_megadim, taz).
interprets(pri_chadash, mechaber).
interpretation_precedence(mechaber, taz, 1).
interpretation_precedence(mechaber, shach, 2).
interpretation_precedence(mechaber, pri_chadash, 3).
interpretation(Comm, Rule, adds_condition(Cond)) :- adds_condition(Comm, Rule, Cond).
interpretation(Comm, Rule, removes_condition(Cond)) :- removes_condition(Comm, Rule, Cond).
interpretation(Comm, Rule, restricts_to(Scope)) :- restricts_scope(Comm, Rule, Scope).
interpretation(Comm, Rule, expands_to(Scope)) :- expands_scope(Comm, Rule, Scope).
effective_precedence(Authority, Comm, Prec) :- config_interp_precedence(Comm, Prec), interprets(Comm, Authority).
effective_precedence(Authority, Comm, Prec) :- interpretation_precedence(Authority, Comm, Prec), not config_interp_precedence(Comm, _).
superseded_interpretation(Authority, Rule, Comm1) :- interpretation(Comm1, Rule, I1), interpretation(Comm2, Rule, I2), interprets(Comm1, Authority), interprets(Comm2, Authority), Comm1 != Comm2, effective_precedence(Authority, Comm1, Prec1), effective_precedence(Authority, Comm2, Prec2), Prec2 > Prec1, conflicts(I1, I2).
effective_interpretation(Authority, Rule, Interp) :- interpretation(Comm, Rule, Interp), interprets(Comm, Authority), not superseded_interpretation(Authority, Rule, Comm).
conflicts(adds_condition(C), removes_condition(C)) :- interpretation(_, _, adds_condition(C)), interpretation(_, _, removes_condition(C)).
conflicts(removes_condition(C), adds_condition(C)) :- interpretation(_, _, removes_condition(C)), interpretation(_, _, adds_condition(C)).
conflicts(restricts_to(S), expands_to(S)) :- interpretation(_, _, restricts_to(S)), interpretation(_, _, expands_to(S)).
conflicts(expands_to(S), restricts_to(S)) :- interpretation(_, _, expands_to(S)), interpretation(_, _, restricts_to(S)).
#show commentator/1.
#show interprets/2.
#show interpretation/3.
#show effective_interpretation/3.
#show interpretation_precedence/3.