:- food_type(F, basar), food_type(F, chalav).
:- food_type(F, basar), food_type(F, parve).
:- food_type(F, chalav), food_type(F, parve).
:- food_type(F, beheima), food_type(F, chaya).
:- food_type(F, beheima), food_type(F, of).
:- food_type(F, beheima), food_type(F, dag).
:- food_type(F, chaya), food_type(F, of).
:- food_type(F, chaya), food_type(F, dag).
:- food_type(F, of), food_type(F, dag).
:- temperature(F, tzonen), temperature(F, cham).
:- temperature(F, tzonen), temperature(F, roteiach).
:- temperature(F, cham), temperature(F, roteiach).
:- vessel_status(V, kli_rishon), vessel_status(V, kli_sheni).
:- vessel_status(V, kli_rishon), vessel_status(V, kli_shlishi).
:- vessel_status(V, kli_sheni), vessel_status(V, kli_shlishi).
:- madrega(R, M1), madrega(R, M2), M1 != M2.
:- forbidden(W, A, F, C), permitted(W, A, F, C).