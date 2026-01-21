% mistaber/engine/priorities.lp
% World Activation, Override Logic, and Priority Resolution
% Per HSRS Design Doc Sections 7.2, 7.3, 7.4
%
% This module implements Kripke-style multi-world reasoning where:
% - Rules are activated in worlds based on scope and inheritance
% - Child worlds can override parent rules (conditionally or unconditionally)
% - Diamond inheritance conflicts are detected and resolved via priority/3

% ============================================================
% ANCESTOR RELATION (Transitive Closure of Accessibility)
% ============================================================

% Direct parent is ancestor
ancestor(W_child, W_parent) :-
    world(W_child),
    world(W_parent),
    accessible(W_child, W_parent).

% Transitive closure: grandparent and beyond
ancestor(W1, W3) :-
    world(W1),
    world(W3),
    accessible(W1, W2),
    ancestor(W2, W3).

% ============================================================
% RULE ACTIVATION
% ============================================================

% A rule is active in a world if directly scoped to that world
active_in_world(R, W) :-
    rule(R),
    world(W),
    scope(R, W),
    not overridden_in(R, W).

% A rule is active in a world if scoped to an ancestor and not overridden
active_in_world(R, W) :-
    rule(R),
    world(W),
    scope(R, W_ancestor),
    ancestor(W, W_ancestor),
    not overridden_in(R, W).

% ============================================================
% OVERRIDE SEMANTICS
% ============================================================

% A rule is overridden in a world if another rule overrides it and the override applies
overridden_in(R, W) :-
    rule(R),
    world(W),
    overrides(R_child, R, W, Override_type),
    active_override(R_child, R, W, Override_type).

% An override is active if the overriding rule is scoped directly to the world
% and the override condition is satisfied
active_override(R_child, R_parent, W, Override_type) :-
    rule(R_child),
    rule(R_parent),
    world(W),
    overrides(R_child, R_parent, W, Override_type),
    scope(R_child, W),
    override_applies(R_child, R_parent, W, Override_type).

% An override is also active if scoped to an ancestor of W
active_override(R_child, R_parent, W, Override_type) :-
    rule(R_child),
    rule(R_parent),
    world(W),
    overrides(R_child, R_parent, W, Override_type),
    scope(R_child, W_scope),
    ancestor(W, W_scope),
    override_applies(R_child, R_parent, W, Override_type).

% Unconditional override always applies
override_applies(R1, R2, W, always) :-
    rule(R1),
    rule(R2),
    world(W),
    overrides(R1, R2, W, always).

% Conditional override applies when condition holds
override_applies(R1, R2, W, condition(C)) :-
    rule(R1),
    rule(R2),
    world(W),
    overrides(R1, R2, W, condition(C)),
    condition_holds(C).

% ============================================================
% DIAMOND INHERITANCE CONFLICT DETECTION
% ============================================================

% Detect conflict: world inherits from two parents with same topic but different conclusions
% This fires when:
% 1. A world W has two different parent worlds W1 and W2
% 2. Rules in W1 and W2 conclude different positions on the same topic
% 3. No priority is declared to resolve the conflict

conflict(W, topic(Topic)) :-
    world(W),
    world(W1),
    world(W2),
    accessible(W, W1),
    accessible(W, W2),
    W1 != W2,
    active_in_world(R1, W1),
    active_in_world(R2, W2),
    rule_concludes(R1, position(Topic, Val1)),
    rule_concludes(R2, position(Topic, Val2)),
    Val1 != Val2,
    not priority(W1, W2, W),
    not priority(W2, W1, W).

% ============================================================
% DIAMOND INHERITANCE RESOLUTION VIA PRIORITY
% ============================================================

% Resolution exists when a priority is declared for the conflict
% Case 1: W1 has priority over W2
has_resolution(W, topic(Topic)) :-
    world(W),
    world(W1),
    world(W2),
    accessible(W, W1),
    accessible(W, W2),
    W1 != W2,
    active_in_world(R1, W1),
    active_in_world(R2, W2),
    rule_concludes(R1, position(Topic, _)),
    rule_concludes(R2, position(Topic, _)),
    priority(W1, W2, W).

% Case 2: W2 has priority over W1
has_resolution(W, topic(Topic)) :-
    world(W),
    world(W1),
    world(W2),
    accessible(W, W1),
    accessible(W, W2),
    W1 != W2,
    active_in_world(R1, W1),
    active_in_world(R2, W2),
    rule_concludes(R1, position(Topic, _)),
    rule_concludes(R2, position(Topic, _)),
    priority(W2, W1, W).

% Determine the winning rule based on priority
priority_winner(R, W) :-
    world(W),
    world(W_preferred),
    world(W_less),
    accessible(W, W_preferred),
    accessible(W, W_less),
    priority(W_preferred, W_less, W),
    active_in_world(R, W_preferred),
    rule_concludes(R, position(Topic, _)),
    active_in_world(R2, W_less),
    rule_concludes(R2, position(Topic, _)),
    R != R2.

% ============================================================
% DERIVE CONCLUSIONS
% ============================================================

% Direct derivation from active rules when conditions are met
derives(W, Conclusion) :-
    world(W),
    active_in_world(R, W),
    rule_concludes(R, Conclusion),
    rule_conditions_met(R).

% Derivation in specific world (for priority-based resolution)
derives_in_world(W, Conclusion) :-
    world(W),
    active_in_world(R, W),
    rule_concludes(R, Conclusion).

% ============================================================
% SHOW DIRECTIVES
% ============================================================

#show active_in_world/2.
#show overridden_in/2.
#show conflict/2.
#show has_resolution/2.
#show derives/2.
#show derives_in_world/2.
#show ancestor/2.
#show priority_winner/2.
