% mistaber/ontology/base/shiur.lp
% Measurement (shiur) definitions and rules

% Shiur types (defined in schema)
% shiur_type(k_zayit).     % olive volume
% shiur_type(k_beitza).    % egg volume
% shiur_type(shishim).     % 1:60 ratio
% shiur_type(noten_taam).  % taste threshold

% Shiur system values (in appropriate units)
% These vary by posek/shiur_system policy
shiur_value(k_zayit, 27, chazon_ish).    % 27cc
shiur_value(k_zayit, 29, rav_chaim_naeh). % 29cc
shiur_value(k_beitza, 54, chazon_ish).    % 54cc
shiur_value(k_beitza, 58, rav_chaim_naeh). % 58cc

% Bitul threshold (policy-driven; see mistaber/engine/policy.lp)

% Bitul rules
nullified(M) :-
    mixture(M),
    ratio(M, R),
    bitul_threshold(T),
    R >= T.

% Amount comparison with shiur
above_shiur(F, S) :-
    food(F),
    shiur(F, S, Amount),
    shiur_value(S, Threshold, System),
    policy(_, shiur_system, System),
    Amount >= Threshold.

below_shiur(F, S) :-
    food(F),
    shiur(F, S, Amount),
    shiur_value(S, Threshold, System),
    policy(_, shiur_system, System),
    Amount < Threshold.
