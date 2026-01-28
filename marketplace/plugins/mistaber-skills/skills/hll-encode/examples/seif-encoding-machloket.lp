% mistaber/ontology/worlds/mechaber.lp (mechaber-specific rules)
% mistaber/ontology/worlds/rema.lp (rema-specific rules)
% mistaber/ontology/corpus/yd_87/base.lp (shared definitions)
%
% Yoreh Deah Siman 87 Seif 3: Dag Bechalav (Fish and Dairy)
%
% Encoded: 2026-01-25T14:00:00Z
% Reviewer: Domain Expert
% Corpus: corpus-sources-YD-87-3.yaml
%
% Topic: The permissibility of fish with dairy, with machloket on sakana.
%
% NOTE: In actual codebase, world-specific rules go in worlds/*.lp files,
% which #include the shared definitions from corpus/yd_XX/base.lp.
% This example shows the logical structure of rules by authority.
%
% Summary:
%   - UNIVERSAL: Fish + dairy has no BB issur (permitted as base)
%   - MECHABER: Forbidden due to sakana (health danger)
%   - REMA: Permitted (no sakana concern for Ashkenazim)
%   - MACHLOKET: dag_chalav between mechaber and rema

% === Include dependencies ===
% In worlds/mechaber.lp or worlds/rema.lp:
#include "../corpus/yd_87/base.lp".

% ============================================================================
% RULE DECLARATIONS
% ============================================================================
% Rule naming convention: r_{topic}_{specific} (topic-based, not siman-seif)
% Examples from actual codebase:
%   r_bb_beheima_achiila (basar bechalav - beheima eating)
%   r_dag_no_bb (fish - no basar bechalav)
%   r_rema_dag_chalav_mutar (rema's fish-dairy permission)

% Base world rules (universal) - defined in corpus/yd_87/base.lp
rule(r_dag_no_bb).
rule(r_dag_bishul_mutar).
rule(r_dag_achiila_base).

% Mechaber world rules (Sefardi) - defined in worlds/mechaber.lp
rule(r_bb_dag_sakana).
rule(r_dag_issur_sakana).

% Rema world rules (Ashkenazi) - defined in worlds/rema.lp
rule(r_rema_dag_chalav_mutar).
rule(r_rema_dag_no_sakana).

% ============================================================================
% MAKOR (SOURCE) CHAINS
% ============================================================================

% --- Base world sources ---
makor(r_dag_no_bb, sa("yd:87:3")).
makor(r_dag_no_bb, tur("yd:87")).
makor(r_dag_no_bb, gemara("chullin:103b")).

makor(r_dag_bishul_mutar, sa("yd:87:3")).
makor(r_dag_achiila_base, sa("yd:87:3")).

% --- Mechaber sources ---
makor(r_bb_dag_sakana, sa("yd:87:3")).
makor(r_bb_dag_sakana, beit_yosef("yd:87")).

makor(r_dag_issur_sakana, sa("yd:87:3")).

% --- Rema sources ---
makor(r_rema_dag_chalav_mutar, rema("yd:87:3")).
makor(r_rema_dag_chalav_mutar, taz("yd:87:3")).
makor(r_rema_dag_chalav_mutar, shach("yd:87:5")).

makor(r_rema_dag_no_sakana, rema("yd:87:3")).
makor(r_rema_dag_no_sakana, taz("yd:87:3")).

% ============================================================================
% MADREGA (NORMATIVE LEVEL)
% ============================================================================

% Base rules - no normative level (definitional)
% No madrega for definitional rules

% Mechaber's sakana ruling - treated as chumra
madrega(r_bb_dag_sakana, chumra).
madrega(r_dag_issur_sakana, chumra).

% Rema's permission - explicit (counteracts mechaber)
% No madrega needed for heter

% ============================================================================
% SCOPE (WORLD ASSIGNMENT)
% ============================================================================

% Universal rules
scope(r_dag_no_bb, base).
scope(r_dag_bishul_mutar, base).
scope(r_dag_achiila_base, base).

% Mechaber-specific rules
scope(r_bb_dag_sakana, mechaber).
scope(r_dag_issur_sakana, mechaber).

% Rema-specific rules
scope(r_rema_dag_chalav_mutar, rema).
scope(r_rema_dag_no_sakana, rema).

% ============================================================================
% BASE WORLD RULES (Universal - All Agree)
% ============================================================================

% --- Definition: Fish has no basar bechalav issur ---
%
% SA: "דגים וחגבים אין בהם איסור בשר בחלב"
% Translation: "Fish and locusts have no meat-and-milk prohibition"
%
% This is UNIVERSAL - both Mechaber and Rema agree on this point.
% The dispute is about sakana, not BB issur.
%
asserts(base, no_bb_issur(M)) :-
    is_dag_chalav_mixture(M).

% --- Permission: Cooking fish with dairy is permitted ---
%
% SA: "ומותר לבשלם בחלב"
% Translation: "And it is permitted to cook them with milk"
%
% This cooking permission is also universal.
%
asserts(base, heter(bishul, M)) :-
    is_dag_chalav_mixture(M).

% --- Base eating rule (before sakana consideration) ---
%
% Without sakana concern, eating would be permitted.
% This is overridden in mechaber world.
%
asserts(base, heter(achiila, M)) :-
    is_dag_chalav_mixture(M),
    not sakana_applies(M).

% Helper: sakana applies if world asserts sakana
sakana_applies(M) :-
    holds(sakana(M), _).

% ============================================================================
% MECHABER WORLD RULES (Sefardi Tradition)
% ============================================================================

% --- Mechaber: Fish + dairy has SAKANA (health danger) ---
%
% SA: "מפני הסכנה"
% Translation: "Because of the danger"
%
% Beit Yosef cites medical sources warning against fish with dairy.
%
asserts(mechaber, sakana(M)) :-
    is_dag_chalav_mixture(M).

% --- Mechaber: Eating is forbidden due to sakana ---
%
% Since sakana, eating is prohibited (stricter than issur hanaah).
% Sakana is treated more stringently than regular issur.
%
asserts(mechaber, issur(achiila, M, sakana)) :-
    is_dag_chalav_mixture(M).

% ============================================================================
% REMA WORLD RULES (Ashkenazi Tradition)
% ============================================================================

% --- Rema: Override - NO sakana concern ---
%
% Rema (silence) + Taz + Shach: The medical sources are not relied upon.
% Ashkenazi practice permits fish with dairy.
%
% This uses the override mechanism to negate mechaber's sakana.
% IMPORTANT: The third argument is the NEW VALUE, not 'invalid'.
% The override replaces sakana(M) with no_sakana(M) in rema world.
%
override(rema, sakana(M), no_sakana) :-
    is_dag_chalav_mixture(M).

% --- Rema: Explicit no_sakana assertion ---
%
% For clarity, explicitly assert there is no sakana.
%
asserts(rema, no_sakana(M)) :-
    is_dag_chalav_mixture(M).

% --- Rema: Eating is permitted ---
%
% With no sakana concern, eating is permitted.
%
asserts(rema, heter(achiila, M)) :-
    is_dag_chalav_mixture(M).

% ============================================================================
% MACHLOKET MARKER
% ============================================================================

% --- Machloket: dag_chalav dispute between Mechaber and Rema ---
%
% This predicate identifies the dispute for query systems and
% allows users to find all disagreements programmatically.
%
% machloket(Topic, AuthorityA, AuthorityB, Context)
%
machloket(dag_chalav, mechaber, rema, M) :-
    is_dag_chalav_mixture(M).

% ============================================================================
% WORLD INHERITANCE
% ============================================================================

% Note: World inheritance is defined in kripke_rules.lp:
%
% accessible(base, mechaber).     % Mechaber inherits from base
% accessible(base, rema).         % Rema inherits from base
% accessible(mechaber, sefardi_yo). % Sefardi traditions inherit from mechaber
% accessible(rema, ashk_mb).      % Ashkenazi traditions inherit from rema
% accessible(rema, ashk_ah).
%
% This means:
% - sefardi_yo inherits mechaber's sakana ruling
% - ashk_mb, ashk_ah inherit rema's heter ruling

% ============================================================================
% HELPER PREDICATES
% ============================================================================

% Should be defined in base.lp:
%
% is_dag_chalav_mixture(M) :-
%     mixture(M),
%     contains(M, F1), food_type(F1, dag),
%     contains(M, F2), food_type(F2, chalav).

% ============================================================================
% SAMPLE QUERIES
% ============================================================================

% To test this encoding:
%
% 1. Mechaber world (sakana):
%    ?- holds(sakana(m1), mechaber).
%    Expected: True
%
%    ?- holds(issur(achiila, m1, sakana), mechaber).
%    Expected: True
%
% 2. Rema world (mutar):
%    ?- holds(sakana(m1), rema).
%    Expected: False
%
%    ?- holds(heter(achiila, m1), rema).
%    Expected: True
%
% 3. Machloket detection:
%    ?- machloket(dag_chalav, A, B, _).
%    Expected: A=mechaber, B=rema
%
% 4. Inheritance test:
%    ?- holds(sakana(m1), sefardi_yo).
%    Expected: True (inherits from mechaber)
%
%    ?- holds(heter(achiila, m1), ashk_mb).
%    Expected: True (inherits from rema)

% ============================================================================
% SHOW DIRECTIVES
% ============================================================================

#show asserts/2.
#show holds/2.
#show override/3.
#show machloket/4.
#show rule/1.
#show makor/2.
#show madrega/2.
#show scope/2.
#show sakana/1.
#show no_sakana/1.
#show no_bb_issur/1.

% ============================================================================
% END OF FILE
% ============================================================================
