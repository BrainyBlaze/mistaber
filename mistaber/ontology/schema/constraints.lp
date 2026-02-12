has_contents(M) :- mixture(M), contains(M, _).
has_makor(R) :- rule(R), makor(R, _).
has_scope(R) :- rule(R), scope(R, _).
ancestor(W1, W2) :- inherits(W1, W2).
ancestor(W1, W3) :- inherits(W1, W2), ancestor(W2, W3).
:- food(F), not food_type(F, basar), not food_type(F, chalav), not food_type(F, parve), not classification_unknown(F).
:- mixture(M), not has_contents(M).
:- rule(R), not has_makor(R).
:- rule(R), not has_scope(R).
:- ancestor(W, W).
:- forbidden(_, A, _, _), not action_type(A).
:- permitted(_, A, _, _), not action_type(A).
:- forbidden(_, _, _, C), not context_type(C).
:- permitted(_, _, _, C), not context_type(C).
:- madrega(_, M), not madrega_type(M).
:- policy(_, P, _), not policy_type(P).
:- policy(_, P, V), not policy_value(P, V).