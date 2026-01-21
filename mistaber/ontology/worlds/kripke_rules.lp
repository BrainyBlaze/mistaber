% mistaber/ontology/worlds/kripke_rules.lp
% Kripke semantics rules for truth propagation

% === Truth Propagation ===

% Local assertions hold in their world
holds(Prop, W) :-
    asserts(W, Prop),
    world(W).

% Inherit from accessible (parent) worlds
holds(Prop, W_child) :-
    accessible(W_child, W_parent),
    holds(Prop, W_parent),
    not overridden(Prop, W_child).

% Override mechanism
overridden(Prop, W) :-
    override(W, Prop, _).

% === Transitive Accessibility ===

accessible_transitive(W1, W2) :- accessible(W1, W2).
accessible_transitive(W1, W3) :-
    accessible(W1, W2),
    accessible_transitive(W2, W3).

% === Show Directives ===
#show holds/2.
#show overridden/2.
#show accessible_transitive/2.
