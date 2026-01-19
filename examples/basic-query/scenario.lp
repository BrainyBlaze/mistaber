% basic-query/scenario.lp
% A basic basar bechalav (meat and milk) scenario
%
% This scenario demonstrates:
% - Declaring foods with food/1
% - Classifying foods with food_type/2
% - Creating mixtures with mixture/1 and contains/2
%
% Run with: python query.py

% ============================================================
% FOOD DECLARATIONS
% ============================================================

% Declare individual food items
food(beef_steak).
food(cow_milk).

% ============================================================
% FOOD CLASSIFICATIONS
% ============================================================

% Classify beef as beheima (domesticated kosher animal)
% This is relevant because beheima + chalav = d'oraita issur
food_type(beef_steak, beheima).

% Classify cow's milk as chalav (dairy)
food_type(cow_milk, chalav).

% ============================================================
% MIXTURE DEFINITION
% ============================================================

% Create a mixture containing both beef and milk
mixture(beef_milk_mix).
contains(beef_milk_mix, beef_steak).
contains(beef_milk_mix, cow_milk).

% ============================================================
% EXPECTED RESULTS
% ============================================================
%
% When analyzed in the 'mechaber' or 'rema' world, this mixture
% should derive:
%
% 1. is_beheima_chalav_mixture(beef_milk_mix)
%    -> The system recognizes this as a beheima + chalav mixture
%
% 2. holds(issur(achiila, beef_milk_mix, d_oraita), mechaber)
%    -> Eating is forbidden at the Torah level
%
% 3. holds(issur(bishul, beef_milk_mix, d_oraita), mechaber)
%    -> Cooking is forbidden at the Torah level
%
% 4. holds(issur(hanaah, beef_milk_mix, d_oraita), mechaber)
%    -> Deriving benefit is forbidden at the Torah level
%
% Both Mechaber and Rema agree on beheima + chalav = d'oraita.
% This is the classic case from Yoreh Deah 87:1.
