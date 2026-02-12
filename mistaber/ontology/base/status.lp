permitted_bediavad(W, A, F, C) :- forbidden(W, A, F, C), has_bediavad_heter(W, A, F, C).
status_conflict(F, assur, sakanah) :- forbidden(_, _, F, _), sakanah(F).
sakanah(F) :- food(F), has_sakanah_status(F).