% mistaber/ontology/schema/disjointness.lp
% Disjointness axioms for HSRS ontology

% Food classification is mutually exclusive at top level
:- food_type(F, basar), food_type(F, chalav).
:- food_type(F, basar), food_type(F, parve).
:- food_type(F, chalav), food_type(F, parve).

% Subcategories are mutually exclusive within meat
:- food_type(F, beheima), food_type(F, chaya).
:- food_type(F, beheima), food_type(F, of).
:- food_type(F, beheima), food_type(F, dag).
:- food_type(F, chaya), food_type(F, of).
:- food_type(F, chaya), food_type(F, dag).
:- food_type(F, of), food_type(F, dag).

% Temperature states are mutually exclusive
:- temperature(F, tzonen), temperature(F, cham).
:- temperature(F, tzonen), temperature(F, roteiach).
:- temperature(F, cham), temperature(F, roteiach).

% Kli statuses are mutually exclusive
:- vessel_status(V, kli_rishon), vessel_status(V, kli_sheni).
:- vessel_status(V, kli_rishon), vessel_status(V, kli_shlishi).
:- vessel_status(V, kli_sheni), vessel_status(V, kli_shlishi).

% Normative levels are mutually exclusive per rule
:- madrega(R, M1), madrega(R, M2), M1 != M2.

% Status modalities constraints
% Cannot be both forbidden and permitted in same world/context
:- forbidden(W, A, F, C), permitted(W, A, F, C).
