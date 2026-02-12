% World definition: ashk_mb
world(ashk_mb).
accessible(ashk_mb, rema).


safek_policy(ashk_mb, d_oraita, l_chumra).
safek_policy(ashk_mb, d_rabanan, l_chumra).
rule(r_mb_bb_beheima_achiila).
makor(r_mb_bb_beheima_achiila, mishnah_berurah("yd:87:1")).
madrega(r_mb_bb_beheima_achiila, d_oraita).
scope(r_mb_bb_beheima_achiila, ashk_mb).
rule(r_mb_bb_beheima_bishul).
makor(r_mb_bb_beheima_bishul, mishnah_berurah("yd:87:1")).
madrega(r_mb_bb_beheima_bishul, d_oraita).
scope(r_mb_bb_beheima_bishul, ashk_mb).
rule(r_mb_bb_beheima_hanaah).
makor(r_mb_bb_beheima_hanaah, mishnah_berurah("yd:87:1")).
madrega(r_mb_bb_beheima_hanaah, d_oraita).
scope(r_mb_bb_beheima_hanaah, ashk_mb).
rule(r_mb_bb_of_achiila).
makor(r_mb_bb_of_achiila, mishnah_berurah("yd:87:3")).
madrega(r_mb_bb_of_achiila, d_rabanan).
scope(r_mb_bb_of_achiila, ashk_mb).
rule(r_mb_bb_of_bishul_mutar).
makor(r_mb_bb_of_bishul_mutar, mishnah_berurah("yd:87:3")).
scope(r_mb_bb_of_bishul_mutar, ashk_mb).
rule(r_mb_bb_of_hanaah_mutar).
makor(r_mb_bb_of_hanaah_mutar, mishnah_berurah("yd:87:3")).
scope(r_mb_bb_of_hanaah_mutar, ashk_mb).
rule(r_mb_bb_chaya_achiila).
makor(r_mb_bb_chaya_achiila, mishnah_berurah("yd:87:3")).
madrega(r_mb_bb_chaya_achiila, d_rabanan).
scope(r_mb_bb_chaya_achiila, ashk_mb).
rule(r_mb_bb_chaya_bishul_mutar).
makor(r_mb_bb_chaya_bishul_mutar, mishnah_berurah("yd:87:3")).
scope(r_mb_bb_chaya_bishul_mutar, ashk_mb).
rule(r_mb_bb_chaya_hanaah_mutar).
makor(r_mb_bb_chaya_hanaah_mutar, mishnah_berurah("yd:87:3")).
scope(r_mb_bb_chaya_hanaah_mutar, ashk_mb).
rule(r_mb_dag_chalav_achiila).
makor(r_mb_dag_chalav_achiila, mishnah_berurah("yd:87:3")).
scope(r_mb_dag_chalav_achiila, ashk_mb).
rule(r_mb_dag_chalav_bishul).
makor(r_mb_dag_chalav_bishul, mishnah_berurah("yd:87:3")).
scope(r_mb_dag_chalav_bishul, ashk_mb).
rule(r_mb_dag_chalav_hanaah).
makor(r_mb_dag_chalav_hanaah, mishnah_berurah("yd:87:3")).
scope(r_mb_dag_chalav_hanaah, ashk_mb).
rule(r_mb_dag_chalav_no_sakana).
makor(r_mb_dag_chalav_no_sakana, mishnah_berurah("yd:87:3")).
scope(r_mb_dag_chalav_no_sakana, ashk_mb).
rule(r_mb_waiting_time).
makor(r_mb_waiting_time, mishnah_berurah("oc:494")).
scope(r_mb_waiting_time, ashk_mb).
mb_waiting_hours(6).
rule(r_mb_cheese_after_meat).
makor(r_mb_cheese_after_meat, mishnah_berurah("yd:89:2")).
scope(r_mb_cheese_after_meat, ashk_mb).
minhag_region(ashk_mb, ashkenaz_litvish).
asserts(ashk_mb, issur(achiila, M, d_oraita)) :- is_beheima_chalav_mixture(M).
asserts(ashk_mb, issur(bishul, M, d_oraita)) :- is_beheima_chalav_mixture(M).
asserts(ashk_mb, issur(hanaah, M, d_oraita)) :- is_beheima_chalav_mixture(M).
asserts(ashk_mb, issur(achiila, M, d_rabanan)) :- is_of_chalav_mixture(M).
asserts(ashk_mb, heter(bishul, M)) :- is_of_chalav_mixture(M).
asserts(ashk_mb, heter(hanaah, M)) :- is_of_chalav_mixture(M).
asserts(ashk_mb, issur(achiila, M, d_rabanan)) :- is_chaya_chalav_mixture(M).
asserts(ashk_mb, heter(bishul, M)) :- is_chaya_chalav_mixture(M).
asserts(ashk_mb, heter(hanaah, M)) :- is_chaya_chalav_mixture(M).
asserts(ashk_mb, heter(achiila, M)) :- is_dag_chalav_mixture(M).
asserts(ashk_mb, heter(bishul, M)) :- is_dag_chalav_mixture(M).
asserts(ashk_mb, heter(hanaah, M)) :- is_dag_chalav_mixture(M).
asserts(ashk_mb, no_sakana(M)) :- is_dag_chalav_mixture(M).
#show world/1.
#show accessible/2.
#show safek_policy/3.
#show minhag_region/2.
#show rule/1.
#show makor/2.
#show scope/2.
#show madrega/2.
#show asserts/2.