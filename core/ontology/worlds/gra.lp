% core/ontology/worlds/gra.lp
% GRA (Vilna Gaon) - R' Eliyahu ben Shlomo Zalman
% Tier 2 Authority - Ashkenazi tradition (independent of Shulchan Aruch glosses)
%
% The Vilna Gaon represents a distinct approach to halacha, often returning
% to original Talmudic sources rather than following later codifiers.
% His rulings are especially influential in Litvish communities.

% === World Declaration ===
world(gra).

% === Accessibility (Kripke Semantics) ===
% GRA inherits from base (Tier 2, like mechaber and rema)
accessible(gra, base).

% === Include Corpus ===
#include "../corpus/yd_87/base.lp".

% ============================================================================
% YOREH DEAH 87: GRA'S RULINGS
% ============================================================================
% The GRA's commentary (Biur HaGra) provides independent analysis
% of the Shulchan Aruch, often citing Talmudic sources directly.

% ----------------------------------------------------------------------------
% YD 87:1 - BEHEIMA + CHALAV: D'ORAITA (AGREED)
% ----------------------------------------------------------------------------
% GRA agrees with the foundational d'oraita prohibition
rule(r_gra_bb_beheima_achiila).
makor(r_gra_bb_beheima_achiila, biur_hagra("yd:87:1")).
madrega(r_gra_bb_beheima_achiila, d_oraita).
scope(r_gra_bb_beheima_achiila, gra).

asserts(gra, issur(achiila, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

asserts(gra, issur(bishul, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

asserts(gra, issur(hanaah, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

% ----------------------------------------------------------------------------
% YD 87:3 - OF (POULTRY) + CHALAV: D'RABANAN (AGREED)
% ----------------------------------------------------------------------------
% GRA agrees that of + chalav is d'rabanan
rule(r_gra_bb_of_achiila).
makor(r_gra_bb_of_achiila, biur_hagra("yd:87:3")).
madrega(r_gra_bb_of_achiila, d_rabanan).
scope(r_gra_bb_of_achiila, gra).

asserts(gra, issur(achiila, M, d_rabanan)) :-
    is_of_chalav_mixture(M).

% Of + chalav: cooking and benefit permitted
asserts(gra, heter(bishul, M)) :-
    is_of_chalav_mixture(M).

asserts(gra, heter(hanaah, M)) :-
    is_of_chalav_mixture(M).

% ----------------------------------------------------------------------------
% YD 87:3 - CHAYA (WILD ANIMAL) + CHALAV: D'RABANAN (AGREED)
% ----------------------------------------------------------------------------
rule(r_gra_bb_chaya_achiila).
makor(r_gra_bb_chaya_achiila, biur_hagra("yd:87:3")).
madrega(r_gra_bb_chaya_achiila, d_rabanan).
scope(r_gra_bb_chaya_achiila, gra).

asserts(gra, issur(achiila, M, d_rabanan)) :-
    is_chaya_chalav_mixture(M).

% Chaya + chalav: cooking and benefit permitted
asserts(gra, heter(bishul, M)) :-
    is_chaya_chalav_mixture(M).

asserts(gra, heter(hanaah, M)) :-
    is_chaya_chalav_mixture(M).

% ----------------------------------------------------------------------------
% YD 87:3 - DAG (FISH) + CHALAV: GRA's position
% ----------------------------------------------------------------------------
% The GRA follows the Ashkenazi tradition permitting fish with dairy
% He analyzes the textual basis for the Mechaber's stringency and
% concludes it is not binding.

rule(r_gra_dag_chalav_mutar).
makor(r_gra_dag_chalav_mutar, biur_hagra("yd:87:3")).
scope(r_gra_dag_chalav_mutar, gra).

% GRA permits fish + dairy (like Rema)
asserts(gra, heter(achiila, M)) :-
    is_dag_chalav_mixture(M).

asserts(gra, heter(bishul, M)) :-
    is_dag_chalav_mixture(M).

asserts(gra, heter(hanaah, M)) :-
    is_dag_chalav_mixture(M).

asserts(gra, no_sakana(M)) :-
    is_dag_chalav_mixture(M).

% === Safek Policy ===
% GRA tends toward strict interpretation of sources
safek_policy(gra, d_oraita, l_chumra).
safek_policy(gra, d_rabanan, l_chumra).  % More stringent approach

% === Minhag Region ===
minhag_region(gra, ashkenaz_litvish).

% === Show Directives ===
#show world/1.
#show accessible/2.
#show asserts/2.
#show safek_policy/3.
#show minhag_region/2.
