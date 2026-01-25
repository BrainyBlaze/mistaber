# Mistaber Examples

This directory contains runnable examples demonstrating Mistaber's capabilities for computational halacha.

## Quick Start

All examples assume you have Mistaber installed with its dependencies:

```bash
pip install clingo click
```

Run examples from the repository root directory.

## Available Examples

### 1. Basic Query (`basic-query/`)

A simple introduction to querying Mistaber for halachic rulings.

**Files:**
- `scenario.lp` - ASP facts defining a meat and milk mixture
- `query.py` - Python script demonstrating query operations

**Run:**
```bash
cd examples/basic-query
python query.py
```

**What it demonstrates:**
- Creating a scenario with foods and mixtures
- Querying for derived issur/heter
- Using the analyze command
- Interpreting results

### 2. Multi-World Comparison (`multi-world-comparison/`)

Shows how different halachic authorities rule on the same scenario.

**Files:**
- `compare.py` - Script comparing rulings across worlds

**Run:**
```bash
cd examples/multi-world-comparison
python compare.py
```

**What it demonstrates:**
- Comparing mechaber vs rema on fish and dairy
- Using the compare API
- Understanding world inheritance
- Detecting machloket (disputes)

### 3. Custom Scenario (`custom-scenario/`)

A template for creating your own halachic scenarios.

**Files:**
- `README.md` - Instructions for creating custom scenarios

**What it demonstrates:**
- How to structure scenario files
- Available predicates
- Testing custom rules

## Example Output

### Basic Query Output

```
=== Analyzing beef and milk mixture ===

World: mechaber
Mixture type: is_beheima_chalav_mixture(beef_milk_mix)

Derived rulings:
  - issur(achiila, beef_milk_mix, d_oraita)
  - issur(bishul, beef_milk_mix, d_oraita)
  - issur(hanaah, beef_milk_mix, d_oraita)

This mixture is FORBIDDEN at the Torah level (d'oraita).
```

### Multi-World Comparison Output

```
=== Fish and Dairy: Mechaber vs Rema ===

MECHABER (Sefardi tradition):
  Status: FORBIDDEN
  Reason: sakana (health danger)
  Source: SA YD 87:3, Beit Yosef

REMA (Ashkenazi tradition):
  Status: PERMITTED
  Reason: no sakana
  Source: Rema YD 87:3, Taz YD 87:3

MACHLOKET DETECTED: mechaber and rema disagree on dag_chalav
```

## Creating Your Own Examples

1. Copy the `custom-scenario/` template
2. Define your foods and mixtures in `scenario.lp`
3. Modify `query.py` to check your specific questions
4. Run and interpret results

See [Tutorial: Extending Ontology](../docs/tutorials/05-extending-ontology.md) for detailed guidance.

## Troubleshooting

### "ModuleNotFoundError: No module named 'core'"

Run examples from the repository root, or set PYTHONPATH:

```bash
export PYTHONPATH=/path/to/mistaber:$PYTHONPATH
python examples/basic-query/query.py
```

### "FileNotFoundError: mistaber/ontology"

Ensure you're running from the repository root directory:

```bash
cd /path/to/mistaber
python examples/basic-query/query.py
```

### No output or empty results

Check that your scenario file has valid ASP syntax. Common issues:
- Missing periods at the end of facts
- Typos in predicate names
- Undeclared foods or mixtures

## Related Resources

- [Tutorials](../docs/tutorials/) - Step-by-step learning
- [Case Studies](../docs/tutorials/case-studies/) - Deep dives into halachic topics
- [Architecture](../docs/explanation/architecture/) - Technical documentation
- [Encoding Workflow](../docs/encoding/) - Contribute to the ontology
