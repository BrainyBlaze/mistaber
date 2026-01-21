% mistaber/ontology/worlds/gra.lp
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
% GRA agrees with the foundational d'oraita prohibition.
% All three prohibitions (bishul, achiila, hanaah) apply biblically.

% Rule: Beheima + Chalav - Eating forbidden d'oraita
rule(r_gra_bb_beheima_achiila).
makor(r_gra_bb_beheima_achiila, biur_hagra("yd:87:1")).
madrega(r_gra_bb_beheima_achiila, d_oraita).
scope(r_gra_bb_beheima_achiila, gra).

asserts(gra, issur(achiila, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

% Rule: Beheima + Chalav - Cooking forbidden d'oraita
rule(r_gra_bb_beheima_bishul).
makor(r_gra_bb_beheima_bishul, biur_hagra("yd:87:1")).
madrega(r_gra_bb_beheima_bishul, d_oraita).
scope(r_gra_bb_beheima_bishul, gra).

asserts(gra, issur(bishul, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

% Rule: Beheima + Chalav - Benefit forbidden d'oraita
rule(r_gra_bb_beheima_hanaah).
makor(r_gra_bb_beheima_hanaah, biur_hagra("yd:87:1")).
madrega(r_gra_bb_beheima_hanaah, d_oraita).
scope(r_gra_bb_beheima_hanaah, gra).

asserts(gra, issur(hanaah, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

% ----------------------------------------------------------------------------
% YD 87:3 - OF (POULTRY) + CHALAV: D'RABANAN (AGREED)
% ----------------------------------------------------------------------------
% GRA agrees that of + chalav is d'rabanan.
% Cooking and benefit are permitted for of + chalav.

% Rule: Of + Chalav - Eating forbidden d'rabanan
rule(r_gra_bb_of_achiila).
makor(r_gra_bb_of_achiila, biur_hagra("yd:87:3")).
madrega(r_gra_bb_of_achiila, d_rabanan).
scope(r_gra_bb_of_achiila, gra).

asserts(gra, issur(achiila, M, d_rabanan)) :-
    is_of_chalav_mixture(M).

% Rule: Of + Chalav - Cooking permitted
rule(r_gra_bb_of_bishul_mutar).
makor(r_gra_bb_of_bishul_mutar, biur_hagra("yd:87:3")).
scope(r_gra_bb_of_bishul_mutar, gra).

asserts(gra, heter(bishul, M)) :-
    is_of_chalav_mixture(M).

% Rule: Of + Chalav - Benefit permitted
rule(r_gra_bb_of_hanaah_mutar).
makor(r_gra_bb_of_hanaah_mutar, biur_hagra("yd:87:3")).
scope(r_gra_bb_of_hanaah_mutar, gra).

asserts(gra, heter(hanaah, M)) :-
    is_of_chalav_mixture(M).

% ----------------------------------------------------------------------------
% YD 87:3 - CHAYA (WILD ANIMAL) + CHALAV: D'RABANAN (AGREED)
% ----------------------------------------------------------------------------
% Same as of: only eating is forbidden d'rabanan.
% Cooking and benefit are permitted.

% Rule: Chaya + Chalav - Eating forbidden d'rabanan
rule(r_gra_bb_chaya_achiila).
makor(r_gra_bb_chaya_achiila, biur_hagra("yd:87:3")).
madrega(r_gra_bb_chaya_achiila, d_rabanan).
scope(r_gra_bb_chaya_achiila, gra).

asserts(gra, issur(achiila, M, d_rabanan)) :-
    is_chaya_chalav_mixture(M).

% Rule: Chaya + Chalav - Cooking permitted
rule(r_gra_bb_chaya_bishul_mutar).
makor(r_gra_bb_chaya_bishul_mutar, biur_hagra("yd:87:3")).
scope(r_gra_bb_chaya_bishul_mutar, gra).

asserts(gra, heter(bishul, M)) :-
    is_chaya_chalav_mixture(M).

% Rule: Chaya + Chalav - Benefit permitted
rule(r_gra_bb_chaya_hanaah_mutar).
makor(r_gra_bb_chaya_hanaah_mutar, biur_hagra("yd:87:3")).
scope(r_gra_bb_chaya_hanaah_mutar, gra).

asserts(gra, heter(hanaah, M)) :-
    is_chaya_chalav_mixture(M).

% ----------------------------------------------------------------------------
% YD 87:3 - DAG (FISH) + CHALAV: GRA's position
% ----------------------------------------------------------------------------
% The GRA follows the Ashkenazi tradition permitting fish with dairy.
% He analyzes the textual basis for the Mechaber's stringency and
% concludes it is not binding.

% Rule: Dag + Chalav - Eating permitted
rule(r_gra_dag_chalav_achiila).
makor(r_gra_dag_chalav_achiila, biur_hagra("yd:87:3")).
scope(r_gra_dag_chalav_achiila, gra).

asserts(gra, heter(achiila, M)) :-
    is_dag_chalav_mixture(M).

% Rule: Dag + Chalav - Cooking permitted
rule(r_gra_dag_chalav_bishul).
makor(r_gra_dag_chalav_bishul, biur_hagra("yd:87:3")).
scope(r_gra_dag_chalav_bishul, gra).

asserts(gra, heter(bishul, M)) :-
    is_dag_chalav_mixture(M).

% Rule: Dag + Chalav - Benefit permitted
rule(r_gra_dag_chalav_hanaah).
makor(r_gra_dag_chalav_hanaah, biur_hagra("yd:87:3")).
scope(r_gra_dag_chalav_hanaah, gra).

asserts(gra, heter(hanaah, M)) :-
    is_dag_chalav_mixture(M).

% Rule: Dag + Chalav - No sakana (health danger)
rule(r_gra_dag_chalav_no_sakana).
makor(r_gra_dag_chalav_no_sakana, biur_hagra("yd:87:3")).
scope(r_gra_dag_chalav_no_sakana, gra).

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
