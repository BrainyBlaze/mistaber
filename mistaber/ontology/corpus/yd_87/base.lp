% mistaber/ontology/corpus/yd_87/base.lp
% Yoreh Deah Siman 87: Basar Bechalav (Meat and Milk)
%
% This file contains the foundational predicates and rules for reasoning
% about the prohibition of mixing meat and milk, as codified in
% Shulchan Aruch Yoreh Deah 87.
%
% Source: SA YD 87:1-11
% "Lo tevashel gedi bachalev imo" - The Torah repeats this prohibition
% three times to teach:
%   1. Issur bishul (cooking prohibition)
%   2. Issur achiila (eating prohibition)
%   3. Issur hanaah (benefit prohibition)

% === Include Schema ===
#include "../../schema/sorts.lp".

% === Basar Bechalav Specific Categories ===

% Basar types relevant to YD 87
% beheima: domesticated kosher animal (cow, sheep, goat) - d'oraita with milk
% chaya: wild kosher animal (deer, gazelle) - d'rabanan with milk
% of: poultry (chicken, turkey, duck) - d'rabanan with milk
% dag: fish - disputed (Mechaber: sakana, Rema: mutar)

basar_type(beheima).
basar_type(chaya).
basar_type(of).
basar_type(dag).

% Basar type hierarchy for YD 87 reasoning
% All basar types are subcategories of basar (already in schema)
% Adding explicit relationships for clarity
is_basar_type(T) :- basar_type(T).

% === Mixture Detection Rules ===

% A mixture contains basar if any component has a basar food type
mixture_has_basar(M, BType) :-
    mixture(M),
    contains(M, F),
    food(F),
    food_type(F, BType),
    is_basar_type(BType).

% A mixture contains chalav if any component is dairy
mixture_has_chalav(M) :-
    mixture(M),
    contains(M, F),
    food(F),
    food_type(F, chalav).

% General detection: mixture has some kind of basar
mixture_has_any_basar(M) :- mixture_has_basar(M, _).

% === Specific Mixture Classifications ===

% Beheima + chalav mixture (d'oraita prohibition applies)
is_beheima_chalav_mixture(M) :-
    mixture_has_basar(M, beheima),
    mixture_has_chalav(M).

% Chaya + chalav mixture (d'rabanan prohibition)
is_chaya_chalav_mixture(M) :-
    mixture_has_basar(M, chaya),
    mixture_has_chalav(M).

% Of (poultry) + chalav mixture (d'rabanan prohibition)
is_of_chalav_mixture(M) :-
    mixture_has_basar(M, of),
    mixture_has_chalav(M).

% Dag (fish) + chalav mixture (machloket: Mechaber=sakana, Rema=mutar)
is_dag_chalav_mixture(M) :-
    mixture_has_basar(M, dag),
    mixture_has_chalav(M).

% === D'oraita vs D'rabanan Classification ===

% Only beheima + chalav is d'oraita
% SA YD 87:3 explicitly states chaya/of are only d'rabanan
basar_chalav_madrega(M, d_oraita) :-
    is_beheima_chalav_mixture(M).

basar_chalav_madrega(M, d_rabanan) :-
    is_chaya_chalav_mixture(M).

basar_chalav_madrega(M, d_rabanan) :-
    is_of_chalav_mixture(M).

% Dag + chalav gets special treatment (sakana for Mechaber, none for Rema)
% This is handled in world-specific files, not here
basar_chalav_is_dag(M) :-
    is_dag_chalav_mixture(M).

% === Issur Type Helpers ===

% The three prohibitions derived from "lo tevashel gedi"
issur_type_bb(bishul).   % cooking
issur_type_bb(achiila).  % eating
issur_type_bb(hanaah).   % benefit/enjoyment

% For d'oraita (beheima), all three are forbidden
% For d'rabanan (chaya, of), only achiila is forbidden
%   - bishul and hanaah are permitted per SA YD 87:3

% === Rule Helpers ===

% Rule for deriving issur from basar_chalav classification
% This is used by world-specific rules

% Helper: identifies mixtures requiring normative evaluation
requires_bb_evaluation(M) :-
    mixture(M),
    mixture_has_any_basar(M),
    mixture_has_chalav(M).

% === Makor (Source Citation) Predicates ===

% Predicate for citing sources
% makor(RuleName, Citation)
% Citation format: sa("yd:SIMAN:SEIF") for Shulchan Aruch

% Standard makor types for YD 87
makor_type(sa).     % Shulchan Aruch
makor_type(rema).   % Rema's gloss
makor_type(taz).    % Turei Zahav
makor_type(shach).  % Siftei Kohen

% === Cooking Temperature Considerations ===
% SA YD 87:1 - The Torah prohibition requires "derech bishul" (cooking manner)
% This means hot cooking; cold mixing is only d'rabanan

bishul_manner(hot).   % Actual cooking - d'oraita if applicable
bishul_manner(cold).  % Cold mixing - d'rabanan only

% Hot cooking applies the full d'oraita where relevant
requires_bishul_manner(M, hot) :-
    is_beheima_chalav_mixture(M).

% === Show Directives for Debugging ===
#show mixture_has_basar/2.
#show mixture_has_chalav/1.
#show is_beheima_chalav_mixture/1.
#show is_chaya_chalav_mixture/1.
#show is_of_chalav_mixture/1.
#show is_dag_chalav_mixture/1.
#show basar_chalav_madrega/2.
#show requires_bb_evaluation/1.
