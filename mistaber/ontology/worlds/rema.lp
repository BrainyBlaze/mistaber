% World definition: rema
world(rema).
accessible(rema, base).


rule(r_rema_bb_beheima_achiila).
makor(r_rema_bb_beheima_achiila, sa("yd:87:1")).
madrega(r_rema_bb_beheima_achiila, d_oraita).
scope(r_rema_bb_beheima_achiila, rema).
rule(r_rema_bb_beheima_bishul).
makor(r_rema_bb_beheima_bishul, sa("yd:87:1")).
madrega(r_rema_bb_beheima_bishul, d_oraita).
scope(r_rema_bb_beheima_bishul, rema).
rule(r_rema_bb_beheima_hanaah).
makor(r_rema_bb_beheima_hanaah, sa("yd:87:1")).
madrega(r_rema_bb_beheima_hanaah, d_oraita).
scope(r_rema_bb_beheima_hanaah, rema).
rule(r_rema_bb_hanaah_non_doraita).
makor(r_rema_bb_hanaah_non_doraita, rema("yd:87:1")).
scope(r_rema_bb_hanaah_non_doraita, rema).
rule(r_rema_bb_of_achiila).
makor(r_rema_bb_of_achiila, sa("yd:87:3")).
madrega(r_rema_bb_of_achiila, d_rabanan).
scope(r_rema_bb_of_achiila, rema).
rule(r_rema_bb_chaya_achiila).
makor(r_rema_bb_chaya_achiila, sa("yd:87:3")).
madrega(r_rema_bb_chaya_achiila, d_rabanan).
scope(r_rema_bb_chaya_achiila, rema).
rule(r_rema_dag_chalav_mutar).
makor(r_rema_dag_chalav_mutar, rema("yd:87:3")).
makor(r_rema_dag_chalav_mutar, taz("yd:87:3")).
makor(r_rema_dag_chalav_mutar, shach("yd:87:5")).
scope(r_rema_dag_chalav_mutar, rema).
rule(r_rema_bb_treif_no_bb).
makor(r_rema_bb_treif_no_bb, rema("yd:87:4")).
scope(r_rema_bb_treif_no_bb, rema).
minhag_region(rema, ashkenaz).
asserts(rema, issur(achiila, M, d_oraita)) :- is_beheima_chalav_mixture(M).
asserts(rema, issur(bishul, M, d_oraita)) :- is_beheima_chalav_mixture(M).
asserts(rema, issur(hanaah, M, d_oraita)) :- is_beheima_chalav_mixture(M).
asserts(rema, heter(hanaah, M)) :- basar_chalav_madrega(M, d_rabanan).
asserts(rema, issur(achiila, M, d_rabanan)) :- is_of_chalav_mixture(M).
asserts(rema, heter(bishul, M)) :- is_of_chalav_mixture(M).
asserts(rema, heter(hanaah, M)) :- is_of_chalav_mixture(M).
asserts(rema, issur(achiila, M, d_rabanan)) :- is_chaya_chalav_mixture(M).
asserts(rema, heter(bishul, M)) :- is_chaya_chalav_mixture(M).
asserts(rema, heter(hanaah, M)) :- is_chaya_chalav_mixture(M).
override(rema, sakana(M), no_sakana) :- is_dag_chalav_mixture(M).
override(rema, issur(achiila, M, sakana), permitted) :- is_dag_chalav_mixture(M).
asserts(rema, heter(achiila, M)) :- is_dag_chalav_mixture(M).
asserts(rema, heter(bishul, M)) :- is_dag_chalav_mixture(M).
asserts(rema, heter(hanaah, M)) :- is_dag_chalav_mixture(M).
asserts(rema, no_sakana(M)) :- is_dag_chalav_mixture(M).
machloket(dag_chalav, mechaber, rema, M) :- is_dag_chalav_mixture(M).
asserts(rema, no_bb_issur(M)) :- mixture(M), contains(M, F), food(F), is_treifa(F).
#show world/1.
#show accessible/2.
#show asserts/2.
#show holds/2.
#show override/3.
#show overridden/2.
#show machloket/4.
#show rule/1.
#show makor/2.
#show madrega/2.
#show minhag_region/2.