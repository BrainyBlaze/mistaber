interprets(taz, mechaber).
removes_condition(taz, r_bb_dag_sakana, sakana).
makor(interpretation(taz, r_bb_dag_sakana), taz("yd:87:3")).
% Interpretation note: Taz argues this is a scribal error - original text said meat, not dairy
expands_scope(taz, r_bitul_shishim, hefsed_merubeh).
makor(interpretation(taz, r_bitul_shishim), taz("yd:92")).

annotation(taz, r_bb_dag_sakana, scribal_error_argument).
annotation(taz, r_bb_dag_sakana, original_text_said_meat).
dispute(taz, shach, fish_dairy_sakana).
dispute(taz, shach, bitul_calculation).
#show removes_condition/3.
#show expands_scope/3.
#show annotation/3.
#show dispute/3.
#show makor/2.