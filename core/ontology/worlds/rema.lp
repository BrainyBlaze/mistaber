% core/ontology/worlds/rema.lp
% Rema (R' Moshe Isserles) - Ashkenazi glosses on Shulchan Aruch
% Represents Ashkenazi tradition

% Declare this world
world(rema).

% Rema inherits from base
accessible(rema, base).

% Rema-specific rulings can be added here
% Example: Fish with dairy is permitted
% asserts(rema, permitted(rema, achiila, fish_dairy, ctx_normal)).

#show world/1.
#show accessible/2.
