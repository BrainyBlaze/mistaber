%% =============================================================================
%% META-ONTOLOGY: Auto-generated from base.yaml -- DO NOT EDIT
%% Regenerate with: python -m mistaber.viz.generate_meta
%% =============================================================================

%% Domain classification
%% domain(SortName, DomainType)
domain(food, physical).
domain(vessel, physical).
domain(mixture, physical).
domain(action, physical).
domain(agent, physical).
domain(time_point, physical).
domain(location, physical).
domain(quantity, physical).
domain(issue, normative).
domain(ruling, normative).
domain(rule_id, normative).
domain(source_ref, normative).
domain(posek, normative).
domain(world, normative).
domain(policy, normative).
domain(food_category, classification).
domain(action_type, classification).
domain(issur_type, classification).
domain(temp_status, classification).
domain(kli_status, classification).
domain(context, classification).
domain(madrega_type, classification).
domain(status_type, classification).
domain(stringency_level, classification).
domain(shiur_type, classification).
domain(condition, classification).
domain(integer, classification).
domain(policy_type, classification).
domain(policy_value, classification).

%% Sort descriptions
%% sort_info(SortName, DomainType, Description)
sort_info(food, physical, "Physical food items").
sort_info(vessel, physical, "Cooking vessels (kelim)").
sort_info(mixture, physical, "Combined food substances").
sort_info(action, physical, "Physical actions performed").
sort_info(agent, physical, "Entities performing actions").
sort_info(time_point, physical, "Temporal instants").
sort_info(location, physical, "Physical places").
sort_info(quantity, physical, "Numeric measurements").
sort_info(issue, normative, "Halachic questions/scenarios").
sort_info(ruling, normative, "Halachic determinations (Reserved for Phase 2)").
sort_info(rule_id, normative, "Formal rule identifiers").
sort_info(source_ref, normative, "Citations to sources").
sort_info(posek, normative, "Halachic authorities").
sort_info(world, normative, "Possible worlds in modal logic").
sort_info(policy, normative, "Policy configurations (Reserved for Phase 2)").
sort_info(food_category, classification, "Types of food (basar, chalav, etc.)").
sort_info(action_type, classification, "Types of actions (achiila, bishul, etc.)").
sort_info(issur_type, classification, "Types of prohibitions").
sort_info(temp_status, classification, "Temperature states").
sort_info(kli_status, classification, "Vessel usage status").
sort_info(context, classification, "Situational contexts").
sort_info(madrega_type, classification, "Levels of obligation (d'oraita, etc.)").
sort_info(status_type, classification, "Normative statuses (assur, mutar, etc.)").
sort_info(stringency_level, classification, "Application levels (lechatchila, etc.)").
sort_info(shiur_type, classification, "Measurement types").
sort_info(condition, classification, "Boolean conditions (Reserved for Phase 2)").
sort_info(integer, classification, "Numeric values").
sort_info(policy_type, classification, "Policy setting categories").
sort_info(policy_value, classification, "Policy setting values").

%% Enumeration types
%% enum_type(TypeName)
enum_type(food_category).
enum_type(action_type).
enum_type(issur_type).
enum_type(temp_status).
enum_type(kli_status).
enum_type(madrega_type).
enum_type(status_type).
enum_type(stringency_level).
enum_type(shiur_type).
enum_type(context).
enum_type(policy_type).
enum_type(policy_value).

%% Enumeration values
%% enum_value(TypeName, Value)
enum_value(food_category, maakhal).
enum_value(food_category, basar).
enum_value(food_category, chalav).
enum_value(food_category, parve).
enum_value(food_category, beheima).
enum_value(food_category, chaya).
enum_value(food_category, of).
enum_value(food_category, dag).
enum_value(food_category, mashkeh).
enum_value(food_category, tavlin).
enum_value(food_category, yayin).
enum_value(food_category, dagan).
enum_value(food_category, yerek).
enum_value(food_category, peri).
enum_value(food_category, ofeh).
enum_value(action_type, achiila).
enum_value(action_type, bishul).
enum_value(action_type, hanaah).
enum_value(action_type, melicha).
enum_value(action_type, kavush).
enum_value(action_type, netila).
enum_value(issur_type, achiila).
enum_value(issur_type, hanaah).
enum_value(issur_type, bishul).
enum_value(issur_type, taarovet).
enum_value(issur_type, kli).
enum_value(temp_status, tzonen).
enum_value(temp_status, cham).
enum_value(temp_status, roteiach).
enum_value(kli_status, kli_rishon).
enum_value(kli_status, kli_sheni).
enum_value(kli_status, kli_shlishi).
enum_value(kli_status, iruy).
enum_value(madrega_type, d_oraita).
enum_value(madrega_type, d_rabanan).
enum_value(madrega_type, minhag).
enum_value(madrega_type, chumra).
enum_value(status_type, assur).
enum_value(status_type, mutar).
enum_value(status_type, chiyuv).
enum_value(status_type, reshut).
enum_value(status_type, mitzvah).
enum_value(status_type, sakanah).
enum_value(stringency_level, lechatchila).
enum_value(stringency_level, bediavad).
enum_value(shiur_type, k_zayit).
enum_value(shiur_type, k_beitza).
enum_value(shiur_type, shishim).
enum_value(shiur_type, mashehu).
enum_value(shiur_type, rov).
enum_value(shiur_type, noten_taam).
enum_value(context, ctx_normal).
enum_value(context, ctx_hefsed).
enum_value(context, ctx_shaat_hadchak).
enum_value(context, ctx_choleh).
enum_value(context, ctx_pikuach_nefesh).
enum_value(policy_type, minhag_region).
enum_value(policy_type, chumra_level).
enum_value(policy_type, safek_treatment).
enum_value(policy_type, shiur_standard).
enum_value(policy_type, bitul_threshold).
enum_value(policy_value, ashkenaz).
enum_value(policy_value, sefard).
enum_value(policy_value, teiman).
enum_value(policy_value, frankfurt).
enum_value(policy_value, chazon_ish).
enum_value(policy_value, meikil).
enum_value(policy_value, beinoni).
enum_value(policy_value, machmir).
enum_value(policy_value, lechumra).
enum_value(policy_value, lekula).
enum_value(policy_value, chazon_ish_shiurim).
enum_value(policy_value, gra_shiurim).
enum_value(policy_value, shishim).
enum_value(policy_value, shishim_lechol).
enum_value(policy_value, miyut).

%% Predicate definitions
%% predicate_def(Name, Arity, CWA, Description)
predicate_def(is_food, 1, true, "Entity is a food item").
predicate_def(is_vessel, 1, true, "Entity is a vessel").
predicate_def(is_mixture, 1, true, "Entity is a mixture").
predicate_def(is_agent, 1, true, "Entity is an agent").
predicate_def(is_location, 1, true, "Entity is a location").
predicate_def(food_cat, 2, true, "Food has category (basar, chalav, parve, etc.)").
predicate_def(food_type, 2, true, "Synonym for food_cat - used by normalizer").
predicate_def(min_beheima, 1, true, "Food derives from domesticated land animal").
predicate_def(min_chaya, 1, true, "Food derives from wild land animal").
predicate_def(min_of, 1, true, "Food derives from bird").
predicate_def(min_dag, 1, true, "Food derives from fish").
predicate_def(is_mashkeh, 1, true, "Food is a liquid").
predicate_def(is_tavlin, 1, true, "Food is a spice/seasoning").
predicate_def(context_type, 2, true, "Situational context classification").
predicate_def(makor, 2, true, "Source citation for assertion").
predicate_def(cites, 2, true, "Rule cites source").
predicate_def(issur_type, 2, true, "Food has prohibition type").
predicate_def(issur_achiila, 1, false, "Food has eating prohibition").
predicate_def(issur_hanaah, 1, false, "Food has benefit prohibition").
predicate_def(madrega, 2, true, "Prohibition level (d'oraita, d'rabanan, etc.)").
predicate_def(is_d_oraita, 1, false, "Biblical-level prohibition").
predicate_def(is_d_rabanan, 1, false, "Rabbinic-level prohibition").
predicate_def(is_minhag, 1, false, "Customary practice").
predicate_def(is_chumra, 1, false, "Stringency beyond requirement").
predicate_def(shiur_type, 2, true, "Measurement type classification").
predicate_def(has_shiur, 3, true, "Food has specific measurement amount").
predicate_def(ratio, 3, true, "Ratio of component to mixture").
predicate_def(is_kosher, 1, false, "Food is inherently kosher").
predicate_def(is_treif, 1, false, "Food is inherently non-kosher").
predicate_def(status, 2, false, "Normative status classification").
predicate_def(assur, 1, false, "Prohibited").
predicate_def(mutar, 1, false, "Permitted").
predicate_def(chiyuv, 1, false, "Obligatory").
predicate_def(reshut, 1, false, "Optional").
predicate_def(mitzvah, 1, false, "Meritorious action").
predicate_def(sakanah, 1, false, "Dangerous (medical/safety)").
predicate_def(stringency, 2, true, "Application stringency level").
predicate_def(lechatchila, 1, false, "Initially/ab initio permissible").
predicate_def(bediavad, 1, false, "Post facto permissible").
predicate_def(permitted, 1, false, "Food is permitted for consumption").
predicate_def(forbidden, 1, false, "Food is forbidden for consumption").
predicate_def(requires_bedika, 1, false, "Requires inspection").
predicate_def(requires_sheilah, 1, false, "Requires consultation with authority").
predicate_def(kli_status, 2, true, "Vessel status (rishon, sheni, shlishi)").
predicate_def(kli_rishon, 1, false, "Primary cooking vessel").
predicate_def(kli_sheni, 1, false, "Secondary vessel (poured into)").
predicate_def(kli_shlishi, 1, false, "Tertiary vessel").
predicate_def(in_vessel, 2, true, "Food is contained in vessel").
predicate_def(absorbed_in_vessel, 2, false, "Food absorbed into vessel walls").
predicate_def(temp_status, 2, true, "Temperature status classification").
predicate_def(is_tzonen, 1, false, "Cold/room temperature").
predicate_def(is_cham, 1, false, "Hot (yad soledet bo)").
predicate_def(is_roteiach, 1, false, "Boiling/actively cooking").
predicate_def(mixed_with, 3, true, "Two foods mixed to form mixture").
predicate_def(noten_taam, 2, false, "First food imparts taste to second").
predicate_def(action_type, 2, true, "Action type classification").
predicate_def(performed, 3, true, "Agent performed action on food").
predicate_def(achiila, 2, true, "Eating action").
predicate_def(bishul, 3, true, "Cooking one food with another").
predicate_def(hanaah, 2, true, "Deriving benefit").
predicate_def(before, 2, false, "Temporal ordering relation").
predicate_def(during, 2, true, "Action occurs at time").
predicate_def(at_time, 2, false, "Food state at specific time").
predicate_def(accessible, 2, false, "Modal accessibility relation").
predicate_def(actual_world, 1, true, "Designated actual world").
predicate_def(holds_in, 2, false, "Predicate holds in specific world").
predicate_def(policy_setting, 2, true, "System policy configuration").
predicate_def(follows_shitah, 1, true, "System follows opinion of posek").
predicate_def(commentator, 1, true, "Named commentator on the Shulchan Aruch").
predicate_def(interprets, 2, true, "Commentator interprets an authority's rulings").
predicate_def(interpretation, 3, false, "Commentator's interpretation of a rule").
predicate_def(effective_interpretation, 3, false, "Effective interpretation after conflict resolution").
predicate_def(interpretation_precedence, 3, true, "Precedence rank of commentator for an authority").
predicate_def(policy, 3, false, "Effective policy for world+type").
predicate_def(policy_global_type, 1, true, "Policy type that must be uniform across all worlds").
predicate_def(bitul_threshold, 1, false, "Bitul ratio threshold from shiur system").
predicate_def(ancestor, 2, false, "Transitive closure of world accessibility").
predicate_def(active_in_world, 2, false, "Rule is active (not overridden) in world").
predicate_def(overridden_in, 2, false, "Rule is overridden in world").
predicate_def(conflict, 2, false, "Diamond inheritance conflict detected").
predicate_def(has_resolution, 2, false, "Diamond conflict has priority resolution").
predicate_def(derives_in_world, 2, false, "Conclusion derived in specific world").
predicate_def(priority_winner, 2, false, "Rule wins priority resolution in world").
predicate_def(unknown, 2, false, "Explicit unknown marker for OWA attribute").
predicate_def(safek, 5, false, "Doubt about forbidden status").
predicate_def(safek_resolved, 4, false, "Safek resolved via policy or sfek sfeika").
predicate_def(sfek_sfeika, 4, false, "Double doubt from two independent reasons").
predicate_def(unresolved_safek, 4, false, "Safek not yet resolved").
predicate_def(independent_doubt_count, 5, false, "Count of independent doubt reasons").
predicate_def(madrega_of_safek, 5, false, "Normative level of a safek").
predicate_def(effective_madrega_of_safek, 5, false, "Effective normative level considering hierarchy").
predicate_def(derives, 2, false, "Derived conclusion in a world").

%% Predicate argument types
%% predicate_arg(PredicateName, ArgPosition, SortName)
predicate_arg(is_food, 1, food).
predicate_arg(is_vessel, 1, vessel).
predicate_arg(is_mixture, 1, mixture).
predicate_arg(is_agent, 1, agent).
predicate_arg(is_location, 1, location).
predicate_arg(food_cat, 1, food).
predicate_arg(food_cat, 2, food_category).
predicate_arg(food_type, 1, food).
predicate_arg(food_type, 2, food_category).
predicate_arg(min_beheima, 1, food).
predicate_arg(min_chaya, 1, food).
predicate_arg(min_of, 1, food).
predicate_arg(min_dag, 1, food).
predicate_arg(is_mashkeh, 1, food).
predicate_arg(is_tavlin, 1, food).
predicate_arg(context_type, 1, issue).
predicate_arg(context_type, 2, context).
predicate_arg(makor, 1, food).
predicate_arg(makor, 2, source_ref).
predicate_arg(cites, 1, rule_id).
predicate_arg(cites, 2, source_ref).
predicate_arg(issur_type, 1, food).
predicate_arg(issur_type, 2, issur_type).
predicate_arg(issur_achiila, 1, food).
predicate_arg(issur_hanaah, 1, food).
predicate_arg(madrega, 1, food).
predicate_arg(madrega, 2, madrega_type).
predicate_arg(is_d_oraita, 1, food).
predicate_arg(is_d_rabanan, 1, food).
predicate_arg(is_minhag, 1, food).
predicate_arg(is_chumra, 1, food).
predicate_arg(shiur_type, 1, food).
predicate_arg(shiur_type, 2, shiur_type).
predicate_arg(has_shiur, 1, food).
predicate_arg(has_shiur, 2, shiur_type).
predicate_arg(has_shiur, 3, quantity).
predicate_arg(ratio, 1, mixture).
predicate_arg(ratio, 2, food).
predicate_arg(ratio, 3, integer).
predicate_arg(is_kosher, 1, food).
predicate_arg(is_treif, 1, food).
predicate_arg(status, 1, food).
predicate_arg(status, 2, status_type).
predicate_arg(assur, 1, food).
predicate_arg(mutar, 1, food).
predicate_arg(chiyuv, 1, food).
predicate_arg(reshut, 1, food).
predicate_arg(mitzvah, 1, food).
predicate_arg(sakanah, 1, food).
predicate_arg(stringency, 1, food).
predicate_arg(stringency, 2, stringency_level).
predicate_arg(lechatchila, 1, food).
predicate_arg(bediavad, 1, food).
predicate_arg(permitted, 1, food).
predicate_arg(forbidden, 1, food).
predicate_arg(requires_bedika, 1, food).
predicate_arg(requires_sheilah, 1, issue).
predicate_arg(kli_status, 1, vessel).
predicate_arg(kli_status, 2, kli_status).
predicate_arg(kli_rishon, 1, vessel).
predicate_arg(kli_sheni, 1, vessel).
predicate_arg(kli_shlishi, 1, vessel).
predicate_arg(in_vessel, 1, food).
predicate_arg(in_vessel, 2, vessel).
predicate_arg(absorbed_in_vessel, 1, food).
predicate_arg(absorbed_in_vessel, 2, vessel).
predicate_arg(temp_status, 1, food).
predicate_arg(temp_status, 2, temp_status).
predicate_arg(is_tzonen, 1, food).
predicate_arg(is_cham, 1, food).
predicate_arg(is_roteiach, 1, food).
predicate_arg(mixed_with, 1, food).
predicate_arg(mixed_with, 2, food).
predicate_arg(mixed_with, 3, mixture).
predicate_arg(noten_taam, 1, food).
predicate_arg(noten_taam, 2, food).
predicate_arg(action_type, 1, action).
predicate_arg(action_type, 2, action_type).
predicate_arg(performed, 1, agent).
predicate_arg(performed, 2, action).
predicate_arg(performed, 3, food).
predicate_arg(achiila, 1, agent).
predicate_arg(achiila, 2, food).
predicate_arg(bishul, 1, agent).
predicate_arg(bishul, 2, food).
predicate_arg(bishul, 3, food).
predicate_arg(hanaah, 1, agent).
predicate_arg(hanaah, 2, food).
predicate_arg(before, 1, time_point).
predicate_arg(before, 2, time_point).
predicate_arg(during, 1, action).
predicate_arg(during, 2, time_point).
predicate_arg(at_time, 1, food).
predicate_arg(at_time, 2, time_point).
predicate_arg(accessible, 1, world).
predicate_arg(accessible, 2, world).
predicate_arg(actual_world, 1, world).
predicate_arg(holds_in, 1, food).
predicate_arg(holds_in, 2, world).
predicate_arg(policy_setting, 1, policy_type).
predicate_arg(policy_setting, 2, policy_value).
predicate_arg(follows_shitah, 1, posek).
predicate_arg(commentator, 1, posek).
predicate_arg(interprets, 1, posek).
predicate_arg(interprets, 2, world).
predicate_arg(interpretation, 1, posek).
predicate_arg(interpretation, 2, rule_id).
predicate_arg(interpretation, 3, food).
predicate_arg(effective_interpretation, 1, world).
predicate_arg(effective_interpretation, 2, rule_id).
predicate_arg(effective_interpretation, 3, food).
predicate_arg(interpretation_precedence, 1, world).
predicate_arg(interpretation_precedence, 2, posek).
predicate_arg(interpretation_precedence, 3, integer).
predicate_arg(policy, 1, world).
predicate_arg(policy, 2, policy_type).
predicate_arg(policy, 3, policy_value).
predicate_arg(policy_global_type, 1, policy_type).
predicate_arg(bitul_threshold, 1, integer).
predicate_arg(ancestor, 1, world).
predicate_arg(ancestor, 2, world).
predicate_arg(active_in_world, 1, rule_id).
predicate_arg(active_in_world, 2, world).
predicate_arg(overridden_in, 1, rule_id).
predicate_arg(overridden_in, 2, world).
predicate_arg(conflict, 1, world).
predicate_arg(conflict, 2, food).
predicate_arg(has_resolution, 1, world).
predicate_arg(has_resolution, 2, food).
predicate_arg(derives_in_world, 1, world).
predicate_arg(derives_in_world, 2, food).
predicate_arg(priority_winner, 1, rule_id).
predicate_arg(priority_winner, 2, world).
predicate_arg(unknown, 1, food).
predicate_arg(unknown, 2, food).
predicate_arg(safek, 1, status_type).
predicate_arg(safek, 2, world).
predicate_arg(safek, 3, action_type).
predicate_arg(safek, 4, food).
predicate_arg(safek, 5, context).
predicate_arg(safek_resolved, 1, world).
predicate_arg(safek_resolved, 2, action_type).
predicate_arg(safek_resolved, 3, food).
predicate_arg(safek_resolved, 4, context).
predicate_arg(sfek_sfeika, 1, world).
predicate_arg(sfek_sfeika, 2, action_type).
predicate_arg(sfek_sfeika, 3, food).
predicate_arg(sfek_sfeika, 4, context).
predicate_arg(unresolved_safek, 1, world).
predicate_arg(unresolved_safek, 2, action_type).
predicate_arg(unresolved_safek, 3, food).
predicate_arg(unresolved_safek, 4, context).
predicate_arg(independent_doubt_count, 1, world).
predicate_arg(independent_doubt_count, 2, action_type).
predicate_arg(independent_doubt_count, 3, food).
predicate_arg(independent_doubt_count, 4, context).
predicate_arg(independent_doubt_count, 5, integer).
predicate_arg(madrega_of_safek, 1, world).
predicate_arg(madrega_of_safek, 2, action_type).
predicate_arg(madrega_of_safek, 3, food).
predicate_arg(madrega_of_safek, 4, context).
predicate_arg(madrega_of_safek, 5, madrega_type).
predicate_arg(effective_madrega_of_safek, 1, world).
predicate_arg(effective_madrega_of_safek, 2, action_type).
predicate_arg(effective_madrega_of_safek, 3, food).
predicate_arg(effective_madrega_of_safek, 4, context).
predicate_arg(effective_madrega_of_safek, 5, madrega_type).
predicate_arg(derives, 1, world).
predicate_arg(derives, 2, food).

%% Predicate Hebrew names
%% predicate_hebrew(Name, HebrewLabel)
predicate_hebrew(is_food, "מאכל").
predicate_hebrew(is_vessel, "כלי").
predicate_hebrew(is_mixture, "תערובת").
predicate_hebrew(is_agent, "סוכן").
predicate_hebrew(is_location, "מקום").
predicate_hebrew(food_cat, "סוג_מאכל").
predicate_hebrew(food_type, "סוג_מאכל").
predicate_hebrew(min_beheima, "מן_הבהמה").
predicate_hebrew(min_chaya, "מן_החיה").
predicate_hebrew(min_of, "מן_העוף").
predicate_hebrew(min_dag, "מן_הדג").
predicate_hebrew(is_mashkeh, "משקה").
predicate_hebrew(is_tavlin, "תבלין").
predicate_hebrew(context_type, "סוג_הקשר").
predicate_hebrew(makor, "מקור").
predicate_hebrew(cites, "מצטט").
predicate_hebrew(issur_type, "סוג_איסור").
predicate_hebrew(issur_achiila, "איסור_אכילה").
predicate_hebrew(issur_hanaah, "איסור_הנאה").
predicate_hebrew(madrega, "מדרגה").
predicate_hebrew(is_d_oraita, "דאורייתא").
predicate_hebrew(is_d_rabanan, "דרבנן").
predicate_hebrew(is_minhag, "מנהג").
predicate_hebrew(is_chumra, "חומרה").
predicate_hebrew(shiur_type, "סוג_שיעור").
predicate_hebrew(has_shiur, "יש_שיעור").
predicate_hebrew(ratio, "יחס").
predicate_hebrew(is_kosher, "כשר").
predicate_hebrew(is_treif, "טריף").
predicate_hebrew(status, "סטטוס").
predicate_hebrew(assur, "אסור").
predicate_hebrew(mutar, "מותר").
predicate_hebrew(chiyuv, "חיוב").
predicate_hebrew(reshut, "רשות").
predicate_hebrew(mitzvah, "מצוה").
predicate_hebrew(sakanah, "סכנה").
predicate_hebrew(stringency, "רמת_חומרה").
predicate_hebrew(lechatchila, "לכתחילה").
predicate_hebrew(bediavad, "בדיעבד").
predicate_hebrew(permitted, "מותר_לאכול").
predicate_hebrew(forbidden, "אסור_לאכול").
predicate_hebrew(requires_bedika, "טעון_בדיקה").
predicate_hebrew(requires_sheilah, "טעון_שאלה").
predicate_hebrew(kli_status, "מעמד_כלי").
predicate_hebrew(kli_rishon, "כלי_ראשון").
predicate_hebrew(kli_sheni, "כלי_שני").
predicate_hebrew(kli_shlishi, "כלי_שלישי").
predicate_hebrew(in_vessel, "בכלי").
predicate_hebrew(absorbed_in_vessel, "נבלע_בכלי").
predicate_hebrew(temp_status, "מעמד_חום").
predicate_hebrew(is_tzonen, "צונן").
predicate_hebrew(is_cham, "חם").
predicate_hebrew(is_roteiach, "רותח").
predicate_hebrew(mixed_with, "מעורב_עם").
predicate_hebrew(noten_taam, "נותן_טעם").
predicate_hebrew(action_type, "סוג_פעולה").
predicate_hebrew(performed, "ביצע").
predicate_hebrew(achiila, "אכילה").
predicate_hebrew(bishul, "בישול").
predicate_hebrew(hanaah, "הנאה").
predicate_hebrew(before, "לפני").
predicate_hebrew(during, "במהלך").
predicate_hebrew(at_time, "בזמן").
predicate_hebrew(accessible, "נגיש").
predicate_hebrew(actual_world, "עולם_ממשי").
predicate_hebrew(holds_in, "תקף_ב").
predicate_hebrew(policy_setting, "הגדרת_מדיניות").
predicate_hebrew(follows_shitah, "לפי_שיטת").
predicate_hebrew(commentator, "פרשן").
predicate_hebrew(interprets, "מפרש").
predicate_hebrew(interpretation, "פירוש").
predicate_hebrew(effective_interpretation, "פירוש_אפקטיבי").
predicate_hebrew(interpretation_precedence, "קדימות_פירוש").
predicate_hebrew(policy, "מדיניות").
predicate_hebrew(policy_global_type, "מדיניות_גלובלית").
predicate_hebrew(bitul_threshold, "סף_ביטול").
predicate_hebrew(ancestor, "קדם").
predicate_hebrew(active_in_world, "פעיל_בעולם").
predicate_hebrew(overridden_in, "נדחה_ב").
predicate_hebrew(conflict, "סתירה").
predicate_hebrew(has_resolution, "יש_פתרון").
predicate_hebrew(derives_in_world, "נגזר_בעולם").
predicate_hebrew(priority_winner, "מנצח_עדיפות").
predicate_hebrew(unknown, "לא_ידוע").
predicate_hebrew(safek, "ספק").
predicate_hebrew(safek_resolved, "ספק_נפתר").
predicate_hebrew(sfek_sfeika, "ספק_ספיקא").
predicate_hebrew(unresolved_safek, "ספק_לא_נפתר").
predicate_hebrew(independent_doubt_count, "מניית_ספקות").
predicate_hebrew(madrega_of_safek, "מדרגת_ספק").
predicate_hebrew(effective_madrega_of_safek, "מדרגה_אפקטיבית").
predicate_hebrew(derives, "נגזר").

%% Mandatory predicates -- must have values for completeness
%% predicate_mandatory(Name)
predicate_mandatory(makor).
predicate_mandatory(cites).
predicate_mandatory(actual_world).
predicate_mandatory(policy_setting).

%% Derived predicates -- computed by rules, not asserted
%% predicate_derived(Name)
predicate_derived(status).
predicate_derived(permitted).
predicate_derived(forbidden).
predicate_derived(requires_bedika).
predicate_derived(requires_sheilah).

%% Predicate encoding notes -- queryable rationale
%% predicate_encoding_note(Name, Note)
predicate_encoding_note(is_food, "Closed world - only explicitly declared foods exist").
predicate_encoding_note(food_cat, "Core taxonomic classification").
predicate_encoding_note(food_type, "Alias for food_cat, target of surface syntax expansion").
predicate_encoding_note(context_type, "Use context_type(I, ctx_normal), context_type(I, ctx_hefsed), etc.").
predicate_encoding_note(makor, "Every factual claim requires source attribution").
predicate_encoding_note(madrega, "Every issur must have a madrega").
predicate_encoding_note(shiur_type, "Use shiur_type(F, k_zayit), shiur_type(F, k_beitza), etc.").
predicate_encoding_note(is_kosher, "Open world - absence doesn't imply non-kosher").
predicate_encoding_note(status, "Derived from other predicates").
predicate_encoding_note(permitted, "Derived from absence of issur and other conditions").
predicate_encoding_note(accessible, "For deontic and counterfactual reasoning").
predicate_encoding_note(policy_setting, "Must be specified for each policy_type").
predicate_encoding_note(interpretation, "Third arg is compound term (action type)").
predicate_encoding_note(effective_interpretation, "Third arg is compound term").
predicate_encoding_note(policy, "Derived only - never assert directly").
predicate_encoding_note(conflict, "Second arg is topic compound term").
predicate_encoding_note(has_resolution, "Second arg is topic compound term").
predicate_encoding_note(derives_in_world, "Second arg is conclusion compound term").
predicate_encoding_note(unknown, "First arg is attribute name, second is entity").
predicate_encoding_note(derives, "Second arg is compound term (conclusion)").

%% Ordering definitions
%% ordering_def(SortName, OrderingLabel)
ordering_def(madrega_type, "madrega_type_order").
ordering_def(stringency_level, "stringency_level_order").

%% World metadata

%% Interpretation metadata
%% interpretation_source(Commentator, RuleId, SourceFile)
interpretation_source(shach, r_bb_dag_sakana, "/home/dev/projects/mistaber/.worktrees/dsl-first-architecture/mistaber/dsl/interpretations/shach.hll").
interpretation_source(shach, r_bitul_shishim, "/home/dev/projects/mistaber/.worktrees/dsl-first-architecture/mistaber/dsl/interpretations/shach.hll").
interpretation_source(taz, r_bb_dag_sakana, "/home/dev/projects/mistaber/.worktrees/dsl-first-architecture/mistaber/dsl/interpretations/taz.hll").
interpretation_source(taz, r_bitul_shishim, "/home/dev/projects/mistaber/.worktrees/dsl-first-architecture/mistaber/dsl/interpretations/taz.hll").

%% Constraint definitions (manual -- see ontology/schema/)
%% constraint_def/3 facts should be added to ontology/schema/constraints.lp

%% Visualization hints
%% viz_hint(ElementName, ElementType, Property, Value)
viz_hint(food, sort, color, "#aaccff").
viz_hint(vessel, sort, color, "#aaccff").
viz_hint(mixture, sort, color, "#aaccff").
viz_hint(action, sort, color, "#aaccff").
viz_hint(agent, sort, color, "#aaccff").
viz_hint(time_point, sort, color, "#aaccff").
viz_hint(location, sort, color, "#aaccff").
viz_hint(quantity, sort, color, "#aaccff").
viz_hint(issue, sort, color, "#c4e0a5").
viz_hint(ruling, sort, color, "#c4e0a5").
viz_hint(rule_id, sort, color, "#c4e0a5").
viz_hint(source_ref, sort, color, "#c4e0a5").
viz_hint(posek, sort, color, "#c4e0a5").
viz_hint(world, sort, color, "#c4e0a5").
viz_hint(policy, sort, color, "#c4e0a5").
viz_hint(food_category, sort, color, "#ffc").
viz_hint(action_type, sort, color, "#ffc").
viz_hint(issur_type, sort, color, "#ffc").
viz_hint(temp_status, sort, color, "#ffc").
viz_hint(kli_status, sort, color, "#ffc").
viz_hint(context, sort, color, "#ffc").
viz_hint(madrega_type, sort, color, "#ffc").
viz_hint(status_type, sort, color, "#ffc").
viz_hint(stringency_level, sort, color, "#ffc").
viz_hint(shiur_type, sort, color, "#ffc").
viz_hint(condition, sort, color, "#ffc").
viz_hint(integer, sort, color, "#ffc").
viz_hint(policy_type, sort, color, "#ffc").
viz_hint(policy_value, sort, color, "#ffc").