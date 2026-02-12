% World definition: mechaber
world(mechaber).
accessible(mechaber, base).


rule(r_bb_beheima_achiila).
makor(r_bb_beheima_achiila, sa("yd:87:1")).
madrega(r_bb_beheima_achiila, d_oraita).
scope(r_bb_beheima_achiila, mechaber).
rule(r_bb_beheima_bishul).
makor(r_bb_beheima_bishul, sa("yd:87:1")).
madrega(r_bb_beheima_bishul, d_oraita).
scope(r_bb_beheima_bishul, mechaber).
rule(r_bb_beheima_hanaah).
makor(r_bb_beheima_hanaah, sa("yd:87:1")).
madrega(r_bb_beheima_hanaah, d_oraita).
scope(r_bb_beheima_hanaah, mechaber).
rule(r_bb_of_achiila).
makor(r_bb_of_achiila, sa("yd:87:3")).
madrega(r_bb_of_achiila, d_rabanan).
scope(r_bb_of_achiila, mechaber).
rule(r_bb_of_bishul_mutar).
makor(r_bb_of_bishul_mutar, sa("yd:87:3")).
scope(r_bb_of_bishul_mutar, mechaber).
rule(r_bb_of_hanaah_mutar).
makor(r_bb_of_hanaah_mutar, sa("yd:87:3")).
scope(r_bb_of_hanaah_mutar, mechaber).
rule(r_bb_chaya_achiila).
makor(r_bb_chaya_achiila, sa("yd:87:3")).
madrega(r_bb_chaya_achiila, d_rabanan).
scope(r_bb_chaya_achiila, mechaber).
rule(r_bb_chaya_bishul_mutar).
makor(r_bb_chaya_bishul_mutar, sa("yd:87:3")).
scope(r_bb_chaya_bishul_mutar, mechaber).
rule(r_bb_chaya_hanaah_mutar).
makor(r_bb_chaya_hanaah_mutar, sa("yd:87:3")).
scope(r_bb_chaya_hanaah_mutar, mechaber).
rule(r_bb_dag_sakana).
makor(r_bb_dag_sakana, sa("yd:87:3")).
makor(r_bb_dag_sakana, beit_yosef("yd:87")).
scope(r_bb_dag_sakana, mechaber).
asserts(mechaber, issur(achiila, M, d_oraita)) :- is_beheima_chalav_mixture(M).
asserts(mechaber, issur(bishul, M, d_oraita)) :- is_beheima_chalav_mixture(M).
asserts(mechaber, issur(hanaah, M, d_oraita)) :- is_beheima_chalav_mixture(M).
asserts(mechaber, issur(achiila, M, d_rabanan)) :- is_of_chalav_mixture(M).
asserts(mechaber, heter(bishul, M)) :- is_of_chalav_mixture(M).
asserts(mechaber, heter(hanaah, M)) :- is_of_chalav_mixture(M).
asserts(mechaber, issur(achiila, M, d_rabanan)) :- is_chaya_chalav_mixture(M).
asserts(mechaber, heter(bishul, M)) :- is_chaya_chalav_mixture(M).
asserts(mechaber, heter(hanaah, M)) :- is_chaya_chalav_mixture(M).
asserts(mechaber, sakana(M)) :- is_dag_chalav_mixture(M).
asserts(mechaber, issur(achiila, M, sakana)) :- is_dag_chalav_mixture(M).
requires_shishim_bitul(M) :- is_beheima_chalav_mixture(M).
#show world/1.
#show accessible/2.
#show asserts/2.
#show holds/2.
#show rule/1.
#show makor/2.
#show madrega/2.