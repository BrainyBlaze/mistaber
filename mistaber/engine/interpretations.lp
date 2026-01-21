% mistaber/engine/interpretations.lp
% Interpretation layer for commentators (Shach, Taz, etc.)
%
% Commentators are NOT separate worlds - they are interpretation functions
% that operate WITHIN a world, modifying rule conditions.

% ============================================================================
% COMMENTATOR DECLARATIONS
% ============================================================================

commentator(shach).        % Sifsei Kohen - R' Shabsai HaKohen
commentator(taz).          % Turei Zahav - R' David HaLevi Segal
commentator(pri_megadim).  % R' Yosef Teomim
commentator(pri_chadash).  % R' Chizkiyah da Silva

% ============================================================================
% INTERPRETATION RELATIONSHIPS
% ============================================================================

% Who interprets whom
interprets(shach, mechaber).
interprets(taz, mechaber).
interprets(pri_megadim, shach).
interprets(pri_megadim, taz).
interprets(pri_chadash, mechaber).

% ============================================================================
% INTERPRETATION TYPES
% ============================================================================

% Type 1: Adds a condition to a rule
interpretation(Comm, Rule, adds_condition(Cond)) :-
    adds_condition(Comm, Rule, Cond).

% Type 2: Removes/relaxes a condition
interpretation(Comm, Rule, removes_condition(Cond)) :-
    removes_condition(Comm, Rule, Cond).

% Type 3: Restricts scope
interpretation(Comm, Rule, restricts_to(Scope)) :-
    restricts_scope(Comm, Rule, Scope).

% Type 4: Expands scope
interpretation(Comm, Rule, expands_to(Scope)) :-
    expands_scope(Comm, Rule, Scope).

% ============================================================================
% PRECEDENCE SYSTEM
% ============================================================================

% Default precedence (higher number = wins in conflict)
interpretation_precedence(mechaber, taz, 1).
interpretation_precedence(mechaber, shach, 2).
interpretation_precedence(mechaber, pri_chadash, 3).

% Override precedence from config if provided
effective_precedence(Authority, Comm, Prec) :-
    config_interp_precedence(Comm, Prec),
    interprets(Comm, Authority).

effective_precedence(Authority, Comm, Prec) :-
    interpretation_precedence(Authority, Comm, Prec),
    not config_interp_precedence(Comm, _).

% ============================================================================
% CONFLICT RESOLUTION
% ============================================================================

% An interpretation is superseded if another has higher precedence
superseded_interpretation(Authority, Rule, Comm1) :-
    interpretation(Comm1, Rule, I1),
    interpretation(Comm2, Rule, I2),
    interprets(Comm1, Authority),
    interprets(Comm2, Authority),
    Comm1 != Comm2,
    effective_precedence(Authority, Comm1, Prec1),
    effective_precedence(Authority, Comm2, Prec2),
    Prec2 > Prec1,
    conflicts(I1, I2).

% Effective interpretation is one that's not superseded
effective_interpretation(Authority, Rule, Interp) :-
    interpretation(Comm, Rule, Interp),
    interprets(Comm, Authority),
    not superseded_interpretation(Authority, Rule, Comm).

% ============================================================================
% CONFLICT DETECTION
% ============================================================================

% Two interpretations conflict if they have opposing effects
% Variables must be grounded by the interpretation/3 predicate

% adds_condition vs removes_condition conflict
conflicts(adds_condition(C), removes_condition(C)) :-
    interpretation(_, _, adds_condition(C)),
    interpretation(_, _, removes_condition(C)).

conflicts(removes_condition(C), adds_condition(C)) :-
    interpretation(_, _, removes_condition(C)),
    interpretation(_, _, adds_condition(C)).

% restricts_to vs expands_to conflict
conflicts(restricts_to(S), expands_to(S)) :-
    interpretation(_, _, restricts_to(S)),
    interpretation(_, _, expands_to(S)).

conflicts(expands_to(S), restricts_to(S)) :-
    interpretation(_, _, expands_to(S)),
    interpretation(_, _, restricts_to(S)).

% ============================================================================
% SHOW DIRECTIVES
% ============================================================================

#show commentator/1.
#show interprets/2.
#show interpretation/3.
#show effective_interpretation/3.
#show interpretation_precedence/3.
