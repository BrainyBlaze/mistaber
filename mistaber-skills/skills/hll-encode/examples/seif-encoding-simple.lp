% mistaber/ontology/corpus/yd_87/base.lp (shared definitions)
% mistaber/ontology/worlds/mechaber.lp (world-specific if needed)
%
% Yoreh Deah Siman 87 Seif 1: Beheima Bechalav
%
% Encoded: 2026-01-20T10:00:00Z
% Reviewer: Domain Expert
% Corpus: corpus-sources-YD-87-1.yaml
%
% Topic: The biblical prohibition of cooking and eating meat (domestic animal)
%        with milk.
%
% NOTE: In actual codebase:
% - Shared definitions go in corpus/yd_87/base.lp
% - World-specific rules go in worlds/*.lp with #include of base.lp
% - Universal rules (no machloket) can go in base.lp directly
%
% Summary:
%   - UNIVERSAL: Beheima + chalav is forbidden d'oraita
%   - Applies to eating, cooking, and deriving benefit
%   - No machloket on this core rule

% === Include dependencies ===
% From worlds/mechaber.lp:
#include "../corpus/yd_87/base.lp".

% ============================================================================
% RULE DECLARATIONS
% ============================================================================
% Rule naming convention: r_{topic}_{specific} (topic-based, not siman-seif)
% "bb" = basar bechalav (meat and milk)

rule(r_bb_beheima_achiila).
rule(r_bb_beheima_bishul).
rule(r_bb_beheima_hanaah).
rule(r_bb_of_achiila).
rule(r_bb_of_bishul).

% ============================================================================
% MAKOR (SOURCE) CHAINS
% ============================================================================

% Primary source - Shulchan Aruch
makor(r_bb_beheima_achiila, sa("yd:87:1")).
makor(r_bb_beheima_bishul, sa("yd:87:1")).
makor(r_bb_beheima_hanaah, sa("yd:87:1")).
makor(r_bb_of_achiila, sa("yd:87:1")).
makor(r_bb_of_bishul, sa("yd:87:1")).

% Derivation chain for beheima (Torah source)
makor(r_bb_beheima_achiila, tur("yd:87")).
makor(r_bb_beheima_achiila, rambam("maachalot:9:1")).
makor(r_bb_beheima_achiila, gemara("chullin:115b")).
makor(r_bb_beheima_achiila, mishnah("chullin:8:1")).
makor(r_bb_beheima_achiila, torah("shemot:23:19")).

makor(r_bb_beheima_bishul, torah("shemot:23:19")).
makor(r_bb_beheima_hanaah, torah("devarim:14:21")).

% Derivation chain for fowl (rabbinic extension)
makor(r_bb_of_achiila, gemara("chullin:104a")).
makor(r_bb_of_bishul, gemara("chullin:104a")).

% ============================================================================
% MADREGA (NORMATIVE LEVEL)
% ============================================================================

% Beheima + chalav is d'oraita (biblical)
madrega(r_bb_beheima_achiila, d_oraita).
madrega(r_bb_beheima_bishul, d_oraita).
madrega(r_bb_beheima_hanaah, d_oraita).

% Fowl + chalav is d'rabanan (rabbinic)
madrega(r_bb_of_achiila, d_rabanan).
madrega(r_bb_of_bishul, d_rabanan).

% ============================================================================
% SCOPE (WORLD ASSIGNMENT)
% ============================================================================

% All rules are universal (base world) - no machloket on seif 1
% Note: In actual codebase, base rules typically go in corpus/yd_XX/base.lp
% World-specific rules go in worlds/mechaber.lp etc.
scope(r_bb_beheima_achiila, base).
scope(r_bb_beheima_bishul, base).
scope(r_bb_beheima_hanaah, base).
scope(r_bb_of_achiila, base).
scope(r_bb_of_bishul, base).

% ============================================================================
% BASE WORLD RULES
% ============================================================================

% --- BEHEIMA (Domestic Animal) Rules ---

% Eating beheima + chalav is forbidden d'oraita
%
% SA: "בשר בחלב אסור לבשלו ואסור לאכלו"
% Translation: "Meat in milk is forbidden to cook and forbidden to eat"
%
asserts(base, issur(achiila, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

% Cooking beheima + chalav is forbidden d'oraita
asserts(base, issur(bishul, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

% Deriving benefit from beheima + chalav is forbidden d'oraita
%
% SA: "ואסור בהנאה"
% Translation: "And it is forbidden to derive benefit"
%
asserts(base, issur(hanaah, M, d_oraita)) :-
    is_beheima_chalav_mixture(M).

% --- OF (Fowl) Rules ---

% Eating fowl + chalav is forbidden d'rabanan
%
% SA: "ובשר עוף... אסור מדרבנן"
% Translation: "And fowl meat... is forbidden rabbinically"
%
asserts(base, issur(achiila, M, d_rabanan)) :-
    is_of_chalav_mixture(M).

% Cooking fowl + chalav is forbidden d'rabanan
asserts(base, issur(bishul, M, d_rabanan)) :-
    is_of_chalav_mixture(M).

% NOTE: Fowl + chalav is PERMITTED for hanaah (benefit)
% This is NOT encoded as issur - the absence means mutar

% ============================================================================
% HELPER PREDICATES
% ============================================================================

% These should be defined in base.lp or schema files:
%
% is_beheima_chalav_mixture(M) :-
%     mixture(M),
%     contains(M, F1), food_type(F1, beheima),
%     contains(M, F2), food_type(F2, chalav).
%
% is_of_chalav_mixture(M) :-
%     mixture(M),
%     contains(M, F1), food_type(F1, of),
%     contains(M, F2), food_type(F2, chalav).

% ============================================================================
% SHOW DIRECTIVES
% ============================================================================

#show asserts/2.
#show holds/2.
#show rule/1.
#show makor/2.
#show madrega/2.
#show scope/2.

% ============================================================================
% END OF FILE
% ============================================================================
