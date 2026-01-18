% core/ontology/worlds/rema.lp
% Rema (R' Moshe Isserles) - Ashkenazi glosses on Shulchan Aruch
% Represents Ashkenazi tradition
%
% This file encodes the Rema's rulings and glosses on Yoreh Deah 87 (Basar Bechalav).
% The Rema agrees with the Mechaber on most points but DISAGREES on fish + dairy.

% === World Declaration ===
world(rema).

% Rema inherits from base
accessible(rema, base).

% === Include YD 87 Corpus ===
#include "../corpus/yd_87/base.lp".

% ============================================================================
% YOREH DEAH SIMAN 87: REMA'S GLOSSES AND RULINGS
% ============================================================================

% ----------------------------------------------------------------------------
% YD 87:1 - BEHEIMA + CHALAV: D'ORAITA (AGREED)
% ----------------------------------------------------------------------------
% The Rema agrees with the Mechaber that beheima + chalav is forbidden d'oraita.
% All three prohibitions (bishul, achiila, hanaah) apply biblically.
% Source: No gloss needed - agreement with base ruling

% Rule: Beheima + Chalav - Eating forbidden d'oraita
rule(r_rema_bb_beheima_achiila).
makor(r_rema_bb_beheima_achiila, sa("yd:87:1")).
madrega(r_rema_bb_beheima_achiila, d_oraita).
scope(r_rema_bb_beheima_achiila, rema).

asserts(rema, issur(achiila, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

% Rule: Beheima + Chalav - Cooking forbidden d'oraita
rule(r_rema_bb_beheima_bishul).
makor(r_rema_bb_beheima_bishul, sa("yd:87:1")).
madrega(r_rema_bb_beheima_bishul, d_oraita).
scope(r_rema_bb_beheima_bishul, rema).

asserts(rema, issur(bishul, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

% Rule: Beheima + Chalav - Benefit forbidden d'oraita
rule(r_rema_bb_beheima_hanaah).
makor(r_rema_bb_beheima_hanaah, sa("yd:87:1")).
madrega(r_rema_bb_beheima_hanaah, d_oraita).
scope(r_rema_bb_beheima_hanaah, rema).

asserts(rema, issur(hanaah, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

% Rema's gloss on YD 87:1 - Benefit from non-d'oraita mixtures
% "Kol basar bechalav she'eino assur min haTorah muter b'hanaah"
% (Any meat-milk that isn't Torah-prohibited is permitted for benefit)
rule(r_rema_bb_hanaah_non_doraita).
makor(r_rema_bb_hanaah_non_doraita, rema("yd:87:1")).
scope(r_rema_bb_hanaah_non_doraita, rema).

asserts(rema, heter(hanaah, M)) :-
    basar_chalav_madrega(M, d_rabanan).

% ----------------------------------------------------------------------------
% YD 87:3 - OF (POULTRY) + CHALAV: D'RABANAN (AGREED)
% ----------------------------------------------------------------------------
% The Rema agrees with the Mechaber on of + chalav being d'rabanan.
% Source: SA YD 87:3 - No explicit gloss disagreeing

% Rule: Of + Chalav - Eating forbidden d'rabanan
rule(r_rema_bb_of_achiila).
makor(r_rema_bb_of_achiila, sa("yd:87:3")).
madrega(r_rema_bb_of_achiila, d_rabanan).
scope(r_rema_bb_of_achiila, rema).

asserts(rema, issur(achiila, M, d_rabanan)) :-
    is_of_chalav_mixture(M).

% Rema's gloss: Almond milk with poultry is permitted
% "Nahagu la'asot chalav mishkedim u'maniachim bah basar of"
% This shows the d'rabanan nature allows certain leniencies
rule(r_rema_bb_of_almond_milk).
makor(r_rema_bb_of_almond_milk, rema("yd:87:3")).
scope(r_rema_bb_of_almond_milk, rema).

% Of + chalav: cooking and benefit permitted (agrees with Mechaber)
asserts(rema, heter(bishul, M)) :-
    is_of_chalav_mixture(M).

asserts(rema, heter(hanaah, M)) :-
    is_of_chalav_mixture(M).

% ----------------------------------------------------------------------------
% YD 87:3 - CHAYA (WILD ANIMAL) + CHALAV: D'RABANAN (AGREED)
% ----------------------------------------------------------------------------
% The Rema agrees with the Mechaber on chaya + chalav.
% Source: SA YD 87:3

% Rule: Chaya + Chalav - Eating forbidden d'rabanan
rule(r_rema_bb_chaya_achiila).
makor(r_rema_bb_chaya_achiila, sa("yd:87:3")).
madrega(r_rema_bb_chaya_achiila, d_rabanan).
scope(r_rema_bb_chaya_achiila, rema).

asserts(rema, issur(achiila, M, d_rabanan)) :-
    is_chaya_chalav_mixture(M).

% Chaya + chalav: cooking and benefit permitted
asserts(rema, heter(bishul, M)) :-
    is_chaya_chalav_mixture(M).

asserts(rema, heter(hanaah, M)) :-
    is_chaya_chalav_mixture(M).

% ----------------------------------------------------------------------------
% YD 87:3 - DAG (FISH) + CHALAV: PERMITTED (REMA DISAGREES)
% ----------------------------------------------------------------------------
% THIS IS THE KEY MACHLOKET (DISPUTE)
%
% While the Mechaber forbids fish + dairy due to sakana (health danger),
% the Rema and Ashkenazi poskim permit it.
%
% The Ashkenazi tradition does not follow the Mechaber's sakana ruling
% regarding fish and dairy. This is the standard Ashkenazi practice.
%
% Source: Rema does not gloss on this, implying disagreement by omission.
% Later Ashkenazi poskim (Taz, Shach) clarify the permissive position.

% OVERRIDE: Rema overrides the Mechaber's sakana ruling for fish + dairy
% This uses the Kripke override mechanism to prevent inheritance of issur
rule(r_rema_dag_chalav_mutar).
makor(r_rema_dag_chalav_mutar, rema("yd:87:3")).
makor(r_rema_dag_chalav_mutar, taz("yd:87:3")).
makor(r_rema_dag_chalav_mutar, shach("yd:87:5")).
scope(r_rema_dag_chalav_mutar, rema).

% Override the sakana ruling from Mechaber
override(rema, sakana(M), no_sakana) :-
    is_dag_chalav_mixture(M).

override(rema, issur(achiila, M, sakana), permitted) :-
    is_dag_chalav_mixture(M).

% Explicitly assert that fish + dairy is permitted in Ashkenazi tradition
asserts(rema, heter(achiila, M)) :-
    is_dag_chalav_mixture(M).

asserts(rema, heter(bishul, M)) :-
    is_dag_chalav_mixture(M).

asserts(rema, heter(hanaah, M)) :-
    is_dag_chalav_mixture(M).

% Assert that there is NO sakana in the Rema's world
asserts(rema, no_sakana(M)) :-
    is_dag_chalav_mixture(M).

% Mark this as a machloket (dispute) between poskim
machloket(dag_chalav, mechaber, rema, M) :-
    is_dag_chalav_mixture(M).

% ----------------------------------------------------------------------------
% YD 87:4 - IMPURE ANIMALS (AGREED)
% ----------------------------------------------------------------------------
% Both agree: If either component is from a non-kosher animal, there's no
% basar bechalav prohibition (though eating it is forbidden for other reasons).
% The Rema's gloss extends this to cooking as well.

rule(r_rema_bb_treif_no_bb).
makor(r_rema_bb_treif_no_bb, rema("yd:87:4")).
scope(r_rema_bb_treif_no_bb, rema).

% If basar is from treifa/nevela, no basar bechalav applies
% (The meat itself is still forbidden, but not as basar bechalav)
asserts(rema, no_bb_issur(M)) :-
    mixture(M),
    contains(M, F),
    food(F),
    is_treifa(F).

% ============================================================================
% ASHKENAZI MINHAG SPECIFICATIONS
% ============================================================================

% The Rema represents Ashkenazi minhag
minhag_region(rema, ashkenaz).

% Ashkenazi stringencies and leniencies specific to basar bechalav
% are encoded through the asserts/2 and override/3 predicates above

% ============================================================================
% ADDITIONAL REMA RULINGS ON BASAR BECHALAV
% ============================================================================

% ----------------------------------------------------------------------------
% Waiting period between meat and dairy (related but separate from YD 87)
% This is typically in YD 89, but included here for completeness
% ----------------------------------------------------------------------------

% The Rema's position on waiting time is 6 hours for Ashkenazim
% (vs. 1 hour for Dutch Jews, 3 hours for German Jews in some communities)
% This is primarily YD 89, but affects basar bechalav practice

rule(r_rema_waiting_time).
makor(r_rema_waiting_time, rema("yd:89:1")).
scope(r_rema_waiting_time, rema).

% Standard Ashkenazi waiting period
ashkenazi_waiting_hours(6).

% ============================================================================
% SHOW DIRECTIVES
% ============================================================================

#show world/1.
#show accessible/2.
#show asserts/2.
#show holds/2.
#show override/3.
#show overridden/2.
#show machloket/4.
#show rule/1.
#show makor/2.
#show madrega/2.
#show minhag_region/2.
