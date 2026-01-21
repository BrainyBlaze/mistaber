#!/usr/bin/env python3
"""
multi-world-comparison/compare.py

Demonstrates how different halachic authorities rule on the same scenario.

This example shows the famous machloket (dispute) between Mechaber and Rema
on fish cooked with dairy:
- Mechaber (Sefardi): Forbidden due to sakana (health danger)
- Rema (Ashkenazi): Permitted

Run from repository root:
    python examples/multi-world-comparison/compare.py
"""

from pathlib import Path
import sys

# Add project root to path if needed
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

try:
    from mistaber.engine import HsrsEngine
    from mistaber.engine.machloket import MachloketDetector
except ImportError as e:
    print(f"Error: Could not import required modules: {e}")
    print("Make sure you're running from the repository root directory.")
    print("Usage: python examples/multi-world-comparison/compare.py")
    sys.exit(1)


def create_fish_dairy_scenario():
    """Create a scenario with fish and dairy mixture."""
    return """
% Fish and dairy mixture scenario
% This is the classic machloket between Mechaber and Rema

food(salmon_fillet).
food(cream_sauce).

food_type(salmon_fillet, dag).    % Fish
food_type(cream_sauce, chalav).   % Dairy

mixture(salmon_cream).
contains(salmon_cream, salmon_fillet).
contains(salmon_cream, cream_sauce).
"""


def analyze_in_world(engine, scenario, world_name):
    """Analyze a scenario in a specific world and extract key information."""
    result = engine.analyze(scenario, world=world_name)
    atoms = result["atoms"]

    info = {
        "world": world_name,
        "has_sakana": any("sakana(salmon_cream)" in a for a in atoms),
        "has_issur": any("issur(" in a and "salmon_cream" in a for a in atoms),
        "has_heter": any("heter(" in a and "salmon_cream" in a for a in atoms),
        "has_no_sakana": any("no_sakana(salmon_cream)" in a for a in atoms),
        "issur_details": [a for a in atoms if "issur(" in a and "salmon_cream" in a],
        "heter_details": [a for a in atoms if "heter(" in a and "salmon_cream" in a],
    }

    return info


def print_world_analysis(info):
    """Print analysis for a single world."""
    world = info["world"].upper()

    if info["has_sakana"]:
        status = "FORBIDDEN (sakana - health danger)"
    elif info["has_issur"]:
        status = "FORBIDDEN"
    elif info["has_heter"]:
        status = "PERMITTED"
    else:
        status = "No explicit ruling derived"

    print(f"\n{world}:")
    print(f"  Status: {status}")

    if info["issur_details"]:
        print("  Issurim:")
        for issur in info["issur_details"]:
            print(f"    - {issur}")

    if info["heter_details"]:
        print("  Heterim:")
        for heter in info["heter_details"]:
            print(f"    - {heter}")


def main():
    """Run the multi-world comparison example."""
    print("=" * 70)
    print("MISTABER MULTI-WORLD COMPARISON EXAMPLE")
    print("Fish and Dairy: The Mechaber vs Rema Machloket")
    print("=" * 70)

    # Initialize engine
    ontology_path = project_root / "core" / "ontology"
    if not ontology_path.exists():
        print(f"Error: Ontology not found at {ontology_path}")
        sys.exit(1)

    print(f"\nLoading ontology from: {ontology_path}")
    engine = HsrsEngine(ontology_path)

    # Create scenario
    scenario = create_fish_dairy_scenario()
    print("\nScenario: Salmon fillet in cream sauce (fish + dairy)")

    # Analyze in different worlds
    print("\n" + "-" * 70)
    print("TIER 2 AUTHORITIES (Primary Sources)")
    print("-" * 70)

    mechaber_info = analyze_in_world(engine, scenario, "mechaber")
    rema_info = analyze_in_world(engine, scenario, "rema")
    gra_info = analyze_in_world(engine, scenario, "gra")

    print_world_analysis(mechaber_info)
    print_world_analysis(rema_info)
    print_world_analysis(gra_info)

    # Tier 3 authorities
    print("\n" + "-" * 70)
    print("TIER 3 AUTHORITIES (Later Codifiers)")
    print("-" * 70)

    sefardi_yo_info = analyze_in_world(engine, scenario, "sefardi_yo")
    ashk_mb_info = analyze_in_world(engine, scenario, "ashk_mb")
    ashk_ah_info = analyze_in_world(engine, scenario, "ashk_ah")

    print_world_analysis(sefardi_yo_info)
    print_world_analysis(ashk_mb_info)
    print_world_analysis(ashk_ah_info)

    # Summary table
    print("\n" + "-" * 70)
    print("SUMMARY TABLE")
    print("-" * 70)
    print(f"\n{'World':<15} {'Tradition':<20} {'Fish + Dairy':<20}")
    print("-" * 55)

    summary = [
        ("mechaber", "Sefardi", "FORBIDDEN" if mechaber_info["has_sakana"] else "???"),
        ("rema", "Ashkenazi", "PERMITTED" if rema_info["has_heter"] else "???"),
        ("gra", "Vilna Gaon", "PERMITTED" if gra_info["has_heter"] else "???"),
        ("sefardi_yo", "Yalkut Yosef", "FORBIDDEN" if sefardi_yo_info["has_sakana"] else "???"),
        ("ashk_mb", "Mishnah Berurah", "PERMITTED" if ashk_mb_info["has_heter"] else "???"),
        ("ashk_ah", "Aruch Hashulchan", "PERMITTED" if ashk_ah_info["has_heter"] else "???"),
    ]

    for world, tradition, ruling in summary:
        print(f"{world:<15} {tradition:<20} {ruling:<20}")

    # Machloket detection
    print("\n" + "-" * 70)
    print("MACHLOKET DETECTION")
    print("-" * 70)

    # Check for explicit machloket markers
    machloket_atoms = [a for a in engine.analyze(scenario, "base")["atoms"]
                       if "machloket(" in a]

    if machloket_atoms:
        print("\nExplicit machloket markers found:")
        for m in machloket_atoms:
            print(f"  {m}")
    else:
        print("\nNo explicit machloket markers (but disagreement exists)")

    # Show the practical difference
    print("\n" + "-" * 70)
    print("PRACTICAL IMPLICATIONS")
    print("-" * 70)

    print("""
Sefardi Communities (following Mechaber/Yalkut Yosef):
  - Should AVOID eating fish cooked with dairy
  - Some are lenient with butter specifically
  - Based on health concern (sakana) mentioned in Beit Yosef

Ashkenazi Communities (following Rema/MB/AH):
  - Fish with dairy is PERMITTED
  - Common dishes: lox and cream cheese, fish in cream sauce
  - Based on lack of Talmudic source for the health concern
  - Taz argues the original text was a scribal error
""")

    # Compare using engine.compare
    print("-" * 70)
    print("USING engine.compare() API")
    print("-" * 70)

    comparison = engine.compare(
        "holds(sakana(M), W)",
        worlds=["mechaber", "rema"]
    )

    print("\nComparison for holds(sakana(M), W):")
    for world, results in comparison.items():
        if results:
            print(f"  {world}: sakana FOUND")
        else:
            print(f"  {world}: no sakana")

    print("\n" + "=" * 70)
    print("EXAMPLE COMPLETE")
    print("=" * 70)
    print("\nThis demonstrates how Mistaber models the same halachic question")
    print("producing different answers based on which authority's world is queried.")


if __name__ == "__main__":
    main()
