% mistaber/ontology/corpus/yd_89/seif_1.lp
% Yoreh Deah 89:1 - Waiting Period Between Meat and Dairy
%
% Primary ruling: After eating meat, one must wait before eating dairy.
% This includes meat of beheima, chaya, and of (poultry).
%
% Source: SA YD 89:1
% Mechaber: Wait six hours
% Rema: Multiple opinions, recommends six hours ("nachon la'asos")
%
% Derivation Chain:
%   Chullin 105a (Rav Chisda, Mar Ukva)
%   -> Rambam, Mishneh Torah, Ma'achalot Assurot 9:28
%   -> Tur YD 89:1
%   -> Shulchan Aruch YD 89:1

% === Include Base YD 89 Corpus ===
#include "base.lp".

% ============================================================================
% MECHABER'S RULING: SIX HOURS
% ============================================================================
% SA YD 89:1: "Achal basar... lo yochal gevina acharav ad she'yisheh shesh shaot"
% "If one ate meat... one may not eat cheese after it until one waits six hours"

% --- Rule Declaration ---
rule(r_yd89_1_mechaber_wait_6).
makor(r_yd89_1_mechaber_wait_6, sa("yd:89:1")).
makor(r_yd89_1_mechaber_wait_6, rambam("ma:9:28")).
makor(r_yd89_1_mechaber_wait_6, gemara("chullin:105a")).
madrega(r_yd89_1_mechaber_wait_6, d_rabanan).
scope(r_yd89_1_mechaber_wait_6, mechaber).

% --- Mechaber Configuration ---
waiting_hours(mechaber, 6).
uses_waiting_mode(mechaber, time_based).

% --- Core Assertion ---
asserts(mechaber, may_eat_dairy(P, T)) :-
    base_may_eat_dairy(mechaber, P, T).

% --- Prohibition Before Waiting ---
rule(r_yd89_1_mechaber_issur_before_wait).
makor(r_yd89_1_mechaber_issur_before_wait, sa("yd:89:1")).
madrega(r_yd89_1_mechaber_issur_before_wait, d_rabanan).
scope(r_yd89_1_mechaber_issur_before_wait, mechaber).

asserts(mechaber, issur(achiila_dairy, P, d_rabanan)) :-
    person(P),
    time_point(T),
    ate_meat(P, T_meat),
    T > T_meat,
    not waiting_period_satisfied(mechaber, P, T).

% ============================================================================
% APPLICATION TO ALL MEAT TYPES
% ============================================================================
% SA YD 89:1: "afilu basar chaya v'of" - "even meat of wild animal and poultry"
% The waiting requirement applies to all meat types equally.
% Note: While the issur of basar bechalav differs by type (YD 87),
% the waiting requirement is uniform.

rule(r_yd89_1_all_meat_types).
makor(r_yd89_1_all_meat_types, sa("yd:89:1")).
scope(r_yd89_1_all_meat_types, base).

% All meat types (beheima, chaya, of) trigger the waiting requirement
% This is already handled by ate_meat/2 - any meat eating triggers it
meat_type_requires_waiting(beheima).
meat_type_requires_waiting(chaya).
meat_type_requires_waiting(of).

% ============================================================================
% MEAT BETWEEN TEETH REQUIREMENT
% ============================================================================
% SA YD 89:1: "v'afilu hishhah shiur ha'matan, im yesh basar bein hashinayim
%              tzarich l'hasiuro"
% "Even if one waited the required time, if there is meat between the teeth,
%  one must remove it"

rule(r_yd89_1_teeth_removal).
makor(r_yd89_1_teeth_removal, sa("yd:89:1")).
makor(r_yd89_1_teeth_removal, shach("yd:89:3")).
makor(r_yd89_1_teeth_removal, ran("chullin:105a")).
madrega(r_yd89_1_teeth_removal, d_rabanan).
scope(r_yd89_1_teeth_removal, base).

% Universal rule: Must remove meat between teeth before eating dairy
% This is already encoded in base.lp via meat_teeth_issue_resolved/2

% --- Shach 89:3: Waiting count is from eating, not from removal ---
% If meat is found after waiting period, no restart needed
rule(r_yd89_1_no_restart_shach).
makor(r_yd89_1_no_restart_shach, shach("yd:89:3")).
makor(r_yd89_1_no_restart_shach, ran("chullin:105a")).
scope(r_yd89_1_no_restart_shach, base).

% Finding meat between teeth does not reset the waiting clock
% This is the default behavior - no special rule needed

% ============================================================================
% CHEWING FOR A CHILD
% ============================================================================
% SA YD 89:1: "v'haloes l'katan tzarich l'hamtin"
% "One who chews [meat] for a child must [also] wait"

rule(r_yd89_1_chewing_wait).
makor(r_yd89_1_chewing_wait, sa("yd:89:1")).
makor(r_yd89_1_chewing_wait, tur("yd:89:1")).
makor(r_yd89_1_chewing_wait, rambam("ma:9:28")).
madrega(r_yd89_1_chewing_wait, d_rabanan).
scope(r_yd89_1_chewing_wait, base).

% Already encoded in base.lp: chewed_meat_only triggers ate_meat

% ============================================================================
% REMA'S POSITIONS (ASHKENAZI)
% ============================================================================

% --- Position 1: Yesh Omrim - Immediate (with conditions) ---
% Rema: "Yesh omrim d'ein tzrichim l'hamtin shesh shaot ela miyad..."
% Some say one need not wait six hours; immediately [after meal] is permitted
% Conditions: Birkat hamazon + kinuach + hadacha

rule(r_yd89_1_rema_yesh_omrim_lenient).
makor(r_yd89_1_rema_yesh_omrim_lenient, rema("yd:89:1")).
makor(r_yd89_1_rema_yesh_omrim_lenient, tosafot("chullin:105a")).
makor(r_yd89_1_rema_yesh_omrim_lenient, mordechai("chullin:105a")).
madrega(r_yd89_1_rema_yesh_omrim_lenient, d_rabanan).
scope(r_yd89_1_rema_yesh_omrim_lenient, rema).
opinion_status(r_yd89_1_rema_yesh_omrim_lenient, minority).

% This opinion uses meal_based waiting mode
% Enabled only when explicitly selected (not default for Rema world)

% --- Position 2: Minhag HaMedinot - One Hour ---
% Rema: "u'minhag pashut b'medinot eilu l'hamtin sha'a achat"
% "The common custom in these lands is to wait one hour"
% Conditions: Requires birkat hamazon for meal separation

rule(r_yd89_1_rema_minhag_1hr).
makor(r_yd89_1_rema_minhag_1hr, rema("yd:89:1")).
madrega(r_yd89_1_rema_minhag_1hr, minhag).
scope(r_yd89_1_rema_minhag_1hr, rema).
opinion_status(r_yd89_1_rema_minhag_1hr, historical_minhag).

% Configuration for 1-hour minhag (historical, not default)
% waiting_hours(rema_minhag, 1).

% --- Position 3: Nachon La'asos - Six Hours (Recommended) ---
% Rema: "v'yesh machmirin l'hamtin shesh shaot... v'chein nachon la'asos"
% "Some are careful to wait six hours... and this is the proper thing to do"
% Shach 89:8 (citing Maharshal): "for anyone with the scent of Torah"

rule(r_yd89_1_rema_nachon_6hr).
makor(r_yd89_1_rema_nachon_6hr, rema("yd:89:1")).
makor(r_yd89_1_rema_nachon_6hr, shach("yd:89:8")).
makor(r_yd89_1_rema_nachon_6hr, maharshal("yd:89")).
madrega(r_yd89_1_rema_nachon_6hr, d_rabanan).
scope(r_yd89_1_rema_nachon_6hr, rema).
opinion_status(r_yd89_1_rema_nachon_6hr, recommended).

% --- Rema Default Configuration: Six Hours ---
% The Rema world uses six hours as the default (nachon la'asos)
waiting_hours(rema, 6).
uses_waiting_mode(rema, time_based).

% --- Core Rema Assertion ---
asserts(rema, may_eat_dairy(P, T)) :-
    base_may_eat_dairy(rema, P, T).

% --- Prohibition Before Waiting ---
rule(r_yd89_1_rema_issur_before_wait).
makor(r_yd89_1_rema_issur_before_wait, rema("yd:89:1")).
madrega(r_yd89_1_rema_issur_before_wait, d_rabanan).
scope(r_yd89_1_rema_issur_before_wait, rema).

asserts(rema, issur(achiila_dairy, P, d_rabanan)) :-
    person(P),
    time_point(T),
    ate_meat(P, T_meat),
    T > T_meat,
    not waiting_period_satisfied(rema, P, T).

% ============================================================================
% REMA: ADDITIONAL REQUIREMENTS FOR FOUND MEAT
% ============================================================================
% Rema: If meat is found between teeth after waiting, must also rinse

rule(r_yd89_1_rema_teeth_rinse).
makor(r_yd89_1_rema_teeth_rinse, rema("yd:89:1")).
makor(r_yd89_1_rema_teeth_rinse, ran("chullin:105a")).
scope(r_yd89_1_rema_teeth_rinse, rema).

% In Rema's world, finding meat requires hadacha after removal
requires_hadacha_after_removal(rema).

rema_teeth_resolved(P, T) :-
    person(P),
    time_point(T),
    not has_meat_between_teeth(P, T).

rema_teeth_resolved(P, T) :-
    person(P),
    time_point(T),
    removed_meat_from_teeth(P, T_remove),
    T_remove <= T,
    requires_hadacha_after_removal(rema),
    hadacha(P, T_hadacha),
    T_hadacha >= T_remove,
    T_hadacha <= T.

% Override base meat_teeth_issue_resolved for Rema
override(rema, meat_teeth_issue_resolved(P, T), rema_teeth_resolved(P, T)) :-
    person(P),
    time_point(T).

% ============================================================================
% BIRKAT HAMAZON REQUIREMENT FOR 1-HOUR MINHAG
% ============================================================================
% Rema: "ela tzarich gam birkat hamazon... d'az havi seuda acheret"
% The 1-hour minhag requires birkat hamazon for it to be "another meal"

rule(r_yd89_1_rema_birkat_requirement).
makor(r_yd89_1_rema_birkat_requirement, rema("yd:89:1")).
makor(r_yd89_1_rema_birkat_requirement, shach("yd:89:6")).
scope(r_yd89_1_rema_birkat_requirement, rema).

% For the 1-hour minhag: any bracha acharona suffices (per Shach 89:6)
% This is encoded in base.lp: meal_concluded_by_bracha/2 accepts both
% birkat_hamazon and bracha_acharona

% ============================================================================
% MACHLOKET DOCUMENTATION
% ============================================================================

% Record the main machloket: waiting time between meat and dairy
machloket(yd_89_1_waiting_time, mechaber, rema, waiting_hours).

% The machloket is not about WHETHER to wait, but HOW LONG
% Both agree waiting is required; they agree on 6 hours as the baseline

% The internal Ashkenazi machloket is about acceptable alternatives
machloket_internal_option(rema, yd_89_1_waiting_time, yesh_omrim_immediate).
machloket_internal_option(rema, yd_89_1_waiting_time, minhag_1hr).
machloket_internal_option(rema, yd_89_1_waiting_time, nachon_6hr).

% ============================================================================
% TWO RATIONALES (METADATA)
% ============================================================================
% The Tur presents two rationales for the waiting period.
% We encode these as metadata for documentation, though the practical
% ruling (wait in all cases) is uniform.

% Rationale 1: Shuman (fat persistence in mouth)
rationale(r_yd89_1_mechaber_wait_6, shuman).
rationale_source(shuman, tur("yd:89:1")).
rationale_implication(shuman, chewing_no_wait).  % Under this, chewer need not wait

% Rationale 2: Basar shebein hashinayim (meat between teeth)
rationale(r_yd89_1_mechaber_wait_6, basar_bein_shinayim).
rationale_source(basar_bein_shinayim, rambam("ma:9:28")).
rationale_implication(basar_bein_shinayim, chewing_must_wait).  % Under this, chewer must wait

% Practical ruling: Follow stringencies of BOTH rationales
% Therefore: Chewer must wait (chumra of both)
practical_ruling_follows(r_yd89_1_chewing_wait, both_rationales).

% ============================================================================
% DERIVATION CHAIN DOCUMENTATION
% ============================================================================

% Full source chain for the primary ruling
derivation_step(r_yd89_1_mechaber_wait_6, 1, gemara("chullin:105a")).    % Primary talmudic source
derivation_step(r_yd89_1_mechaber_wait_6, 2, rambam("ma:9:28")).         % Rishon codification
derivation_step(r_yd89_1_mechaber_wait_6, 3, tur("yd:89:1")).            % Tur codification
derivation_step(r_yd89_1_mechaber_wait_6, 4, sa("yd:89:1")).             % Shulchan Aruch

% Supporting commentary chain
commentary_support(r_yd89_1_mechaber_wait_6, taz("yd:89:1")).
commentary_support(r_yd89_1_mechaber_wait_6, shach("yd:89:1-8")).

% ============================================================================
% TEST HELPERS
% ============================================================================

% Test scenario: Person who ate meat 3 hours ago
% Expected: Cannot eat dairy in Mechaber/Rema world (6 hours required)

% Test scenario: Person who ate meat 7 hours ago, no meat between teeth
% Expected: Can eat dairy in all worlds

% Test scenario: Person who ate meat 7 hours ago, has meat between teeth
% Expected: Cannot eat dairy until meat is removed

% These are verified in validation phase

% ============================================================================
% SHOW DIRECTIVES
% ============================================================================

#show rule/1.
#show makor/2.
#show madrega/2.
#show scope/2.
#show waiting_hours/2.
#show uses_waiting_mode/2.
#show asserts/2.
#show machloket/4.
#show machloket_internal_option/3.
#show rationale/2.
#show derivation_step/3.
#show opinion_status/2.
