% core/ontology/worlds/ashk_ah.lp
% Ashkenazi - Aruch Hashulchan tradition
% R' Yechiel Michel Epstein
%
% The Aruch Hashulchan represents Russian/Lithuanian Ashkenazi practice.
% Generally more lenient than the Mishnah Berurah, reflecting practical
% halachic reality of his time.
%
% IMPORTANT: The AH draws from both Rema AND the Vilna Gaon, making it
% a Tier 3 world with MULTIPLE parents in the Kripke DAG.

% === World Declaration ===
world(ashk_ah).

% === Accessibility (Kripke Semantics) ===
% ashk_ah inherits from BOTH rema AND gra (multiple parents)
% This reflects R' Epstein's methodology of synthesizing both traditions
accessible(ashk_ah, rema).
accessible(ashk_ah, gra).

% === Safek Policy ===
% Aruch Hashulchan is more lenient - follows standard safek d'rabanan l'kula
safek_policy(ashk_ah, d_oraita, l_chumra).   % Same as base
safek_policy(ashk_ah, d_rabanan, l_kula).    % Standard (lenient)

% === Include Corpus ===
#include "../corpus/yd_87/base.lp".

% ============================================================================
% YOREH DEAH 87: ARUCH HASHULCHAN RULINGS
% ============================================================================

% ----------------------------------------------------------------------------
% YD 87:1 - BEHEIMA + CHALAV: Agrees with Rema (d'oraita)
% ----------------------------------------------------------------------------
% No override needed - inherits from Rema

% ----------------------------------------------------------------------------
% YD 87:3 - FISH + DAIRY: Agrees with Rema/GRA (permitted)
% ----------------------------------------------------------------------------
% AH follows both Rema and GRA in permitting fish with dairy
% No override needed - inherits from both parent worlds

% ----------------------------------------------------------------------------
% WAITING TIME: More lenient interpretation
% ----------------------------------------------------------------------------
% AH discusses various waiting periods more leniently
rule(r_ah_waiting_time).
makor(r_ah_waiting_time, aruch_hashulchan("yd:89")).
scope(r_ah_waiting_time, ashk_ah).

% AH is lenient on accidental meat-dairy contact
rule(r_ah_accidental_contact).
makor(r_ah_accidental_contact, aruch_hashulchan("yd:91")).
scope(r_ah_accidental_contact, ashk_ah).

% === Minhag Region ===
minhag_region(ashk_ah, ashkenaz_russian).

% === Show Directives ===
#show world/1.
#show accessible/2.
#show safek_policy/3.
#show minhag_region/2.
#show rule/1.
#show makor/2.
