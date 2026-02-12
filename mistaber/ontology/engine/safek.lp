unknown(food_type, F) :- food(F), not known_food_type(F).
unknown(contains, M) :- mixture(M), not known_contains(M).
known_contains(M) :- contains(M, _).
unknown(temperature, F) :- food(F), not known_temperature(F).
known_temperature(F) :- temperature(F, _).
unknown(volume, F) :- food(F), not known_volume(F).
known_volume(F) :- volume(F, _).
unknown(source, F) :- food(F), not known_source(F).
known_source(F) :- source(F, _).
unknown(status_time, F) :- food(F), not known_status_time(F).
known_status_time(F) :- status_time(F, _).
safek(forbidden, W, Act, F, Ctx) :- world(W), food(F), unknown(food_type, F), potentially_forbidden(W, Act, F, Ctx).
safek(forbidden, W, Act, M, Ctx) :- world(W), mixture(M), contains(M, F), unknown(food_type, F), potentially_forbidden_mixture(W, Act, M, Ctx).
safek(forbidden, W, Act, F, Ctx) :- world(W), food(F), unknown(temperature, F), potentially_forbidden_temperature(W, Act, F, Ctx).
safek(forbidden, W, Act, M, Ctx) :- world(W), mixture(M), unknown(contains, M), potentially_forbidden_mixture(W, Act, M, Ctx).
safek(forbidden, W, Act, M, Ctx) :- world(W), mixture(M), contains(M, F), unknown(food_type, F), potentially_forbidden(W, Act, M, Ctx).
safek(forbidden, W, Act, F, Ctx) :- world(W), unknown(Attr, F), potentially_forbidden_unknown(W, Act, F, Ctx, Attr).
safek_resolved(W, Act, F, Ctx) :- safek(forbidden, W, Act, F, Ctx), policy(W, safek_issur, lenient), madrega_of_safek(W, Act, F, Ctx, d_rabanan).
derives(W, forbidden(Act, F, Ctx)) :- safek(forbidden, W, Act, F, Ctx), policy(W, safek_issur, strict), madrega_of_safek(W, Act, F, Ctx, d_oraita).
madrega_of_safek(W, Act, F, Ctx, d_rabanan) :- safek(forbidden, W, Act, F, Ctx), not explicit_madrega_of_safek(W, Act, F, Ctx).
explicit_madrega_of_safek(W, Act, F, Ctx) :- madrega_of_safek(W, Act, F, Ctx, d_oraita).
sfek_sfeika(W, Act, F, Ctx) :- safek(forbidden, W, Act, F, Ctx), independent_doubt_count(W, Act, F, Ctx, N), N >= 2.
independent_doubt_count(W, Act, F, Ctx, N) :- world(W), safek(forbidden, W, Act, F, Ctx), N = #count{Reason : doubt_reason(W, Act, F, Ctx, Reason)}.
safek_resolved(W, Act, F, Ctx) :- sfek_sfeika(W, Act, F, Ctx), not sfek_sfeika_strict(W).
safek_is_resolved(W, Act, F, Ctx) :- safek_resolved(W, Act, F, Ctx).
safek_is_resolved(W, Act, F, Ctx) :- safek(forbidden, W, Act, F, Ctx), external_safek_resolution(W, Act, F, Ctx, _).
unresolved_safek(W, Act, F, Ctx) :- safek(forbidden, W, Act, F, Ctx), not safek_is_resolved(W, Act, F, Ctx).
safek_stronger(W, Act, F, Ctx, d_oraita, d_rabanan) :- safek(forbidden, W, Act, F, Ctx), madrega_of_safek(W, Act, F, Ctx, d_oraita).
effective_madrega_of_safek(W, Act, F, Ctx, d_oraita) :- safek(forbidden, W, Act, F, Ctx), madrega_of_safek(W, Act, F, Ctx, d_oraita).
effective_madrega_of_safek(W, Act, F, Ctx, d_rabanan) :- safek(forbidden, W, Act, F, Ctx), madrega_of_safek(W, Act, F, Ctx, d_rabanan), not madrega_of_safek(W, Act, F, Ctx, d_oraita).
safek(forbidden, W, Act, F_derived, Ctx) :- safek(forbidden, W, Act, F_source, Ctx), derives_from_safek(W, Act, F_derived, Ctx, F_source).
:- derives(W, permitted(Act, F, Ctx)), safek(forbidden, W, Act, F, Ctx), not safek_resolved(W, Act, F, Ctx).
#show unknown/2.
#show safek/5.
#show safek_resolved/4.
#show sfek_sfeika/4.
#show derives/2.
#show unresolved_safek/4.
#show effective_madrega_of_safek/5.
#show independent_doubt_count/5.
#show madrega_of_safek/5.