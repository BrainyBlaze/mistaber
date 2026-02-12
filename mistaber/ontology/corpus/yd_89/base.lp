waiting_mode(time_based).
waiting_mode(meal_based).
makor_type(gemara).
makor_type(rambam).
makor_type(tur).
makor_type(sa).
makor_type(rema).
makor_type(taz).
makor_type(shach).
makor_type(ran).
makor_type(tosafot).
makor_type(mordechai).
hours_since_meat(P, T_now, Hours) :- person(P), time_point(T_now), ate_meat(P, T_meat), Hours = T_now - T_meat, Hours >= 0.
most_recent_meat_time(P, T_meat) :- person(P), ate_meat(P, T_meat), not exists_later_meat(P, T_meat).
exists_later_meat(P, T) :- ate_meat(P, T), ate_meat(P, T2), T2 > T.
meal_concluded_by_bracha(P, T) :- person(P), birkat_hamazon(P, T).
meal_concluded_by_bracha(P, T) :- person(P), bracha_acharona(P, T).
kinuach_v_hadacha_performed(P, T) :- person(P), kinuach(P, T_k), hadacha(P, T_h), time_point(T), T = #max{T_k : kinuach(P, T_k); T_h : hadacha(P, T_h)}.
has_meat_between_teeth(P, T) :- person(P), time_point(T), meat_between_teeth(P, T_found), T >= T_found, not meat_removed_after(P, T_found, T).
meat_removed_after(P, T_found, T) :- person(P), time_point(T), meat_between_teeth(P, T_found), removed_meat_from_teeth(P, T_remove), T_remove > T_found, T_remove <= T.
time_waiting_satisfied(W, P, T) :- world(W), uses_waiting_mode(W, time_based), waiting_hours(W, Required), person(P), time_point(T), most_recent_meat_time(P, T_meat), T - T_meat >= Required.
meal_waiting_satisfied(W, P, T) :- world(W), uses_waiting_mode(W, meal_based), person(P), time_point(T), most_recent_meat_time(P, T_meat), meal_concluded_by_bracha(P, T_bracha), T_bracha > T_meat, T_bracha <= T, kinuach_v_hadacha_performed(P, T_kh), T_kh > T_meat, T_kh <= T.
waiting_period_satisfied(W, P, T) :- time_waiting_satisfied(W, P, T).
waiting_period_satisfied(W, P, T) :- meal_waiting_satisfied(W, P, T).
meat_teeth_issue_resolved(P, T) :- person(P), time_point(T), not has_meat_between_teeth(P, T).
meat_teeth_issue_resolved(P, T) :- person(P), time_point(T), has_meat_between_teeth(P, T), removed_meat_from_teeth(P, T_remove), T_remove <= T.
base_may_eat_dairy(W, P, T) :- world(W), person(P), time_point(T), waiting_period_satisfied(W, P, T), meat_teeth_issue_resolved(P, T).
chewing_requires_waiting(P, T) :- person(P), chewed_meat_only(P, T).
ate_meat(P, T) :- chewed_meat_only(P, T).
#show ate_meat/2.
#show ate_dairy/2.
#show waiting_hours/2.
#show waiting_period_satisfied/3.
#show meat_teeth_issue_resolved/2.
#show base_may_eat_dairy/3.
#show hours_since_meat/3.
#show meal_concluded_by_bracha/2.
#show kinuach_v_hadacha_performed/2.