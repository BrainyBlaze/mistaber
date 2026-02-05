%% =============================================================================
%% META-ONTOLOGY: Auto-generated from base.yaml — DO NOT EDIT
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

%% Enumeration types
%% enum_type(TypeName)
enum_type(action_type).
enum_type(issur_type).
enum_type(food_category).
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
predicate_def(is_kosher, 1, false, "Food is inherently kosher").
predicate_def(is_treif, 1, false, "Food is inherently non-kosher").
predicate_def(issur_type, 2, true, "Food has prohibition type").
predicate_def(issur_achiila, 1, false, "Food has eating prohibition").
predicate_def(issur_hanaah, 1, false, "Food has benefit prohibition").
predicate_def(madrega, 2, true, "Prohibition level (d'oraita, d'rabanan, etc.)").
predicate_def(is_d_oraita, 1, false, "Biblical-level prohibition").
predicate_def(is_d_rabanan, 1, false, "Rabbinic-level prohibition").
predicate_def(is_minhag, 1, false, "Customary practice").
predicate_def(is_chumra, 1, false, "Stringency beyond requirement").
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
predicate_def(context_type, 2, true, "Situational context classification").
predicate_def(before, 2, false, "Temporal ordering relation").
predicate_def(during, 2, true, "Action occurs at time").
predicate_def(at_time, 2, false, "Food state at specific time").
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
predicate_def(shiur_type, 2, true, "Measurement type classification").
predicate_def(has_shiur, 3, true, "Food has specific measurement amount").
predicate_def(ratio, 3, true, "Ratio of component to mixture").
predicate_def(noten_taam, 2, false, "First food imparts taste to second").
predicate_def(action_type, 2, true, "Action type classification").
predicate_def(performed, 3, true, "Agent performed action on food").
predicate_def(achiila, 2, true, "Eating action").
predicate_def(bishul, 3, true, "Cooking one food with another").
predicate_def(hanaah, 2, true, "Deriving benefit").
predicate_def(mixed_with, 3, true, "Two foods mixed to form mixture").
predicate_def(accessible, 2, false, "Modal accessibility relation").
predicate_def(actual_world, 1, true, "Designated actual world").
predicate_def(holds_in, 2, false, "Predicate holds in specific world").
predicate_def(policy_setting, 2, true, "System policy configuration").
predicate_def(follows_shitah, 1, true, "System follows opinion of posek").
predicate_def(makor, 2, true, "Source citation for assertion").
predicate_def(cites, 2, true, "Rule cites source").
predicate_def(permitted, 1, false, "Food is permitted for consumption").
predicate_def(forbidden, 1, false, "Food is forbidden for consumption").
predicate_def(requires_bedika, 1, false, "Requires inspection").
predicate_def(requires_sheilah, 1, false, "Requires consultation with authority").
predicate_def(safek, 1, false, "Doubtful status").
predicate_def(safek_d_oraita, 1, false, "Biblical doubt (stringent)").
predicate_def(safek_d_rabanan, 1, false, "Rabbinic doubt (lenient)").
predicate_def(sfek_sfeika, 1, false, "Double doubt (compound uncertainty)").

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
predicate_arg(is_kosher, 1, food).
predicate_arg(is_treif, 1, food).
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
predicate_arg(context_type, 1, issue).
predicate_arg(context_type, 2, context).
predicate_arg(before, 1, time_point).
predicate_arg(before, 2, time_point).
predicate_arg(during, 1, action).
predicate_arg(during, 2, time_point).
predicate_arg(at_time, 1, food).
predicate_arg(at_time, 2, time_point).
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
predicate_arg(shiur_type, 1, food).
predicate_arg(shiur_type, 2, shiur_type).
predicate_arg(has_shiur, 1, food).
predicate_arg(has_shiur, 2, shiur_type).
predicate_arg(has_shiur, 3, quantity).
predicate_arg(ratio, 1, mixture).
predicate_arg(ratio, 2, food).
predicate_arg(ratio, 3, integer).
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
predicate_arg(mixed_with, 1, food).
predicate_arg(mixed_with, 2, food).
predicate_arg(mixed_with, 3, mixture).
predicate_arg(accessible, 1, world).
predicate_arg(accessible, 2, world).
predicate_arg(actual_world, 1, world).
predicate_arg(holds_in, 1, food).
predicate_arg(holds_in, 2, world).
predicate_arg(policy_setting, 1, policy_type).
predicate_arg(policy_setting, 2, policy_value).
predicate_arg(follows_shitah, 1, posek).
predicate_arg(makor, 1, food).
predicate_arg(makor, 2, source_ref).
predicate_arg(cites, 1, rule_id).
predicate_arg(cites, 2, source_ref).
predicate_arg(permitted, 1, food).
predicate_arg(forbidden, 1, food).
predicate_arg(requires_bedika, 1, food).
predicate_arg(requires_sheilah, 1, issue).
predicate_arg(safek, 1, food).
predicate_arg(safek_d_oraita, 1, food).
predicate_arg(safek_d_rabanan, 1, food).
predicate_arg(sfek_sfeika, 1, food).

%% Ordering definitions
%% ordering_def(SortName, OrderingLabel)
ordering_def(madrega_type, "madrega_type_order").
ordering_def(stringency_level, "stringency_level_order").

%% Constraint definitions (manual — see ontology/schema/)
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