% mistaber/ontology/schema/constraints.lp
% Integrity constraints for HSRS ontology

% Every food must have exactly one top-level classification
% (basar, chalav, or parve) unless explicitly marked unknown
:- food(F),
   not food_type(F, basar),
   not food_type(F, chalav),
   not food_type(F, parve),
   not classification_unknown(F).

% A mixture must contain at least one food
:- mixture(M), not has_contents(M).
has_contents(M) :- mixture(M), contains(M, _).

% Rules must have at least one makor
:- rule(R), not has_makor(R).
has_makor(R) :- rule(R), makor(R, _).

% Rules must be scoped to a world
:- rule(R), not has_scope(R).
has_scope(R) :- rule(R), scope(R, _).

% World inheritance must be acyclic
ancestor(W1, W2) :- inherits(W1, W2).
ancestor(W1, W3) :- inherits(W1, W2), ancestor(W2, W3).
:- ancestor(W, W).

% Valid action type check
:- forbidden(_, A, _, _), not action_type(A).
:- permitted(_, A, _, _), not action_type(A).

% Valid context type check
:- forbidden(_, _, _, C), not context_type(C).
:- permitted(_, _, _, C), not context_type(C).

% Valid madrega type check
:- madrega(_, M), not madrega_type(M).

% Valid policy type and value check
:- policy(_, P, _), not policy_type(P).
:- policy(_, P, V), not policy_value(P, V).
