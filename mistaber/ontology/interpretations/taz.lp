% mistaber/ontology/interpretations/taz.lp
% Taz (Turei Zahav) - R' David HaLevi Segal
% Commentary on Shulchan Aruch Yoreh Deah
%
% The Taz often engages in rigorous textual analysis of the Shulchan Aruch,
% and frequently disagrees with the Shach's interpretations.

% ============================================================================
% YOREH DEAH 87: TAZ'S INTERPRETATIONS
% ============================================================================

% ----------------------------------------------------------------------------
% YD 87:3 - FISH + DAIRY: Taz's critical analysis
% ----------------------------------------------------------------------------
% The Taz provides CRUCIAL historical-textual analysis on this issue.
%
% HISTORICAL BACKGROUND:
% The Mechaber's stringency on fish+dairy is based on a passage in Beit Yosef
% citing the Tur. However, the Taz (YD 87:3) argues this is a SCRIBAL ERROR
% (ta'ut soferim). The original text said "fish cooked with MEAT is dangerous"
% (referring to sakana - Pesachim 76b), not fish with DAIRY.
%
% The Taz argues:
% 1. There is no Talmudic source for fish+dairy being dangerous
% 2. The passage makes no sense medically or halachically for fish+dairy
% 3. This was likely a printing error that got perpetuated
% 4. Therefore, fish+dairy is completely permitted
%
% This is NOT just a lenient opinion - it's a textual correction claiming
% the stringency is based on a mistake.
%
% Source: Taz YD 87:3, s.v. "v'yesh omrim"

% Taz removes the sakana condition entirely - claims it was never meant
removes_condition(taz, r_bb_dag_sakana, sakana).
makor(interpretation(taz, r_bb_dag_sakana), taz("yd:87:3")).

% Additional context: Taz claims original text referred to fish+MEAT
annotation(taz, r_bb_dag_sakana, scribal_error_argument).
annotation(taz, r_bb_dag_sakana, original_text_said_meat).

% ----------------------------------------------------------------------------
% YD 87:1 - BITUL (Nullification)
% ----------------------------------------------------------------------------
% Taz is sometimes more lenient on bitul calculations, particularly
% when there is significant financial loss at stake (hefsed merubeh)

% Taz: In case of significant loss (hefsed merubeh), can rely on
% additional lenient factors in bitul calculations
expands_scope(taz, r_bitul_shishim, hefsed_merubeh).
makor(interpretation(taz, r_bitul_shishim), taz("yd:92")).

% ============================================================================
% TAZ-SHACH DISPUTES
% ============================================================================
% The Taz and Shach frequently disagree. Common approach:
% - In monetary matters: follow Taz (because of his analysis approach)
% - In issur matters: often follow Shach (because of his thoroughness)
% These can be configured via interpretation_precedence in EngineConfig

dispute(taz, shach, fish_dairy_sakana).
dispute(taz, shach, bitul_calculation).

% ============================================================================
% SHOW DIRECTIVES
% ============================================================================

#show removes_condition/3.
#show expands_scope/3.
#show annotation/3.
#show dispute/3.
#show makor/2.
