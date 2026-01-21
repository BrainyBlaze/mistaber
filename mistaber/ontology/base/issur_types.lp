% mistaber/ontology/base/issur_types.lp
% Issur (prohibition) type definitions and relationships

% Base issur types (defined in schema)
% issur_type(achiila).   % eating
% issur_type(hanaah).    % benefit
% issur_type(bishul).    % cooking
% issur_type(taarovet).  % mixture
% issur_type(kli).       % vessel

% Issur type relationships
% Certain issurim imply others
implies_issur(achiila, hanaah) :- .  % If eating forbidden, benefit usually is too (with exceptions)

% Issur type to action type mapping
issur_to_action(achiila, achiila).
issur_to_action(hanaah, hanaah).
issur_to_action(bishul, bishul).
