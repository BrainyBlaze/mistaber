% core/ontology/worlds/mechaber.lp
% Mechaber (R' Yosef Karo) - Author of Shulchan Aruch
% Represents Sefardi tradition
%
% This file encodes the Mechaber's rulings from Yoreh Deah 87 (Basar Bechalav)
% as the primary layer of halachic content.

% === World Declaration ===
world(mechaber).

% Mechaber inherits from base
accessible(mechaber, base).

% === Include YD 87 Corpus ===
#include "../corpus/yd_87/base.lp".

% ============================================================================
% YOREH DEAH SIMAN 87: BASAR BECHALAV RULINGS
% ============================================================================

% ----------------------------------------------------------------------------
% YD 87:1 - BEHEIMA + CHALAV: D'ORAITA
% ----------------------------------------------------------------------------
% "Lo tevashel gedi bachalev imo" - The Torah prohibits:
%   1. Bishul (cooking) - forbidden d'oraita
%   2. Achiila (eating) - forbidden d'oraita
%   3. Hanaah (benefit) - forbidden d'oraita
%
% This applies specifically to beheima (domesticated kosher animal) + chalav.
% Source: SA YD 87:1

% Rule: Beheima + Chalav - Eating forbidden d'oraita
rule(r_bb_beheima_achiila).
makor(r_bb_beheima_achiila, sa("yd:87:1")).
madrega(r_bb_beheima_achiila, d_oraita).
scope(r_bb_beheima_achiila, mechaber).

asserts(mechaber, issur(achiila, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

% Rule: Beheima + Chalav - Cooking forbidden d'oraita
rule(r_bb_beheima_bishul).
makor(r_bb_beheima_bishul, sa("yd:87:1")).
madrega(r_bb_beheima_bishul, d_oraita).
scope(r_bb_beheima_bishul, mechaber).

asserts(mechaber, issur(bishul, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

% Rule: Beheima + Chalav - Benefit forbidden d'oraita
rule(r_bb_beheima_hanaah).
makor(r_bb_beheima_hanaah, sa("yd:87:1")).
madrega(r_bb_beheima_hanaah, d_oraita).
scope(r_bb_beheima_hanaah, mechaber).

asserts(mechaber, issur(hanaah, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

% ----------------------------------------------------------------------------
% YD 87:3 - OF (POULTRY) + CHALAV: D'RABANAN
% ----------------------------------------------------------------------------
% "Basar chaya v'of... eino assur ela miderabanan"
% Poultry with milk is only rabbinically forbidden.
% Cooking and benefit are PERMITTED for of + chalav.
% Source: SA YD 87:3

% Rule: Of + Chalav - Eating forbidden d'rabanan
rule(r_bb_of_achiila).
makor(r_bb_of_achiila, sa("yd:87:3")).
madrega(r_bb_of_achiila, d_rabanan).
scope(r_bb_of_achiila, mechaber).

asserts(mechaber, issur(achiila, M, d_rabanan)) :-
    is_of_chalav_mixture(M).

% Note: Cooking and benefit are NOT forbidden for of + chalav
% SA YD 87:3: "muter b'bishul u'bhanaah"
% This is an explicit permission (absence of issur)

% Rule: Of + Chalav - Cooking permitted
rule(r_bb_of_bishul_mutar).
makor(r_bb_of_bishul_mutar, sa("yd:87:3")).
scope(r_bb_of_bishul_mutar, mechaber).

asserts(mechaber, heter(bishul, M)) :-
    is_of_chalav_mixture(M).

% Rule: Of + Chalav - Benefit permitted
rule(r_bb_of_hanaah_mutar).
makor(r_bb_of_hanaah_mutar, sa("yd:87:3")).
scope(r_bb_of_hanaah_mutar, mechaber).

asserts(mechaber, heter(hanaah, M)) :-
    is_of_chalav_mixture(M).

% ----------------------------------------------------------------------------
% YD 87:3 - CHAYA (WILD ANIMAL) + CHALAV: D'RABANAN
% ----------------------------------------------------------------------------
% Same as of: only eating is forbidden d'rabanan.
% Cooking and benefit are permitted.
% Source: SA YD 87:3

% Rule: Chaya + Chalav - Eating forbidden d'rabanan
rule(r_bb_chaya_achiila).
makor(r_bb_chaya_achiila, sa("yd:87:3")).
madrega(r_bb_chaya_achiila, d_rabanan).
scope(r_bb_chaya_achiila, mechaber).

asserts(mechaber, issur(achiila, M, d_rabanan)) :-
    is_chaya_chalav_mixture(M).

% Rule: Chaya + Chalav - Cooking permitted
rule(r_bb_chaya_bishul_mutar).
makor(r_bb_chaya_bishul_mutar, sa("yd:87:3")).
scope(r_bb_chaya_bishul_mutar, mechaber).

asserts(mechaber, heter(bishul, M)) :-
    is_chaya_chalav_mixture(M).

% Rule: Chaya + Chalav - Benefit permitted
rule(r_bb_chaya_hanaah_mutar).
makor(r_bb_chaya_hanaah_mutar, sa("yd:87:3")).
scope(r_bb_chaya_hanaah_mutar, mechaber).

asserts(mechaber, heter(hanaah, M)) :-
    is_chaya_chalav_mixture(M).

% ----------------------------------------------------------------------------
% YD 87:3 - DAG (FISH) + CHALAV: SAKANA (MECHABER'S POSITION)
% ----------------------------------------------------------------------------
% The Mechaber (Beit Yosef) considers fish with milk to be forbidden due to
% sakana (health danger), based on medical sources he cites.
%
% While SA YD 87:3 states "dagim v'chagavim ein bahem issur afilu miderabanan"
% (fish and locusts have no prohibition even rabbinically), the Mechaber's
% position from Beit Yosef treats fish+milk as forbidden due to sakana.
%
% This is distinct from issur - it's a health concern.
% The Rema disagrees and permits fish with dairy.
% Source: Beit Yosef on Tur YD 87, citing medical authorities

% Rule: Dag + Chalav - Forbidden due to sakana (Mechaber's position)
rule(r_bb_dag_sakana).
makor(r_bb_dag_sakana, sa("yd:87:3")).
makor(r_bb_dag_sakana, beit_yosef("yd:87")).
scope(r_bb_dag_sakana, mechaber).

asserts(mechaber, sakana(M)) :-
    is_dag_chalav_mixture(M).

asserts(mechaber, issur(achiila, M, sakana)) :-
    is_dag_chalav_mixture(M).

% Note: Sakana is treated more stringently than regular issur in some aspects
% It does not have the same bitul (nullification) rules as regular issurim

% ----------------------------------------------------------------------------
% YD 87:2 - SPECIES CLARIFICATION
% ----------------------------------------------------------------------------
% "Gedi lav davka" - The term "kid" is not literal.
% It includes ox, lamb, and goat. The Torah speaks of the common case.
% Source: SA YD 87:2

% This is already handled by food_type inheritance in the schema
% beheima includes: cow (shor), sheep (seh), goat (ez)

% ============================================================================
% ADDITIONAL HALACHIC PRINCIPLES
% ============================================================================

% ----------------------------------------------------------------------------
% Bitul (Nullification) Rules for Basar Bechalav
% ----------------------------------------------------------------------------
% D'oraita mixtures require shishim (60:1 ratio) for bitul
% D'rabanan mixtures may have more lenient bitul in some cases

requires_shishim_bitul(M) :-
    is_beheima_chalav_mixture(M).

% ----------------------------------------------------------------------------
% Lechatchila vs Bediavad Distinctions
% ----------------------------------------------------------------------------
% Some leniencies apply bediavad (post facto) that don't apply lechatchila

% For cold mixing (not derech bishul), the d'oraita doesn't apply
% but there's still a d'rabanan prohibition
asserts(mechaber, issur(achiila, M, d_rabanan)) :-
    is_beheima_chalav_mixture(M),
    mixture_prepared_cold(M).

% ============================================================================
% SHOW DIRECTIVES
% ============================================================================

#show world/1.
#show accessible/2.
#show asserts/2.
#show holds/2.
#show rule/1.
#show makor/2.
#show madrega/2.
