rule(r_yd89_1_mechaber_wait_6).
makor(r_yd89_1_mechaber_wait_6, sa("yd:89:1")).
makor(r_yd89_1_mechaber_wait_6, rambam("ma:9:28")).
makor(r_yd89_1_mechaber_wait_6, gemara("chullin:105a")).
madrega(r_yd89_1_mechaber_wait_6, d_rabanan).
scope(r_yd89_1_mechaber_wait_6, mechaber).
waiting_hours(mechaber, 6).
uses_waiting_mode(mechaber, time_based).
rule(r_yd89_1_mechaber_issur_before_wait).
makor(r_yd89_1_mechaber_issur_before_wait, sa("yd:89:1")).
madrega(r_yd89_1_mechaber_issur_before_wait, d_rabanan).
scope(r_yd89_1_mechaber_issur_before_wait, mechaber).
rule(r_yd89_1_all_meat_types).
makor(r_yd89_1_all_meat_types, sa("yd:89:1")).
scope(r_yd89_1_all_meat_types, base).
meat_type_requires_waiting(beheima).
meat_type_requires_waiting(chaya).
meat_type_requires_waiting(of).
rule(r_yd89_1_teeth_removal).
makor(r_yd89_1_teeth_removal, sa("yd:89:1")).
makor(r_yd89_1_teeth_removal, shach("yd:89:3")).
makor(r_yd89_1_teeth_removal, ran("chullin:105a")).
madrega(r_yd89_1_teeth_removal, d_rabanan).
scope(r_yd89_1_teeth_removal, base).
rule(r_yd89_1_no_restart_shach).
makor(r_yd89_1_no_restart_shach, shach("yd:89:3")).
makor(r_yd89_1_no_restart_shach, ran("chullin:105a")).
scope(r_yd89_1_no_restart_shach, base).
rule(r_yd89_1_chewing_wait).
makor(r_yd89_1_chewing_wait, sa("yd:89:1")).
makor(r_yd89_1_chewing_wait, tur("yd:89:1")).
makor(r_yd89_1_chewing_wait, rambam("ma:9:28")).
madrega(r_yd89_1_chewing_wait, d_rabanan).
scope(r_yd89_1_chewing_wait, base).
rule(r_yd89_1_rema_yesh_omrim_lenient).
makor(r_yd89_1_rema_yesh_omrim_lenient, rema("yd:89:1")).
makor(r_yd89_1_rema_yesh_omrim_lenient, tosafot("chullin:105a")).
makor(r_yd89_1_rema_yesh_omrim_lenient, mordechai("chullin:105a")).
madrega(r_yd89_1_rema_yesh_omrim_lenient, d_rabanan).
scope(r_yd89_1_rema_yesh_omrim_lenient, rema).
opinion_status(r_yd89_1_rema_yesh_omrim_lenient, minority).
rule(r_yd89_1_rema_minhag_1hr).
makor(r_yd89_1_rema_minhag_1hr, rema("yd:89:1")).
madrega(r_yd89_1_rema_minhag_1hr, minhag).
scope(r_yd89_1_rema_minhag_1hr, rema).
opinion_status(r_yd89_1_rema_minhag_1hr, historical_minhag).
rule(r_yd89_1_rema_nachon_6hr).
makor(r_yd89_1_rema_nachon_6hr, rema("yd:89:1")).
makor(r_yd89_1_rema_nachon_6hr, shach("yd:89:8")).
makor(r_yd89_1_rema_nachon_6hr, maharshal("yd:89")).
madrega(r_yd89_1_rema_nachon_6hr, d_rabanan).
scope(r_yd89_1_rema_nachon_6hr, rema).
opinion_status(r_yd89_1_rema_nachon_6hr, recommended).
waiting_hours(rema, 6).
uses_waiting_mode(rema, time_based).
rule(r_yd89_1_rema_issur_before_wait).
makor(r_yd89_1_rema_issur_before_wait, rema("yd:89:1")).
madrega(r_yd89_1_rema_issur_before_wait, d_rabanan).
scope(r_yd89_1_rema_issur_before_wait, rema).
rule(r_yd89_1_rema_teeth_rinse).
makor(r_yd89_1_rema_teeth_rinse, rema("yd:89:1")).
makor(r_yd89_1_rema_teeth_rinse, ran("chullin:105a")).
scope(r_yd89_1_rema_teeth_rinse, rema).
requires_hadacha_after_removal(rema).
rule(r_yd89_1_rema_birkat_requirement).
makor(r_yd89_1_rema_birkat_requirement, rema("yd:89:1")).
makor(r_yd89_1_rema_birkat_requirement, shach("yd:89:6")).
scope(r_yd89_1_rema_birkat_requirement, rema).
machloket(yd_89_1_waiting_time, mechaber, rema, waiting_hours).
machloket_internal_option(rema, yd_89_1_waiting_time, yesh_omrim_immediate).
machloket_internal_option(rema, yd_89_1_waiting_time, minhag_1hr).
machloket_internal_option(rema, yd_89_1_waiting_time, nachon_6hr).
rationale(r_yd89_1_mechaber_wait_6, shuman).
rationale_source(shuman, tur("yd:89:1")).
rationale_implication(shuman, chewing_no_wait).
rationale(r_yd89_1_mechaber_wait_6, basar_bein_shinayim).
rationale_source(basar_bein_shinayim, rambam("ma:9:28")).
rationale_implication(basar_bein_shinayim, chewing_must_wait).
practical_ruling_follows(r_yd89_1_chewing_wait, both_rationales).
derivation_step(r_yd89_1_mechaber_wait_6, 1, gemara("chullin:105a")).
derivation_step(r_yd89_1_mechaber_wait_6, 2, rambam("ma:9:28")).
derivation_step(r_yd89_1_mechaber_wait_6, 3, tur("yd:89:1")).
derivation_step(r_yd89_1_mechaber_wait_6, 4, sa("yd:89:1")).
commentary_support(r_yd89_1_mechaber_wait_6, taz("yd:89:1")).
commentary_support(r_yd89_1_mechaber_wait_6, shach("yd:89:1-8")).
asserts(mechaber, may_eat_dairy(P, T)) :- base_may_eat_dairy(mechaber, P, T).
asserts(mechaber, issur(achiila_dairy, P, d_rabanan)) :- person(P), time_point(T), ate_meat(P, T_meat), T > T_meat, not waiting_period_satisfied(mechaber, P, T).
asserts(rema, may_eat_dairy(P, T)) :- base_may_eat_dairy(rema, P, T).
asserts(rema, issur(achiila_dairy, P, d_rabanan)) :- person(P), time_point(T), ate_meat(P, T_meat), T > T_meat, not waiting_period_satisfied(rema, P, T).
rema_teeth_resolved(P, T) :- person(P), time_point(T), not has_meat_between_teeth(P, T).
rema_teeth_resolved(P, T) :- person(P), time_point(T), removed_meat_from_teeth(P, T_remove), T_remove <= T, requires_hadacha_after_removal(rema), hadacha(P, T_hadacha), T_hadacha >= T_remove, T_hadacha <= T.
override(rema, meat_teeth_issue_resolved(P, T), rema_teeth_resolved(P, T)) :- person(P), time_point(T).
#show rule/1.
#show makor/2.
#show madrega/2.
#show scope/2.
#show waiting_hours/2.
#show uses_waiting_mode/2.
#show asserts/2.
#show machloket/4.
#show machloket_internal_option/3.
#show rationale/2.
#show derivation_step/3.
#show opinion_status/2.