ancestor(W_child, W_parent) :- world(W_child), world(W_parent), accessible(W_child, W_parent).
ancestor(W1, W3) :- world(W1), world(W3), accessible(W1, W2), ancestor(W2, W3).
active_in_world(R, W) :- rule(R), world(W), scope(R, W), not overridden_in(R, W).
active_in_world(R, W) :- rule(R), world(W), scope(R, W_ancestor), ancestor(W, W_ancestor), not overridden_in(R, W).
overridden_in(R, W) :- rule(R), world(W), overrides(R_child, R, W, Override_type), active_override(R_child, R, W, Override_type).
active_override(R_child, R_parent, W, Override_type) :- rule(R_child), rule(R_parent), world(W), overrides(R_child, R_parent, W, Override_type), scope(R_child, W), override_applies(R_child, R_parent, W, Override_type).
active_override(R_child, R_parent, W, Override_type) :- rule(R_child), rule(R_parent), world(W), overrides(R_child, R_parent, W, Override_type), scope(R_child, W_scope), ancestor(W, W_scope), override_applies(R_child, R_parent, W, Override_type).
override_applies(R1, R2, W, always) :- rule(R1), rule(R2), world(W), overrides(R1, R2, W, always).
override_applies(R1, R2, W, condition(C)) :- rule(R1), rule(R2), world(W), overrides(R1, R2, W, condition(C)), condition_holds(C).
conflict(W, topic(Topic)) :- world(W), world(W1), world(W2), accessible(W, W1), accessible(W, W2), W1 != W2, active_in_world(R1, W1), active_in_world(R2, W2), rule_concludes(R1, position(Topic, Val1)), rule_concludes(R2, position(Topic, Val2)), Val1 != Val2, not priority(W1, W2, W), not priority(W2, W1, W).
has_resolution(W, topic(Topic)) :- world(W), world(W1), world(W2), accessible(W, W1), accessible(W, W2), W1 != W2, active_in_world(R1, W1), active_in_world(R2, W2), rule_concludes(R1, position(Topic, _)), rule_concludes(R2, position(Topic, _)), priority(W1, W2, W).
has_resolution(W, topic(Topic)) :- world(W), world(W1), world(W2), accessible(W, W1), accessible(W, W2), W1 != W2, active_in_world(R1, W1), active_in_world(R2, W2), rule_concludes(R1, position(Topic, _)), rule_concludes(R2, position(Topic, _)), priority(W2, W1, W).
priority_winner(R, W) :- world(W), world(W_preferred), world(W_less), accessible(W, W_preferred), accessible(W, W_less), priority(W_preferred, W_less, W), active_in_world(R, W_preferred), rule_concludes(R, position(Topic, _)), active_in_world(R2, W_less), rule_concludes(R2, position(Topic, _)), R != R2.
derives(W, Conclusion) :- world(W), active_in_world(R, W), rule_concludes(R, Conclusion), rule_conditions_met(R).
derives_in_world(W, Conclusion) :- world(W), active_in_world(R, W), rule_concludes(R, Conclusion).
#show active_in_world/2.
#show overridden_in/2.
#show conflict/2.
#show has_resolution/2.
#show derives/2.
#show derives_in_world/2.
#show ancestor/2.
#show priority_winner/2.