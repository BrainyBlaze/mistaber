% mistaber/ontology/corpus/yd_89/base.lp
% Yoreh Deah Siman 89: Waiting Between Meat and Dairy
%
% This file contains the foundational predicates and rules for reasoning
% about the prohibition of eating dairy after meat, specifically the
% waiting period requirements, as codified in Shulchan Aruch YD 89.
%
% Source: SA YD 89:1-6
% Primary Gemara source: Chullin 105a
%   - Rav Chisda: "Achal basar - assur le'echol gevina"
%   - Mar Ukva: "At this meal I don't eat, at another meal I eat"
%
% Derivation:
%   Chullin 105a -> Rambam MA 9:28 -> Tur YD 89 -> SA YD 89

% === Include Schema ===
#include "../../schema/sorts.lp".

% ============================================================================
% YD 89 SPECIFIC PREDICATES AND SORTS
% ============================================================================

% === Person/Agent Sort ===
% A person who eats and must track waiting periods
#defined person/1.

% === Time Points ===
% Time is represented as discrete units (hours or minutes as needed)
#defined time_point/1.

% === Eating Events ===
% ate_meat(Person, TimePoint) - Person ate meat at TimePoint
% ate_dairy(Person, TimePoint) - Person ate dairy at TimePoint
#defined ate_meat/2.
#defined ate_dairy/2.

% === Meal Events ===
% meal(Person, MealID, StartTime, EndTime) - A meal session
#defined meal/4.

% === Meal Separation Actions ===
% These actions can contribute to ending a meal for waiting purposes

% birkat_hamazon(Person, TimePoint) - Bentched after eating
#defined birkat_hamazon/2.

% bracha_acharona(Person, TimePoint) - Any concluding blessing (al hamichya, borei nefashot)
#defined bracha_acharona/2.

% siluk_shulchan(Person, TimePoint) - Cleared the table
#defined siluk_shulchan/2.

% kinuach(Person, TimePoint) - Wiped mouth (with bread or similar)
#defined kinuach/2.

% hadacha(Person, TimePoint) - Rinsed mouth (with water or beverage)
#defined hadacha/2.

% === Meat Between Teeth ===
% meat_between_teeth(Person, TimePoint) - Person has meat stuck between teeth
#defined meat_between_teeth/2.

% removed_meat_from_teeth(Person, TimePoint) - Person picked out meat
#defined removed_meat_from_teeth/2.

% === Chewing Without Swallowing ===
% chewed_meat_only(Person, TimePoint) - Chewed meat but didn't swallow (e.g., for a baby)
#defined chewed_meat_only/2.

% ============================================================================
% DERIVED PREDICATES
% ============================================================================

% --- Hours Elapsed Calculation ---
% hours_since_meat(Person, CurrentTime, Hours) - Hours elapsed since eating meat
hours_since_meat(P, T_now, Hours) :-
    person(P),
    time_point(T_now),
    ate_meat(P, T_meat),
    Hours = T_now - T_meat,
    Hours >= 0.

% --- Most Recent Meat Eating ---
% We need to track the most recent meat eating event
most_recent_meat_time(P, T_meat) :-
    person(P),
    ate_meat(P, T_meat),
    not exists_later_meat(P, T_meat).

exists_later_meat(P, T) :-
    ate_meat(P, T),
    ate_meat(P, T2),
    T2 > T.

% --- Meal Concluded ---
% A meal is considered concluded if birkat hamazon (or appropriate bracha) was said
meal_concluded_by_bracha(P, T) :-
    person(P),
    birkat_hamazon(P, T).

meal_concluded_by_bracha(P, T) :-
    person(P),
    bracha_acharona(P, T).

% --- Kinuach and Hadacha Combined ---
% Both kinuach and hadacha performed
% T is the later of kinuach or hadacha time
kinuach_v_hadacha_performed(P, T) :-
    person(P),
    kinuach(P, T_k),
    hadacha(P, T_h),
    time_point(T),
    T = #max{T_k : kinuach(P, T_k); T_h : hadacha(P, T_h)}.

% --- Meat Status Between Teeth ---
% Person currently has meat between teeth (not removed)
has_meat_between_teeth(P, T) :-
    person(P),
    time_point(T),
    meat_between_teeth(P, T_found),
    T >= T_found,
    not meat_removed_after(P, T_found, T).

meat_removed_after(P, T_found, T) :-
    person(P),
    time_point(T),
    meat_between_teeth(P, T_found),
    removed_meat_from_teeth(P, T_remove),
    T_remove > T_found,
    T_remove <= T.

% ============================================================================
% WAITING PERIOD CONFIGURATION
% ============================================================================

% Waiting period in hours, configured per world
% waiting_hours(World, Hours)
#defined waiting_hours/2.

% Alternative waiting modes
waiting_mode(time_based).      % Wait specific number of hours
waiting_mode(meal_based).      % Wait for next meal (with actions)

% Which waiting mode is used in each world
#defined uses_waiting_mode/2.

% ============================================================================
% CORE WAITING SATISFACTION RULES
% ============================================================================

% --- Time-Based Waiting Satisfied ---
% Waiting is satisfied if enough hours have passed
time_waiting_satisfied(W, P, T) :-
    world(W),
    uses_waiting_mode(W, time_based),
    waiting_hours(W, Required),
    person(P),
    time_point(T),
    most_recent_meat_time(P, T_meat),
    T - T_meat >= Required.

% --- Meal-Based Waiting Satisfied ---
% Waiting is satisfied if:
%   1. Different meal (birkat hamazon said), AND
%   2. Kinuach performed, AND
%   3. Hadacha performed
meal_waiting_satisfied(W, P, T) :-
    world(W),
    uses_waiting_mode(W, meal_based),
    person(P),
    time_point(T),
    most_recent_meat_time(P, T_meat),
    meal_concluded_by_bracha(P, T_bracha),
    T_bracha > T_meat,
    T_bracha <= T,
    kinuach_v_hadacha_performed(P, T_kh),
    T_kh > T_meat,
    T_kh <= T.

% --- Combined: Waiting Period Satisfied ---
waiting_period_satisfied(W, P, T) :-
    time_waiting_satisfied(W, P, T).

waiting_period_satisfied(W, P, T) :-
    meal_waiting_satisfied(W, P, T).

% ============================================================================
% MEAT BETWEEN TEETH REQUIREMENTS
% ============================================================================

% Even after waiting, meat between teeth must be addressed
% This is a universal requirement across all opinions

meat_teeth_issue_resolved(P, T) :-
    person(P),
    time_point(T),
    not has_meat_between_teeth(P, T).

meat_teeth_issue_resolved(P, T) :-
    person(P),
    time_point(T),
    has_meat_between_teeth(P, T),
    removed_meat_from_teeth(P, T_remove),
    T_remove <= T.

% ============================================================================
% FINAL PERMISSION TO EAT DAIRY
% ============================================================================

% may_eat_dairy(World, Person, Time) - In World, Person may eat dairy at Time
% This requires BOTH:
%   1. Waiting period satisfied
%   2. Meat between teeth issue resolved

base_may_eat_dairy(W, P, T) :-
    world(W),
    person(P),
    time_point(T),
    waiting_period_satisfied(W, P, T),
    meat_teeth_issue_resolved(P, T).

% World-specific assertion (to be used by mechaber.lp and rema.lp)
% asserts(World, may_eat_dairy(Person, Time)) uses this base rule

% ============================================================================
% CHEWING FOR A BABY (SPECIAL CASE)
% ============================================================================

% Per SA YD 89:1: "One who chews [meat] for a child must [also] wait"
% This follows the Rambam's rationale (meat between teeth)
% Even though no swallowing occurred, waiting is required

chewing_requires_waiting(P, T) :-
    person(P),
    chewed_meat_only(P, T).

% Chewing is treated like eating for waiting purposes
ate_meat(P, T) :-
    chewed_meat_only(P, T).

% ============================================================================
% MAKOR (SOURCE) PREDICATES
% ============================================================================

% Standard makor types for YD 89
makor_type(gemara).      % Talmud Bavli
makor_type(rambam).      % Mishneh Torah
makor_type(tur).         % Tur
makor_type(sa).          % Shulchan Aruch
makor_type(rema).        % Rema's gloss
makor_type(taz).         % Turei Zahav
makor_type(shach).       % Siftei Kohen
makor_type(ran).         % Ran
makor_type(tosafot).     % Tosafot
makor_type(mordechai).   % Mordechai

% ============================================================================
% SHOW DIRECTIVES
% ============================================================================

#show ate_meat/2.
#show ate_dairy/2.
#show waiting_hours/2.
#show waiting_period_satisfied/3.
#show meat_teeth_issue_resolved/2.
#show base_may_eat_dairy/3.
#show hours_since_meat/3.
#show meal_concluded_by_bracha/2.
#show kinuach_v_hadacha_performed/2.
