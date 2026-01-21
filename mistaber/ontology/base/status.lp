% mistaber/ontology/base/status.lp
% Status modality definitions and relationships

% Status types (defined in schema)
% status(assur).      % forbidden
% status(mutar).      % permitted
% status(chiyuv).     % obligation
% status(reshut).     % optional
% status(mitzvah).    % meritorious
% status(sakanah).    % danger

% Stringency levels (defined in schema)
% stringency_level(lechatchila).  % ab initio
% stringency_level(bediavad).     % post facto

% Status relationships
% Something forbidden lechatchila may be permitted bediavad
permitted_bediavad(W, A, F, C) :-
    forbidden(W, A, F, C),
    has_bediavad_heter(W, A, F, C).

% Sakanah is distinct from issur but may overlap
status_conflict(F, assur, sakanah) :-
    forbidden(_, _, F, _),
    sakanah(F).

% Sakanah predicate
sakanah(F) :- food(F), has_sakanah_status(F).
