% mistaber/engine/preferences.lp
% asprin Preference Specification for Deterministic Outcome Selection
%
% This module defines preference criteria for selecting among multiple stable
% models when the ontology admits more than one outcome. The preferences are
% written in asprin's native syntax and can be used by running `asprin` in place
% of `clingo`.
%
% Preference hierarchy (highest to lowest priority):
% 1. madrega (obligation level): d_oraita > d_rabanan > minhag > chumra
% 2. safek handling: avoid kula in safek d'oraita; avoid chumra in safek d'rabanan
% 3. world priority: explicit priority declarations between halachic worlds
% 4. tie-breaker: prefer rules with more direct sources (makor) when competing
%
% Usage:
%   asprin <ontology-files...> <engine-files...> preferences.lp --models 1

% ============================================================
% MADREGA (OBLIGATION LEVEL) WEIGHTS
% ============================================================
%
% Higher weight = stronger normative force = preferred in conflict resolution.
% These weights directly reflect the halachic principle that:
% - Biblical commandments (d'oraita) take precedence over rabbinic (d'rabanan)
% - Rabbinic commandments take precedence over customs (minhag)
% - Customs take precedence over voluntary stringencies (chumra)

madrega_weight(d_oraita, 100).
madrega_weight(d_rabanan, 50).
madrega_weight(minhag, 25).
madrega_weight(chumra, 10).

% ============================================================
% RULE WEIGHTS (HELPERS)
% ============================================================
% Map rules to a numeric madrega weight. Rules without an explicit madrega are
% treated as d_rabanan by default.
rule_madrega_weight(R, N) :-
    rule(R),
    madrega(R, M),
    madrega_weight(M, N).

rule_madrega_weight(R, N) :-
    rule(R),
    not madrega(R, _),
    madrega_weight(d_rabanan, N).

active_rule_madrega_weight(W, R, N) :-
    active_in_world(R, W),
    rule_madrega_weight(R, N).

% Tie-breaker: count direct sources (makor) for a rule.
rule_source_count(R, N) :-
    rule(R),
    N = #count { S : makor(R, S) }.

active_rule_source_count(W, R, N) :-
    active_in_world(R, W),
    rule_source_count(R, N).

% ============================================================
% RULING PREFERENCE BY MADREGA
% ============================================================
%
% Prefer models that activate higher-madrega rules. This is expressed as a
% weighted maximization over active rules.
%
% Note: This preference is meaningful only when the solver has competing models
% with different active rule sets (e.g. via overrides or non-deterministic rule
% activation). It is designed to be extended as the rule meta-layer evolves.

#preference(ruling_by_madrega, more(weight)) {
    N,W,R :: active_rule_madrega_weight(W, R, N)
}.

% ============================================================
% WORLD PRIORITY PREFERENCE
% ============================================================
%
% When comparing outcomes across different halachic worlds (e.g., Mechaber
% vs Rema), respect explicit priority declarations.
%
% Poset semantics: worlds form a partial order based on priority/3.

#preference(world_priority, poset) {
    world(W);
    % World W1 is preferred over W2 if priority(W1, W2, _) is declared.
    world(W1) >> world(W2) : priority(W1, W2, _)
}.

% ============================================================
% SAFEK PREFERENCES (AVOID UNDESIRED RESOLUTIONS)
% ============================================================
%
% When a safek exists, avoid:
% - kula (permitted) in safek d'oraita
% - chumra (forbidden) in safek d'rabanan
%
% We encode this as a weighted *minimization* of "undesired" derivations.

safek_bad_doraita(W, Act, F, Ctx) :-
    safek(forbidden, W, Act, F, Ctx),
    madrega_of_safek(W, Act, F, Ctx, d_oraita),
    derives(W, permitted(Act, F, Ctx)).

safek_bad_drabanan(W, Act, F, Ctx) :-
    safek(forbidden, W, Act, F, Ctx),
    madrega_of_safek(W, Act, F, Ctx, d_rabanan),
    derives(W, forbidden(Act, F, Ctx)).

#preference(safek_doraita, less(weight)) {
    1000,W,Act,F,Ctx :: safek_bad_doraita(W, Act, F, Ctx)
}.

#preference(safek_drabanan, less(weight)) {
    100,W,Act,F,Ctx :: safek_bad_drabanan(W, Act, F, Ctx)
}.

% ============================================================
% SPECIFICITY / QUALITY TIE-BREAKER
% ============================================================
%
% The current ontology does not expose a stable, machine-checkable notion of
% "number of conditions in the rule body" across all rule sources. As a
% production-grade tie-breaker, we use the number of direct sources (makor)
% attached to a rule as a proxy for specificity/grounding.

#preference(specificity, more(weight)) {
    N,W,R :: active_rule_source_count(W, R, N)
}.

% ============================================================
% COMBINED PREFERENCE ORDERING
% ============================================================
%
% Lexicographic composition enforces the hierarchy above: earlier criteria
% dominate later ones.

#preference(combined, lexico) {
    1 :: **ruling_by_madrega;
    2 :: **safek_doraita;
    3 :: **safek_drabanan;
    4 :: **world_priority;
    5 :: **specificity
}.

% ============================================================
% OPTIMIZE DIRECTIVE
% ============================================================
%
% Tell asprin to optimize using the combined preference ordering.
% This produces deterministic outcomes based on the preference hierarchy.

#optimize(combined).
