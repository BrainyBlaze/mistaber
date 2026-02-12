policy_global_type(shiur_system).
has_policy_override(W, P) :- policy_override(W, P, _).
policy_derived(W, P, V) :- policy_override(W, P, V).
policy_derived(W, P, V) :- world(W), config_policy(P, V), not has_policy_override(W, P).
policy(W, P, V) :- policy_derived(W, P, V).
bitul_threshold(57) :- policy(_, shiur_system, chazon_ish).
bitul_threshold(60) :- policy(_, shiur_system, rav_chaim_naeh).
:- config_policy(P, _), not policy_type(P).
:- config_policy(P, V), not policy_value(P, V).
:- config_policy(P, V1), config_policy(P, V2), V1 != V2.
:- policy_override(W, _, _), not world(W).
:- policy_override(_, P, _), not policy_type(P).
:- policy_override(_, P, V), not policy_value(P, V).
:- policy_override(_, P, _), policy_global_type(P).
:- policy(W, P, V), not policy_derived(W, P, V).
:- policy(W, P, V1), policy(W, P, V2), V1 != V2.
:- policy_global_type(P), world(W), not policy(W, P, _).
:- policy_global_type(P), policy(W1, P, V1), policy(W2, P, V2), V1 != V2.
:- bitul_threshold(T1), bitul_threshold(T2), T1 != T2.
#show policy/3.
#show policy_global_type/1.
#show bitul_threshold/1.