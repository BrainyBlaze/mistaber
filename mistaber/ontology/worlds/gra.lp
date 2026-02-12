% World definition: gra
world(gra).
accessible(gra, base).

endorses(gra, issur(achiila, M, d_oraita)) :- is_beheima_chalav_mixture(M).
% Endorsement note: Biur HaGra YD 87:1 cites Chullin 104b-115a directly
endorses(gra, issur(bishul, M, d_oraita)) :- is_beheima_chalav_mixture(M).
% Endorsement note: Biur HaGra YD 87:1 independent derivation from Torah sources
endorses(gra, issur(hanaah, M, d_oraita)) :- is_beheima_chalav_mixture(M).
% Endorsement note: Biur HaGra YD 87:1 independent derivation from Devarim 14:21
endorses(gra, issur(achiila, M, d_rabanan)) :- is_of_chalav_mixture(M).
% Endorsement note: Biur HaGra YD 87:3 affirms d'rabanan status from Chullin 104a

rule(r_gra_bb_of_bishul_mutar).
makor(r_gra_bb_of_bishul_mutar, biur_hagra("yd:87:3")).
scope(r_gra_bb_of_bishul_mutar, gra).
rule(r_gra_bb_of_hanaah_mutar).
makor(r_gra_bb_of_hanaah_mutar, biur_hagra("yd:87:3")).
scope(r_gra_bb_of_hanaah_mutar, gra).
rule(r_gra_bb_chaya_achiila).
makor(r_gra_bb_chaya_achiila, biur_hagra("yd:87:3")).
madrega(r_gra_bb_chaya_achiila, d_rabanan).
scope(r_gra_bb_chaya_achiila, gra).
rule(r_gra_bb_chaya_bishul_mutar).
makor(r_gra_bb_chaya_bishul_mutar, biur_hagra("yd:87:3")).
scope(r_gra_bb_chaya_bishul_mutar, gra).
rule(r_gra_bb_chaya_hanaah_mutar).
makor(r_gra_bb_chaya_hanaah_mutar, biur_hagra("yd:87:3")).
scope(r_gra_bb_chaya_hanaah_mutar, gra).
rule(r_gra_dag_chalav_achiila).
makor(r_gra_dag_chalav_achiila, biur_hagra("yd:87:3")).
scope(r_gra_dag_chalav_achiila, gra).
rule(r_gra_dag_chalav_bishul).
makor(r_gra_dag_chalav_bishul, biur_hagra("yd:87:3")).
scope(r_gra_dag_chalav_bishul, gra).
rule(r_gra_dag_chalav_hanaah).
makor(r_gra_dag_chalav_hanaah, biur_hagra("yd:87:3")).
scope(r_gra_dag_chalav_hanaah, gra).
rule(r_gra_dag_chalav_no_sakana).
makor(r_gra_dag_chalav_no_sakana, biur_hagra("yd:87:3")).
scope(r_gra_dag_chalav_no_sakana, gra).
safek_policy(gra, d_oraita, l_chumra).
safek_policy(gra, d_rabanan, l_chumra).
minhag_region(gra, ashkenaz_litvish).
asserts(gra, heter(bishul, M)) :- is_of_chalav_mixture(M).
asserts(gra, heter(hanaah, M)) :- is_of_chalav_mixture(M).
asserts(gra, issur(achiila, M, d_rabanan)) :- is_chaya_chalav_mixture(M).
asserts(gra, heter(bishul, M)) :- is_chaya_chalav_mixture(M).
asserts(gra, heter(hanaah, M)) :- is_chaya_chalav_mixture(M).
asserts(gra, heter(achiila, M)) :- is_dag_chalav_mixture(M).
asserts(gra, heter(bishul, M)) :- is_dag_chalav_mixture(M).
asserts(gra, heter(hanaah, M)) :- is_dag_chalav_mixture(M).
asserts(gra, no_sakana(M)) :- is_dag_chalav_mixture(M).
#show world/1.
#show accessible/2.
#show asserts/2.
#show endorses/2.
#show safek_policy/3.
#show minhag_region/2.