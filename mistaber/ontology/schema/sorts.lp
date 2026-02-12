food_category(maakhal).
food_category(basar).
food_category(chalav).
food_category(parve).
food_category(beheima).
food_category(chaya).
food_category(of).
food_category(dag).
food_category(mashkeh).
food_category(tavlin).
subcategory(basar, maakhal).
subcategory(chalav, maakhal).
subcategory(parve, maakhal).
subcategory(beheima, basar).
subcategory(chaya, basar).
subcategory(of, basar).
subcategory(dag, basar).
action_type(achiila).
action_type(bishul).
action_type(hanaah).
issur_type(achiila).
issur_type(hanaah).
issur_type(bishul).
issur_type(taarovet).
issur_type(kli).
temp_status(tzonen).
temp_status(cham).
temp_status(roteiach).
kli_status(kli_rishon).
kli_status(kli_sheni).
kli_status(kli_shlishi).
madrega_type(d_oraita).
madrega_type(d_rabanan).
madrega_type(minhag).
madrega_type(chumra).
stronger(d_oraita, d_rabanan).
stronger(d_rabanan, minhag).
stronger(minhag, chumra).
status(assur).
status(mutar).
status(chiyuv).
status(reshut).
status(mitzvah).
status(sakanah).
stringency_level(lechatchila).
stringency_level(bediavad).
shiur_type(k_zayit).
shiur_type(k_beitza).
shiur_type(shishim).
shiur_type(noten_taam).
context_type(ctx_normal).
context_type(ctx_hefsed).
context_type(ctx_shaat_hadchak).
policy_type(safek_issur).
policy_type(shiur_system).
policy_type(minhag_region).
policy_type(shaat_hadchak).
policy_type(hefsed_merubeh).
policy_value(safek_issur, strict).
policy_value(safek_issur, lenient).
policy_value(shiur_system, chazon_ish).
policy_value(shiur_system, rav_chaim_naeh).
policy_value(minhag_region, ashkenaz).
policy_value(minhag_region, sepharad).
policy_value(minhag_region, teiman).
policy_value(shaat_hadchak, applies).
policy_value(shaat_hadchak, not_applies).
policy_value(hefsed_merubeh, applies).
policy_value(hefsed_merubeh, not_applies).
subcategory_of(X, Y) :- subcategory(X, Y).
subcategory_of(X, Z) :- subcategory(X, Y), subcategory_of(Y, Z).