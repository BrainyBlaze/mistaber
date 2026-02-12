shiur_value(k_zayit, 27, chazon_ish).
shiur_value(k_zayit, 29, rav_chaim_naeh).
shiur_value(k_beitza, 54, chazon_ish).
shiur_value(k_beitza, 58, rav_chaim_naeh).
nullified(M) :- mixture(M), ratio(M, R), bitul_threshold(T), R >= T.
above_shiur(F, S) :- food(F), shiur(F, S, Amount), shiur_value(S, Threshold, System), policy(_, shiur_system, System), Amount >= Threshold.
below_shiur(F, S) :- food(F), shiur(F, S, Amount), shiur_value(S, Threshold, System), policy(_, shiur_system, System), Amount < Threshold.