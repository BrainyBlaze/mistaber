holds_via(asserted, Prop, W) :- asserts(W, Prop), world(W).
holds_via(endorsed, Prop, W) :- endorses(W, Prop), world(W).
holds_via(inherited(W_parent), Prop, W_child) :- accessible(W_child, W_parent), holds(Prop, W_parent), not overridden(Prop, W_child), not asserts(W_child, Prop), not endorses(W_child, Prop).
holds(Prop, W) :- holds_via(asserted, Prop, W).
holds(Prop, W) :- holds_via(endorsed, Prop, W).
holds(Prop, W) :- holds_via(inherited(_), Prop, W).
holding_strength(strong, Prop, W) :- holds_via(asserted, Prop, W).
holding_strength(strong, Prop, W) :- holds_via(endorsed, Prop, W).
holding_strength(moderate, Prop, W) :- holds_via(inherited(W_parent), Prop, W), accessible(W, W_parent), holds_via(asserted, Prop, W_parent).
holding_strength(moderate, Prop, W) :- holds_via(inherited(W_parent), Prop, W), accessible(W, W_parent), holds_via(endorsed, Prop, W_parent).
holding_strength(weak, Prop, W) :- holds_via(inherited(_), Prop, W), not holding_strength(strong, Prop, W), not holding_strength(moderate, Prop, W).
inheritance_source(Prop, W, W) :- holds_via(asserted, Prop, W).
inheritance_source(Prop, W, W) :- holds_via(endorsed, Prop, W).
inheritance_source(Prop, W_child, W_origin) :- holds_via(inherited(W_parent), Prop, W_child), inheritance_source(Prop, W_parent, W_origin).
overridden(Prop, W) :- override(W, Prop, _).
accessible_transitive(W1, W2) :- accessible(W1, W2).
accessible_transitive(W1, W3) :- accessible(W1, W2), accessible_transitive(W2, W3).
#show holds/2.
#show holds_via/3.
#show holding_strength/3.
#show inheritance_source/3.
#show overridden/2.
#show accessible_transitive/2.