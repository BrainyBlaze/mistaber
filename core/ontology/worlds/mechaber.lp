% core/ontology/worlds/mechaber.lp
% Mechaber (R' Yosef Karo) - Author of Shulchan Aruch
% Represents Sefardi tradition

% Declare this world
world(mechaber).

% Mechaber inherits from base
accessible(mechaber, base).

% Mechaber-specific rulings can be added here
% Example: Fish with dairy is forbidden (due to sakanah)
% asserts(mechaber, forbidden(mechaber, achiila, fish_dairy, ctx_normal)).

#show world/1.
#show accessible/2.
