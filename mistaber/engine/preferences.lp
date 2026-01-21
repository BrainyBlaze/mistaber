% mistaber/engine/preferences.lp
% asprin Preference Specification for Deterministic Outcome Selection
% Per HSRS Design Doc Section 9.2
%
% This module defines preference criteria for selecting among multiple valid
% answer sets. asprin extends clingo with preference handling to produce
% deterministic, principled outcomes when multiple rulings are possible.
%
% Preference hierarchy (highest to lowest priority):
% 1. madrega (obligation level): d_oraita > d_rabanan > minhag > chumra
% 2. world priority: explicit priority declarations between halachic worlds
% 3. rule specificity: more specific rules (more conditions) preferred
%
% Usage: Run with asprin instead of clingo:
%   asprin program.lp preferences.lp --opt-mode=optN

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
% CONDITION COUNT FOR SPECIFICITY
% ============================================================
%
% Count the number of conditions in a rule for specificity comparison.
% More conditions = more specific = preferred.
% This implements the principle of lex specialis (specific over general).

% Base case: no conditions means count of 0
condition_count(R, 0) :-
    rule(R),
    not has_condition(R).

% Helper: rule has at least one condition
has_condition(R) :- rule_condition(R, _).

% Count conditions using aggregate
condition_count(R, N) :-
    rule(R),
    has_condition(R),
    N = #count { C : rule_condition(R, C) }.

% ============================================================
% EFFECTIVE MADREGA FOR RULES
% ============================================================
%
% Determine the effective madrega for a rule, using default_madrega
% if no explicit madrega is declared.

effective_madrega(R, M) :-
    rule(R),
    madrega(R, M).

effective_madrega(R, M) :-
    rule(R),
    default_madrega(R, M),
    not madrega(R, _).

% Fallback for rules without any madrega declaration
effective_madrega(R, d_rabanan) :-
    rule(R),
    not madrega(R, _),
    not default_madrega(R, _).

% ============================================================
% NAMING ATOMS FOR PREFERENCES
% ============================================================
%
% asprin preferences operate on named elements. We create name/1 atoms
% that represent derivations and rule activations for preference comparison.

% Name for forbidden derivations in a world
name(derives_forbidden(W, Act, F, Ctx)) :-
    derives(W, forbidden(Act, F, Ctx)).

% Name for permitted derivations in a world
name(derives_permitted(W, Act, F, Ctx)) :-
    derives(W, permitted(Act, F, Ctx)).

% Name for active rules in a world
name(rule_active(R, W)) :-
    active_in_world(R, W).

% Name for rule conclusions
name(rule_conclusion(R, Conclusion)) :-
    rule_concludes(R, Conclusion).

% ============================================================
% RULING PREFERENCE BY MADREGA
% ============================================================
%
% Prefer outcomes derived from rules with higher madrega (obligation level).
% This implements the halachic meta-rule that biblical prohibitions take
% precedence over rabbinic permissions, etc.
%
% Subset semantics: we prefer a set S1 over S2 if S1 is a subset of S2
% and S1 contains the "better" elements according to our criteria.

#preference(ruling_by_madrega, subset) {
    % Prefer forbidden from higher madrega over permitted from lower madrega
    name(derives_forbidden(W, Act, F, Ctx)) :
        derives(W, forbidden(Act, F, Ctx)),
        active_in_world(R, W),
        rule_concludes(R, forbidden(Act, F, Ctx)),
        effective_madrega(R, M),
        madrega_weight(M, N)
    >>
    name(derives_permitted(W2, Act, F, Ctx)) :
        derives(W2, permitted(Act, F, Ctx)),
        active_in_world(R2, W2),
        rule_concludes(R2, permitted(Act, F, Ctx)),
        effective_madrega(R2, M2),
        madrega_weight(M2, N2),
        N > N2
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
    % World W1 is preferred over W2 if priority(W1, W2, _) is declared
    world(W1) > world(W2) : priority(W1, W2, _)
}.

% ============================================================
% SPECIFICITY PREFERENCE
% ============================================================
%
% Prefer more specific rules over more general ones.
% A rule is more specific if it has more conditions (requirements).
% This implements the halachic principle that specific rulings take
% precedence over general principles (klal v'prat).
%
% Subset semantics with condition count comparison.

#preference(specificity, subset) {
    % Prefer rule with more conditions
    name(rule_active(R1, W)) :
        active_in_world(R1, W),
        condition_count(R1, N1)
    >>
    name(rule_active(R2, W)) :
        active_in_world(R2, W),
        condition_count(R2, N2),
        N1 > N2
}.

% ============================================================
% STRINGENCY IN DOUBT PREFERENCE
% ============================================================
%
% When there is uncertainty (safek), prefer stringent (chumra) outcomes
% for biblical matters and lenient (kula) for rabbinic matters.
% This implements "safek d'oraita l'chumra, safek d'rabanan l'kula".

#preference(safek_stringency, subset) {
    % For d_oraita safek, prefer forbidden (stringent)
    name(derives_forbidden(W, Act, F, Ctx)) :
        safek(forbidden, W, Act, F, Ctx),
        madrega_of_safek(W, Act, F, Ctx, d_oraita)
    >>
    name(derives_permitted(W, Act, F, Ctx)) :
        safek(forbidden, W, Act, F, Ctx),
        madrega_of_safek(W, Act, F, Ctx, d_oraita)
}.

#preference(safek_leniency, subset) {
    % For d_rabanan safek, prefer permitted (lenient)
    name(derives_permitted(W, Act, F, Ctx)) :
        safek(forbidden, W, Act, F, Ctx),
        madrega_of_safek(W, Act, F, Ctx, d_rabanan)
    >>
    name(derives_forbidden(W, Act, F, Ctx)) :
        safek(forbidden, W, Act, F, Ctx),
        madrega_of_safek(W, Act, F, Ctx, d_rabanan)
}.

% ============================================================
% COMBINED PREFERENCE ORDERING
% ============================================================
%
% Combine all preference criteria using Pareto ordering.
% Priority order: madrega > safek handling > world priority > specificity
%
% Pareto semantics: an answer set is preferred if it is at least as good
% in all criteria and strictly better in at least one.

#preference(combined, pareto) {
    **ruling_by_madrega,
    **safek_stringency,
    **safek_leniency,
    **world_priority,
    **specificity
}.

% ============================================================
% OPTIMIZE DIRECTIVE
% ============================================================
%
% Tell asprin to optimize using the combined preference ordering.
% This produces deterministic outcomes based on the preference hierarchy.

#optimize(combined).

% ============================================================
% SHOW DIRECTIVES
% ============================================================
%
% Show derived atoms for inspection and debugging.

#show madrega_weight/2.
#show condition_count/2.
#show effective_madrega/2.
#show name/1.
