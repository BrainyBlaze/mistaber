food_type(F, Parent) :- food_type(F, Child), subcategory_of(Child, Parent).
mixture_contains_basar(M) :- mixture(M), contains(M, F), food_type(F, basar).
mixture_contains_chalav(M) :- mixture(M), contains(M, F), food_type(F, chalav).
mixture_is_basar_bechalav(M) :- mixture_contains_basar(M), mixture_contains_chalav(M).
known_food_type(F) :- food_type(F, _).
classification_unknown(F) :- food(F), not known_food_type(F).