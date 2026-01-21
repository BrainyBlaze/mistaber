% mistaber/dsl/builtins/bitul.lp
% Bitul (nullification) builtin rules for HLL

% Standard bitul threshold
bitul_ratio(60).

% Check if issur is nullified in mixture
issur_batel(M) :-
    mixture(M),
    ratio(M, R),
    bitul_ratio(T),
    R >= T,
    not min_lo_batel(M).

% Min (same species) is not nullified
min_lo_batel(M) :-
    mixture(M),
    contains(M, F1),
    contains(M, F2),
    F1 != F2,
    same_species(F1, F2).

% Same species check
same_species(F1, F2) :-
    food_type(F1, Category),
    food_type(F2, Category),
    specific_category(Category).

specific_category(beheima).
specific_category(chaya).
specific_category(of).
specific_category(dag).

% Davar sheyesh lo matirin - something that will become permitted
% is not nullified
davar_sheyesh_lo_matirin(M) :-
    mixture(M),
    contains(M, F),
    will_become_permitted(F).

% Override bitul for davar sheyesh lo matirin
min_lo_batel(M) :-
    mixture(M),
    davar_sheyesh_lo_matirin(M).
