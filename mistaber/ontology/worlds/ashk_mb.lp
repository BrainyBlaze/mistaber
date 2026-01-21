% mistaber/ontology/worlds/ashk_mb.lp
% Ashkenazi - Mishnah Berurah tradition
% R' Yisrael Meir Kagan (Chofetz Chaim)
%
% The Mishnah Berurah is the primary halachic authority for Ashkenazi Jewry,
% particularly in Litvish communities. It follows the Rema but tends toward
% chumra (stringency) in cases of doubt.

% === World Declaration ===
world(ashk_mb).

% === Accessibility (Kripke Semantics) ===
% ashk_mb inherits from rema (Ashkenazi tradition)
accessible(ashk_mb, rema).

% === Safek Policy ===
% Mishnah Berurah is stricter - treats safek d'rabanan l'chumra
safek_policy(ashk_mb, d_oraita, l_chumra).   % Same as base
safek_policy(ashk_mb, d_rabanan, l_chumra).  % STRICTER than base

% === Include Corpus ===
#include "../corpus/yd_87/base.lp".

% ============================================================================
% YOREH DEAH 87: MISHNAH BERURAH RULINGS
% ============================================================================
% The MB generally follows the Rema on basar bechalav.
% Specific rulings are inherited via accessible/2.
% Overrides would be declared here if MB disagrees with Rema.

% ----------------------------------------------------------------------------
% YD 87:1 - BEHEIMA + CHALAV: D'ORAITA (AGREED WITH REMA)
% ----------------------------------------------------------------------------
% MB follows the Rema's rulings on beheima + chalav.

% Rule: Beheima + Chalav - Eating forbidden d'oraita
rule(r_mb_bb_beheima_achiila).
makor(r_mb_bb_beheima_achiila, mishnah_berurah("yd:87:1")).
madrega(r_mb_bb_beheima_achiila, d_oraita).
scope(r_mb_bb_beheima_achiila, ashk_mb).

asserts(ashk_mb, issur(achiila, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

% Rule: Beheima + Chalav - Cooking forbidden d'oraita
rule(r_mb_bb_beheima_bishul).
makor(r_mb_bb_beheima_bishul, mishnah_berurah("yd:87:1")).
madrega(r_mb_bb_beheima_bishul, d_oraita).
scope(r_mb_bb_beheima_bishul, ashk_mb).

asserts(ashk_mb, issur(bishul, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

% Rule: Beheima + Chalav - Benefit forbidden d'oraita
rule(r_mb_bb_beheima_hanaah).
makor(r_mb_bb_beheima_hanaah, mishnah_berurah("yd:87:1")).
madrega(r_mb_bb_beheima_hanaah, d_oraita).
scope(r_mb_bb_beheima_hanaah, ashk_mb).

asserts(ashk_mb, issur(hanaah, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

% ----------------------------------------------------------------------------
% YD 87:3 - OF (POULTRY) + CHALAV: D'RABANAN (AGREED WITH REMA)
% ----------------------------------------------------------------------------

% Rule: Of + Chalav - Eating forbidden d'rabanan
rule(r_mb_bb_of_achiila).
makor(r_mb_bb_of_achiila, mishnah_berurah("yd:87:3")).
madrega(r_mb_bb_of_achiila, d_rabanan).
scope(r_mb_bb_of_achiila, ashk_mb).

asserts(ashk_mb, issur(achiila, M, d_rabanan)) :-
    is_of_chalav_mixture(M).

% Rule: Of + Chalav - Cooking permitted
rule(r_mb_bb_of_bishul_mutar).
makor(r_mb_bb_of_bishul_mutar, mishnah_berurah("yd:87:3")).
scope(r_mb_bb_of_bishul_mutar, ashk_mb).

asserts(ashk_mb, heter(bishul, M)) :-
    is_of_chalav_mixture(M).

% Rule: Of + Chalav - Benefit permitted
rule(r_mb_bb_of_hanaah_mutar).
makor(r_mb_bb_of_hanaah_mutar, mishnah_berurah("yd:87:3")).
scope(r_mb_bb_of_hanaah_mutar, ashk_mb).

asserts(ashk_mb, heter(hanaah, M)) :-
    is_of_chalav_mixture(M).

% ----------------------------------------------------------------------------
% YD 87:3 - CHAYA (WILD ANIMAL) + CHALAV: D'RABANAN (AGREED WITH REMA)
% ----------------------------------------------------------------------------

% Rule: Chaya + Chalav - Eating forbidden d'rabanan
rule(r_mb_bb_chaya_achiila).
makor(r_mb_bb_chaya_achiila, mishnah_berurah("yd:87:3")).
madrega(r_mb_bb_chaya_achiila, d_rabanan).
scope(r_mb_bb_chaya_achiila, ashk_mb).

asserts(ashk_mb, issur(achiila, M, d_rabanan)) :-
    is_chaya_chalav_mixture(M).

% Rule: Chaya + Chalav - Cooking permitted
rule(r_mb_bb_chaya_bishul_mutar).
makor(r_mb_bb_chaya_bishul_mutar, mishnah_berurah("yd:87:3")).
scope(r_mb_bb_chaya_bishul_mutar, ashk_mb).

asserts(ashk_mb, heter(bishul, M)) :-
    is_chaya_chalav_mixture(M).

% Rule: Chaya + Chalav - Benefit permitted
rule(r_mb_bb_chaya_hanaah_mutar).
makor(r_mb_bb_chaya_hanaah_mutar, mishnah_berurah("yd:87:3")).
scope(r_mb_bb_chaya_hanaah_mutar, ashk_mb).

asserts(ashk_mb, heter(hanaah, M)) :-
    is_chaya_chalav_mixture(M).

% ----------------------------------------------------------------------------
% YD 87:3 - DAG (FISH) + CHALAV: PERMITTED (FOLLOWS REMA)
% ----------------------------------------------------------------------------
% MB follows the Rema's Ashkenazi tradition permitting fish with dairy.

% Rule: Dag + Chalav - Eating permitted
rule(r_mb_dag_chalav_achiila).
makor(r_mb_dag_chalav_achiila, mishnah_berurah("yd:87:3")).
scope(r_mb_dag_chalav_achiila, ashk_mb).

asserts(ashk_mb, heter(achiila, M)) :-
    is_dag_chalav_mixture(M).

% Rule: Dag + Chalav - Cooking permitted
rule(r_mb_dag_chalav_bishul).
makor(r_mb_dag_chalav_bishul, mishnah_berurah("yd:87:3")).
scope(r_mb_dag_chalav_bishul, ashk_mb).

asserts(ashk_mb, heter(bishul, M)) :-
    is_dag_chalav_mixture(M).

% Rule: Dag + Chalav - Benefit permitted
rule(r_mb_dag_chalav_hanaah).
makor(r_mb_dag_chalav_hanaah, mishnah_berurah("yd:87:3")).
scope(r_mb_dag_chalav_hanaah, ashk_mb).

asserts(ashk_mb, heter(hanaah, M)) :-
    is_dag_chalav_mixture(M).

% Rule: Dag + Chalav - No sakana
rule(r_mb_dag_chalav_no_sakana).
makor(r_mb_dag_chalav_no_sakana, mishnah_berurah("yd:87:3")).
scope(r_mb_dag_chalav_no_sakana, ashk_mb).

asserts(ashk_mb, no_sakana(M)) :-
    is_dag_chalav_mixture(M).

% ----------------------------------------------------------------------------
% WAITING TIME: 6 hours (standard Ashkenazi practice)
% ----------------------------------------------------------------------------
% MB codifies the standard 6-hour waiting period between meat and dairy.
% This is primarily in YD 89, but is a distinguishing feature.

rule(r_mb_waiting_time).
makor(r_mb_waiting_time, mishnah_berurah("oc:494")).
scope(r_mb_waiting_time, ashk_mb).

% Standard Ashkenazi waiting period (same as Rema)
mb_waiting_hours(6).

% MB-specific ruling: Even for soft cheese, wait 6 hours after meat
rule(r_mb_cheese_after_meat).
makor(r_mb_cheese_after_meat, mishnah_berurah("yd:89:2")).
scope(r_mb_cheese_after_meat, ashk_mb).

% === Minhag Region ===
minhag_region(ashk_mb, ashkenaz_litvish).

% === Show Directives ===
#show world/1.
#show accessible/2.
#show safek_policy/3.
#show minhag_region/2.
#show rule/1.
#show makor/2.
#show scope/2.
#show madrega/2.
#show asserts/2.
