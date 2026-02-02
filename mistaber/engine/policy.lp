% mistaber/engine/policy.lp
% Runtime policy layer (effective policy derivation + deterministic guardrails).
%
% Inputs:
%   - config_policy(P,V): runtime-global defaults injected from Python
%   - policy_override(W,P,V): per-world overrides (scenarios / ontology facts)
%
% Output:
%   - policy(W,P,V): effective policy consumed by ontology/engine rules
%
% Design invariants:
%   - Overrides take precedence over defaults.
%   - Defaults apply only when a config_policy(P,V) fact exists.
%   - Global-in-solve policy types must be uniform across all worlds.
%   - policy/3 must be derived (no direct assertion bypass).

% ---------------------------------------------------------------------------
% Global-in-solve policy types
% ---------------------------------------------------------------------------

% Some ontology consumers are world-agnostic today (e.g. policy(_, shiur_system, System)).
% To keep compare() coherent in a single solve, these policy types must be
% identical across all worlds.
policy_global_type(shiur_system).

% ---------------------------------------------------------------------------
% Input validation
% ---------------------------------------------------------------------------

% config_policy/2 must use declared policy types/values.
:- config_policy(P, _), not policy_type(P).
:- config_policy(P, V), not policy_value(P, V).

% One value per policy type in config_policy/2 (fail fast on ambiguous runtime config).
:- config_policy(P, V1), config_policy(P, V2), V1 != V2.

% policy_override/3 is the only per-world input layer; validate shape and reject
% overrides for global-in-solve policy types.
:- policy_override(W, _, _), not world(W).
:- policy_override(_, P, _), not policy_type(P).
:- policy_override(_, P, V), not policy_value(P, V).
:- policy_override(_, P, _), policy_global_type(P).

% ---------------------------------------------------------------------------
% Effective policy derivation (override-first, then default-fill)
% ---------------------------------------------------------------------------

has_policy_override(W, P) :- policy_override(W, P, _).

policy_derived(W, P, V) :- policy_override(W, P, V).
policy_derived(W, P, V) :- world(W), config_policy(P, V), not has_policy_override(W, P).

policy(W, P, V) :- policy_derived(W, P, V).

% Disallow asserting policy/3 directly: every policy/3 atom must be derivable.
:- policy(W, P, V), not policy_derived(W, P, V).

% Functional uniqueness: one value per (World, PolicyType).
:- policy(W, P, V1), policy(W, P, V2), V1 != V2.

% Global-in-solve policies must exist for every world and be uniform across worlds.
:- policy_global_type(P), world(W), not policy(W, P, _).
:- policy_global_type(P), policy(W1, P, V1), policy(W2, P, V2), V1 != V2.

% ---------------------------------------------------------------------------
% Shiur / bitul
% ---------------------------------------------------------------------------

% bitul_threshold/1 is derived from the effective shiur_system policy.
bitul_threshold(57) :- policy(_, shiur_system, chazon_ish).
bitul_threshold(60) :- policy(_, shiur_system, rav_chaim_naeh).

% Ensure a single threshold within a solve.
:- bitul_threshold(T1), bitul_threshold(T2), T1 != T2.
