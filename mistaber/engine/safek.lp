% mistaber/engine/safek.lp
% Safek (Uncertainty) Handling - Production Implementation
% Per HSRS Design Doc Section 4.3
%
% This module implements Open World Assumption (OWA) uncertainty handling
% at the ASP level. Key concepts:
%
% - unknown/2: Explicit markers for predicates whose values are unknown
% - safek/5: Doubt (safek) propagation when OWA predicates are unknown
% - safek_resolved/4: Resolution based on policy and madrega (normative level)
% - sfek_sfeika/4: Double doubt handling (two independent doubts)
%
% The rules implement the halachic principle that:
% - Safek d'oraita l'chumra (Biblical doubt -> stringent)
% - Safek d'rabanan l'kula (Rabbinic doubt -> lenient)

% ============================================================
% EXPLICIT UNKNOWN MARKERS
% ============================================================

% A food has unknown type if it exists but no food_type is declared
% This leverages the known_food_type/1 helper from substance.lp
unknown(food_type, F) :-
    food(F),
    not known_food_type(F).

% A mixture has unknown contents if no contains/2 is declared
unknown(contains, M) :-
    mixture(M),
    not known_contains(M).

known_contains(M) :- contains(M, _).

% Temperature unknown - food exists but temperature not declared
unknown(temperature, F) :-
    food(F),
    not known_temperature(F).

known_temperature(F) :- temperature(F, _).

% Volume unknown for foods/mixtures that require shiur calculations
unknown(volume, F) :-
    food(F),
    not known_volume(F).

known_volume(F) :- volume(F, _).

% Source/origin unknown
unknown(source, F) :-
    food(F),
    not known_source(F).

known_source(F) :- source(F, _).

% Status time unknown (for time-dependent statuses)
unknown(status_time, F) :-
    food(F),
    not known_status_time(F).

known_status_time(F) :- status_time(F, _).

% ============================================================
% SAFEK PROPAGATION
% ============================================================

% Safek arises when OWA predicate is unknown and affects outcome
% This is triggered when a domain-specific rule declares potentially_forbidden/4

% Safek from unknown food_type affecting a food directly
safek(forbidden, W, Act, F, Ctx) :-
    world(W),
    food(F),
    unknown(food_type, F),
    potentially_forbidden(W, Act, F, Ctx).

% Safek from unknown food_type affecting a mixture
safek(forbidden, W, Act, M, Ctx) :-
    world(W),
    mixture(M),
    contains(M, F),
    unknown(food_type, F),
    potentially_forbidden_mixture(W, Act, M, Ctx).

% Safek from unknown temperature
safek(forbidden, W, Act, F, Ctx) :-
    world(W),
    food(F),
    unknown(temperature, F),
    potentially_forbidden_temperature(W, Act, F, Ctx).

% Safek from unknown contents of mixture
safek(forbidden, W, Act, M, Ctx) :-
    world(W),
    mixture(M),
    unknown(contains, M),
    potentially_forbidden_mixture(W, Act, M, Ctx).

% Safek when potentially_forbidden is used directly with mixture containing unknown ingredient
safek(forbidden, W, Act, M, Ctx) :-
    world(W),
    mixture(M),
    contains(M, F),
    unknown(food_type, F),
    potentially_forbidden(W, Act, M, Ctx).

% Generic safek propagation for any unknown attribute
safek(forbidden, W, Act, F, Ctx) :-
    world(W),
    unknown(Attr, F),
    potentially_forbidden_unknown(W, Act, F, Ctx, Attr).

% ============================================================
% SAFEK RESOLUTION BASED ON POLICY
% ============================================================

% Resolve safek d'rabanan leniently (safek d'rabanan l'kula)
% When policy is lenient AND madrega is d_rabanan, the safek is resolved
safek_resolved(W, Act, F, Ctx) :-
    safek(forbidden, W, Act, F, Ctx),
    policy(W, safek_issur, lenient),
    madrega_of_safek(W, Act, F, Ctx, d_rabanan).

% Resolve safek d'oraita strictly (safek d'oraita l'chumra)
% When policy is strict AND madrega is d_oraita, derive forbidden
derives(W, forbidden(Act, F, Ctx)) :-
    safek(forbidden, W, Act, F, Ctx),
    policy(W, safek_issur, strict),
    madrega_of_safek(W, Act, F, Ctx, d_oraita).

% Default madrega if not specified: d_rabanan
% This implements the presumption that unspecified doubts are rabbinic
madrega_of_safek(W, Act, F, Ctx, d_rabanan) :-
    safek(forbidden, W, Act, F, Ctx),
    not explicit_madrega_of_safek(W, Act, F, Ctx).

explicit_madrega_of_safek(W, Act, F, Ctx) :-
    madrega_of_safek(W, Act, F, Ctx, d_oraita).

% ============================================================
% PREVENT MUTAR FROM ABSENCE WITH SAFEK
% ============================================================

% Never derive permitted from absence of issur when unresolved safek exists
% This is a critical constraint for OWA correctness
:- derives(W, permitted(Act, F, Ctx)),
   safek(forbidden, W, Act, F, Ctx),
   not safek_resolved(W, Act, F, Ctx).

% ============================================================
% SFEK SFEIKA (DOUBLE DOUBT)
% ============================================================

% Two independent safeks combine to sfek sfeika
% This requires at least two distinct doubt_reason/5 predicates
sfek_sfeika(W, Act, F, Ctx) :-
    safek(forbidden, W, Act, F, Ctx),
    independent_doubt_count(W, Act, F, Ctx, N),
    N >= 2.

% Count independent doubts using aggregate
independent_doubt_count(W, Act, F, Ctx, N) :-
    world(W),
    safek(forbidden, W, Act, F, Ctx),
    N = #count { Reason : doubt_reason(W, Act, F, Ctx, Reason) }.

% Sfek sfeika generally resolved leniently
% This applies unless explicitly marked as strict (sfek_sfeika_strict)
safek_resolved(W, Act, F, Ctx) :-
    sfek_sfeika(W, Act, F, Ctx),
    not sfek_sfeika_strict(W).

% ============================================================
% SAFEK CLASSIFICATION HELPERS
% ============================================================

% A safek is considered resolved if either:
% 1. Explicitly resolved via policy/madrega rules above
% 2. Resolved via sfek_sfeika
% 3. External resolution marker exists
safek_is_resolved(W, Act, F, Ctx) :-
    safek_resolved(W, Act, F, Ctx).

safek_is_resolved(W, Act, F, Ctx) :-
    safek(forbidden, W, Act, F, Ctx),
    external_safek_resolution(W, Act, F, Ctx, _).

% Classify unresolved safeks
unresolved_safek(W, Act, F, Ctx) :-
    safek(forbidden, W, Act, F, Ctx),
    not safek_is_resolved(W, Act, F, Ctx).

% ============================================================
% SAFEK STRENGTH HIERARCHY
% ============================================================

% Safek d'oraita is stronger than safek d'rabanan
safek_stronger(W, Act, F, Ctx, d_oraita, d_rabanan) :-
    safek(forbidden, W, Act, F, Ctx),
    madrega_of_safek(W, Act, F, Ctx, d_oraita).

% When multiple safeks exist with different madregas, use strongest
effective_madrega_of_safek(W, Act, F, Ctx, d_oraita) :-
    safek(forbidden, W, Act, F, Ctx),
    madrega_of_safek(W, Act, F, Ctx, d_oraita).

effective_madrega_of_safek(W, Act, F, Ctx, d_rabanan) :-
    safek(forbidden, W, Act, F, Ctx),
    madrega_of_safek(W, Act, F, Ctx, d_rabanan),
    not madrega_of_safek(W, Act, F, Ctx, d_oraita).

% ============================================================
% SAFEK PROPAGATION THROUGH DERIVATIONS
% ============================================================

% If a derived conclusion depends on a safek premise, the conclusion is also safek
safek(forbidden, W, Act, F_derived, Ctx) :-
    safek(forbidden, W, Act, F_source, Ctx),
    derives_from_safek(W, Act, F_derived, Ctx, F_source).

% ============================================================
% SHOW DIRECTIVES
% ============================================================

#show unknown/2.
#show safek/5.
#show safek_resolved/4.
#show sfek_sfeika/4.
#show derives/2.
#show unresolved_safek/4.
#show effective_madrega_of_safek/5.
#show independent_doubt_count/5.
#show madrega_of_safek/5.
