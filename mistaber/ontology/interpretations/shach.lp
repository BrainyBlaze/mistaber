% mistaber/ontology/interpretations/shach.lp
% Shach (Sifsei Kohen) - R' Shabsai HaKohen
% Commentary on Shulchan Aruch Yoreh Deah
%
% The Shach is one of the primary commentaries on the Mechaber,
% often providing more precise conditions and clarifications.

% ============================================================================
% YOREH DEAH 87: SHACH'S INTERPRETATIONS
% ============================================================================

% ----------------------------------------------------------------------------
% YD 87:5 - FISH + DAIRY: Shach's clarification
% ----------------------------------------------------------------------------
% Shach clarifies that the Mechaber's sakana ruling on fish+dairy
% applies specifically when they are COOKED together, not merely mixed.
%
% Source: Shach YD 87:5

adds_condition(shach, r_bb_dag_sakana, cooked_together).
makor(interpretation(shach, r_bb_dag_sakana), shach("yd:87:5")).

% This means: asserts(mechaber, sakana(M)) only fires if cooked_together(M)
% The condition 'cooked_together' is a symbolic marker that the interpretation
% layer checks against mixture properties.

% ----------------------------------------------------------------------------
% YD 87:1 - SHACH ON BITUL
% ----------------------------------------------------------------------------
% Shach discusses bitul requirements for basar bechalav
% Adds precision on when bitul applies

% Shach: Bitul doesn't apply if the issur gives noticeable taste
adds_condition(shach, r_bitul_shishim, not_noten_taam_lifgam).
makor(interpretation(shach, r_bitul_shishim), shach("yd:98:1")).

% ----------------------------------------------------------------------------
% YD 87:3 - POULTRY + DAIRY
% ----------------------------------------------------------------------------
% Shach affirms the d'rabanan nature of of+chalav
% No modification to base rule - just clarification

% ============================================================================
% SHOW DIRECTIVES
% ============================================================================

#show adds_condition/3.
#show makor/2.
