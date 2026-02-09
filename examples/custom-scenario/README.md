# Custom Scenario Template

This directory provides a template for creating your own halachic scenarios in Mistaber.

## Getting Started

1. Copy this directory to create your own scenario
2. Create a `scenario.lp` file with your facts
3. Create a `query.py` file to analyze it
4. Run and interpret results

## Creating scenario.lp

Your scenario file should contain ASP facts describing the situation:

### Step 1: Declare Foods

```prolog
% Declare what foods exist in your scenario
food(chicken).
food(milk).
food(fish).
food(butter).
```

### Step 2: Classify Foods

Use `food_type/2` to classify each food:

```prolog
% Food types for basar bechalav reasoning
food_type(chicken, of).       % Poultry
food_type(milk, chalav).      % Dairy
food_type(fish, dag).         % Fish
food_type(butter, chalav).    % Dairy
food_type(beef, beheima).     % Domesticated animal
food_type(venison, chaya).    % Wild animal
```

### Step 3: Define Mixtures

Create mixtures with their contents:

```prolog
% A mixture
mixture(my_dish).
contains(my_dish, food_item_1).
contains(my_dish, food_item_2).
```

### Step 4: Add Optional Properties

```prolog
% Temperature (if relevant)
temperature(my_dish, hot).

% Volume (if relevant for bitul calculations)
volume(food_item_1, 100).
volume(food_item_2, 5).

% Cooking method
cooked_together(my_dish).
```

## Available Predicates

### Foods

| Predicate | Arity | Description | Example |
|-----------|-------|-------------|---------|
| `food(X)` | 1 | Declares a food item | `food(chicken).` |
| `food_type(X, Type)` | 2 | Classifies food | `food_type(chicken, of).` |

### Food Types

| Type | Hebrew | Description |
|------|--------|-------------|
| `beheima` | בהמה | Domesticated kosher animal (cow, sheep, goat) |
| `chaya` | חיה | Wild kosher animal (deer, gazelle) |
| `of` | עוף | Poultry (chicken, turkey, duck) |
| `dag` | דג | Fish |
| `chalav` | חלב | Dairy |
| `parve` | פרווה | Neutral (eggs, vegetables) |

### Mixtures

| Predicate | Arity | Description | Example |
|-----------|-------|-------------|---------|
| `mixture(M)` | 1 | Declares a mixture | `mixture(soup).` |
| `contains(M, F)` | 2 | Mixture contains food | `contains(soup, chicken).` |

### Optional Properties

| Predicate | Arity | Description |
|-----------|-------|-------------|
| `temperature(X, T)` | 2 | Temperature: `hot`, `cold` |
| `volume(X, V)` | 2 | Volume in arbitrary units |
| `cooked_together(M)` | 1 | Items were cooked together |

## Example Scenarios

### Chicken Parmesan

```prolog
% Chicken parmesan scenario
food(chicken_breast).
food(parmesan_cheese).

food_type(chicken_breast, of).
food_type(parmesan_cheese, chalav).

mixture(chicken_parm).
contains(chicken_parm, chicken_breast).
contains(chicken_parm, parmesan_cheese).

cooked_together(chicken_parm).
```

Expected result: `issur(achiila, chicken_parm, d_rabanan)` in both worlds.

### Lox and Cream Cheese

```prolog
% Lox and cream cheese scenario
food(smoked_salmon).
food(cream_cheese).

food_type(smoked_salmon, dag).
food_type(cream_cheese, chalav).

mixture(lox_bagel).
contains(lox_bagel, smoked_salmon).
contains(lox_bagel, cream_cheese).

% Not cooked together
mixing_method(lox_bagel, cold).
```

Expected result:
- Mechaber: `sakana(lox_bagel)`
- Rema: `heter(achiila, lox_bagel)`

### Brisket Soup (D'Oraita)

```prolog
% Brisket in milk scenario
food(beef_brisket).
food(cow_milk).

food_type(beef_brisket, beheima).
food_type(cow_milk, chalav).

mixture(brisket_soup).
contains(brisket_soup, beef_brisket).
contains(brisket_soup, cow_milk).
```

Expected result: `issur(achiila, brisket_soup, d_oraita)` in all worlds.

## Creating query.py

Use this template:

```python
#!/usr/bin/env python3
"""Custom scenario query script."""

from pathlib import Path
import sys

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from mistaber.engine import MistaberEngine


def main():
    # Load engine
    engine = MistaberEngine(project_root / "core" / "ontology")

    # Read your scenario
    scenario_file = Path(__file__).parent / "scenario.lp"
    with open(scenario_file) as f:
        scenario = f.read()

    # Analyze in different worlds
    for world in ["mechaber", "rema"]:
        print(f"\n=== {world.upper()} ===")
        result = engine.analyze(scenario, world=world)

        # Find relevant atoms
        for atom in sorted(result["atoms"]):
            if "issur" in atom or "heter" in atom or "sakana" in atom:
                print(f"  {atom}")


if __name__ == "__main__":
    main()
```

## Testing Your Scenario

1. Run your query script:
   ```bash
   python query.py
   ```

2. Check for:
   - Expected `issur` or `heter` atoms
   - Correct `madrega` (d_oraita vs d_rabanan)
   - Differences between worlds

3. Debug common issues:
   - Missing `food()` declarations
   - Incorrect `food_type` values
   - Missing `mixture()` or `contains()` facts

## Advanced: Custom Rules

If you need custom rules beyond the built-in corpus, you can add them:

```prolog
% Custom rule in scenario.lp
rule(r_my_custom_rule).
makor(r_my_custom_rule, custom("my:source")).
scope(r_my_custom_rule, base).

asserts(base, my_conclusion(X)) :-
    my_condition(X).
```

See [Tutorial 4: Writing Rules](../../docs/guides/tutorials/04-writing-rules.md) for details.

## Need Help?

- [Tutorials](../../docs/guides/tutorials/) - Step-by-step learning
- [Case Studies](../../docs/guides/case-studies/) - Real-world examples
- [Architecture](../../docs/architecture/) - Technical reference
