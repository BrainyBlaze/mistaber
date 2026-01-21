% mistaber/engine/policy.lp
% Policy-sensitive ASP rules for runtime configuration

% === Policy Parameter Processing ===
% These rules process config_policy/2 facts injected from Python

% Effective safek policy based on runtime config
effective_safek_policy(W, Madrega, l_chumra) :-
    world(W),
    madrega(_, Madrega),
    config_policy("safek_issur", "strict").

effective_safek_policy(W, d_rabanan, l_kula) :-
    world(W),
    config_policy("safek_issur", "lenient").

% Default: fall back to world-level policy if no config override
effective_safek_policy(W, Madrega, Treatment) :-
    safek_policy(W, Madrega, Treatment),
    not config_policy("safek_issur", _).

% === Shiur System ===
bitul_threshold(57) :- config_policy("shiur_system", "chazon_ish").
bitul_threshold(60) :- config_policy("shiur_system", "rav_chaim_naeh").
bitul_threshold(60) :- not config_policy("shiur_system", _).  % Default

% === Show Directives ===
#show effective_safek_policy/3.
#show bitul_threshold/1.
