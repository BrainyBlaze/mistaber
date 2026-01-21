% mistaber/ontology/worlds/sefardi_yo.lp
% Sefardi - Yalkut Yosef tradition
% R' Ovadia Yosef (1920-2013) / R' Yitzhak Yosef
%
% Yalkut Yosef is the primary halachic authority for Sefardi/Edot HaMizrach Jewry.
% Follows the Mechaber (Shulchan Aruch) with rulings of R' Ovadia Yosef.
%
% KEY DIFFERENCE FROM ASHKENAZI WORLDS:
% Sefardi tradition follows the Mechaber's sakana ruling on fish+dairy.
% Unlike Rema/GRA/Ashkenazi poskim who permit it, Sefardim avoid fish+dairy.

% === World Declaration ===
world(sefardi_yo).

% === Accessibility (Kripke Semantics) ===
% sefardi_yo inherits from mechaber (Sefardi tradition)
accessible(sefardi_yo, mechaber).

% === Safek Policy ===
% Follows Mechaber's approach - standard safek policies
safek_policy(sefardi_yo, d_oraita, l_chumra).  % Same as base
safek_policy(sefardi_yo, d_rabanan, l_kula).   % Standard (lenient)

% === Include Corpus ===
#include "../corpus/yd_87/base.lp".

% ============================================================================
% YOREH DEAH 87: YALKUT YOSEF RULINGS
% ============================================================================
% Yalkut Yosef generally follows the Mechaber's rulings.
% Most behavior is inherited via accessible(sefardi_yo, mechaber).
%
% INHERITANCE FROM MECHABER:
% - Beheima + Chalav: d'oraita issur (inherited)
% - Of + Chalav: d'rabanan issur for eating, permitted for cooking/benefit (inherited)
% - Chaya + Chalav: d'rabanan issur for eating, permitted for cooking/benefit (inherited)
% - Dag + Chalav: SAKANA - forbidden due to health concerns (inherited)
%   This is the KEY difference from Ashkenazi worlds which permit fish+dairy
%
% Overrides would be declared here if Yalkut Yosef disagrees with Mechaber.
% Currently no overrides needed for YD 87 - full agreement.

% === Minhag Region ===
minhag_region(sefardi_yo, sefardi_edot_hamizrach).

% === Show Directives ===
#show world/1.
#show accessible/2.
#show safek_policy/3.
#show minhag_region/2.
#show scope/2.
#show madrega/2.
#show asserts/2.
