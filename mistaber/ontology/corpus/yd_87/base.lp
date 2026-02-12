basar_type(beheima).
basar_type(chaya).
basar_type(of).
basar_type(dag).
issur_type_bb(bishul).
issur_type_bb(achiila).
issur_type_bb(hanaah).
makor_type(sa).
makor_type(rema).
makor_type(taz).
makor_type(shach).
bishul_manner(hot).
bishul_manner(cold).
is_basar_type(T) :- basar_type(T).
mixture_has_basar(M, BType) :- mixture(M), contains(M, F), food(F), food_type(F, BType), is_basar_type(BType).
mixture_has_chalav(M) :- mixture(M), contains(M, F), food(F), food_type(F, chalav).
mixture_has_any_basar(M) :- mixture_has_basar(M, _).
is_beheima_chalav_mixture(M) :- mixture_has_basar(M, beheima), mixture_has_chalav(M).
is_chaya_chalav_mixture(M) :- mixture_has_basar(M, chaya), mixture_has_chalav(M).
is_of_chalav_mixture(M) :- mixture_has_basar(M, of), mixture_has_chalav(M).
is_dag_chalav_mixture(M) :- mixture_has_basar(M, dag), mixture_has_chalav(M).
basar_chalav_madrega(M, d_oraita) :- is_beheima_chalav_mixture(M).
basar_chalav_madrega(M, d_rabanan) :- is_chaya_chalav_mixture(M).
basar_chalav_madrega(M, d_rabanan) :- is_of_chalav_mixture(M).
basar_chalav_is_dag(M) :- is_dag_chalav_mixture(M).
requires_bb_evaluation(M) :- mixture(M), mixture_has_any_basar(M), mixture_has_chalav(M).
requires_bishul_manner(M, hot) :- is_beheima_chalav_mixture(M).
#show mixture_has_basar/2.
#show mixture_has_chalav/1.
#show is_beheima_chalav_mixture/1.
#show is_chaya_chalav_mixture/1.
#show is_of_chalav_mixture/1.
#show is_dag_chalav_mixture/1.
#show basar_chalav_madrega/2.
#show requires_bb_evaluation/1.