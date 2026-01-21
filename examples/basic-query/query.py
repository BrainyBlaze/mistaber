#!/usr/bin/env python3
"""
basic-query/query.py

Demonstrates basic Mistaber query operations using a beef and milk scenario.

This example shows:
1. Loading the HsrsEngine with the ontology
2. Analyzing a scenario file
3. Querying for specific atoms
4. Interpreting halachic rulings

Run from repository root:
    python examples/basic-query/query.py
"""

from pathlib import Path
import sys

# Add project root to path if needed
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

try:
    from mistaber.engine import HsrsEngine
except ImportError:
    print("Error: Could not import HsrsEngine.")
    print("Make sure you're running from the repository root directory.")
    print("Usage: python examples/basic-query/query.py")
    sys.exit(1)


def main():
    """Run the basic query example."""
    print("=" * 60)
    print("MISTABER BASIC QUERY EXAMPLE")
    print("Analyzing a beef and milk mixture")
    print("=" * 60)

    # Initialize the engine
    ontology_path = project_root / "core" / "ontology"
    if not ontology_path.exists():
        print(f"Error: Ontology not found at {ontology_path}")
        sys.exit(1)

    print(f"\nLoading ontology from: {ontology_path}")
    engine = HsrsEngine(ontology_path)
    print(f"Engine loaded: {engine.is_loaded}")

    # Read the scenario file
    scenario_file = Path(__file__).parent / "scenario.lp"
    print(f"\nReading scenario from: {scenario_file}")

    with open(scenario_file, "r") as f:
        scenario = f.read()

    # Analyze in Mechaber's world
    print("\n" + "-" * 60)
    print("ANALYSIS IN MECHABER'S WORLD")
    print("-" * 60)

    result = engine.analyze(scenario, world="mechaber")

    # Show mixture classification
    print("\n[1] Mixture Classification:")
    for atom in result["atoms"]:
        if "mixture" in atom and "beef_milk_mix" in atom:
            print(f"    {atom}")

    # Show derived issurim
    print("\n[2] Derived Issurim (Prohibitions):")
    issurim = [a for a in result["atoms"]
               if "issur(" in a and "beef_milk_mix" in a]
    for issur in sorted(issurim):
        print(f"    {issur}")

    # Interpret the results
    print("\n[3] Interpretation:")
    if any("d_oraita" in a for a in issurim):
        print("    This mixture is FORBIDDEN at the TORAH LEVEL (d'oraita)")
        print("    According to Yoreh Deah 87:1, beheima (beef) + chalav (milk)")
        print("    is forbidden for eating, cooking, and deriving benefit.")
    elif any("d_rabanan" in a for a in issurim):
        print("    This mixture is FORBIDDEN at the RABBINIC LEVEL (d'rabanan)")
    else:
        print("    No issur derived for this mixture")

    # Also check Rema's world
    print("\n" + "-" * 60)
    print("COMPARISON WITH REMA'S WORLD")
    print("-" * 60)

    rema_result = engine.analyze(scenario, world="rema")
    rema_issurim = [a for a in rema_result["atoms"]
                    if "issur(" in a and "beef_milk_mix" in a]

    print("\n[4] Rema's Ruling:")
    for issur in sorted(rema_issurim):
        print(f"    {issur}")

    # Check if they agree
    mechaber_levels = set(a.split(",")[-1].rstrip(")") for a in issurim if "issur(" in a)
    rema_levels = set(a.split(",")[-1].rstrip(")") for a in rema_issurim if "issur(" in a)

    print("\n[5] Agreement Status:")
    if mechaber_levels == rema_levels:
        print("    Mechaber and Rema AGREE on beheima + chalav")
        print("    Both rule: d'oraita issur")
    else:
        print("    Mechaber and Rema DISAGREE")
        print(f"    Mechaber: {mechaber_levels}")
        print(f"    Rema: {rema_levels}")

    # Additional queries
    print("\n" + "-" * 60)
    print("ADDITIONAL QUERIES")
    print("-" * 60)

    # Ask boolean questions
    print("\n[6] Boolean Queries:")
    print(f"    world(mechaber) exists? {engine.ask('world(mechaber)')}")
    print(f"    world(rema) exists? {engine.ask('world(rema)')}")

    # Query all worlds
    print("\n[7] All Available Worlds:")
    worlds = engine.query("world(W)")
    for w in worlds:
        print(f"    - {w['W']}")

    # Show inheritance
    print("\n[8] World Inheritance (accessible/2):")
    accessible = engine.query("accessible(Child, Parent)")
    for a in accessible:
        print(f"    {a['Child']} inherits from {a['Parent']}")

    print("\n" + "=" * 60)
    print("EXAMPLE COMPLETE")
    print("=" * 60)


if __name__ == "__main__":
    main()
