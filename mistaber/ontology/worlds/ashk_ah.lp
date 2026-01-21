% mistaber/ontology/worlds/ashk_ah.lp
% Ashkenazi - Aruch Hashulchan tradition
% R' Yechiel Michel Epstein (1829-1908)
%
% The Aruch Hashulchan represents Russian/Lithuanian Ashkenazi practice.
% Generally more lenient than the Mishnah Berurah, reflecting practical
% halachic reality of his time.
%
% KEY CHARACTERISTICS:
% - Draws from both Rema AND the Vilna Gaon (multiple inheritance)
% - Treats safek d'rabanan l'kula (lenient on rabbinic doubts)
% - Reflects actual community practice over theoretical stringency
%
% INHERITANCE: This is a Tier 3 world with MULTIPLE parents in the Kripke DAG.
% Most halachic behavior is inherited from rema and gra via accessible/2.
% Overrides are only declared here where AH explicitly differs from both parents.

% === World Declaration ===
world(ashk_ah).

% === Accessibility (Kripke Semantics) ===
% ashk_ah inherits from BOTH rema AND gra (multiple parents)
% This reflects R' Epstein's methodology of synthesizing both traditions
accessible(ashk_ah, rema).
accessible(ashk_ah, gra).

% === Safek Policy ===
% Aruch Hashulchan follows standard safek rules:
% - Safek d'oraita l'chumra (stringent on Torah-level doubts)
% - Safek d'rabanan l'kula (lenient on rabbinic doubts)
% This contrasts with Mishnah Berurah which is l'chumra on both.
safek_policy(ashk_ah, d_oraita, l_chumra).   % Standard Torah-level stringency
safek_policy(ashk_ah, d_rabanan, l_kula).    % Lenient on rabbinic (differs from MB)

% === Include Corpus ===
#include "../corpus/yd_87/base.lp".

% ============================================================================
% YOREH DEAH 87: ARUCH HASHULCHAN RULINGS
% ============================================================================
%
% For YD 87 (basar bechalav), the Aruch Hashulchan largely agrees with both
% Rema and GRA. All behavior is inherited via accessible/2 - no overrides needed.
%
% Inherited from Rema:
%   - Beheima + chalav: d'oraita prohibition (YD 87:1)
%   - Of + chalav: d'rabanan prohibition (YD 87:3)
%   - Chaya + chalav: d'rabanan prohibition (YD 87:3)
%
% Inherited from both Rema and GRA:
%   - Fish + dairy: permitted, no sakana concern (YD 87:3)
%
% NOTE: AH-specific leniencies for waiting time (YD 89) and accidental contact
% (YD 91) would be implemented when those simanim are added to the corpus.

% === Minhag Region ===
minhag_region(ashk_ah, ashkenaz_russian).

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
