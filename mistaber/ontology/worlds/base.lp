% mistaber/ontology/worlds/base.lp
% Base world - common halachic ground from Shulchan Aruch

% Declare this world
world(base).

% Base is the root - no parent
% actual_world can be set by user

% Default safek policies (can be overridden by child worlds)
safek_policy(base, d_oraita, l_chumra).   % Biblical doubt -> stringent
safek_policy(base, d_rabanan, l_kula).    % Rabbinic doubt -> lenient

% Show directives for debugging
#show world/1.
#show accessible/2.
#show safek_policy/3.
