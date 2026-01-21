% mistaber/ontology/base/madrega.lp
% Normative level (madrega) definitions and relationships

% Madrega hierarchy (defined in schema)
% d_oraita > d_rabanan > minhag > chumra

% Transitive strength
stronger_transitive(M1, M2) :- stronger(M1, M2).
stronger_transitive(M1, M3) :- stronger(M1, M2), stronger_transitive(M2, M3).

% Rule priority based on madrega
rule_madrega_stronger(R1, R2) :-
    rule(R1), rule(R2), R1 != R2,
    madrega(R1, M1), madrega(R2, M2),
    stronger_transitive(M1, M2).

% Default madrega for rules without explicit level
default_madrega(R, d_rabanan) :-
    rule(R),
    not madrega(R, d_oraita),
    not madrega(R, d_rabanan),
    not madrega(R, minhag),
    not madrega(R, chumra).
