---
title: Python API Reference
project: Mistaber
category: reference
version: 0.2.0
last_updated: 2026-01-19
---

# Python API Reference

This document provides complete API documentation for Mistaber's Python interface.

## Installation

```bash
pip install mistaber
# Or with clingo:
pip install mistaber clingo
```

## Quick Start

```python
from pathlib import Path
from mistaber.engine import HsrsEngine

# Initialize engine with ontology path
engine = HsrsEngine(Path("mistaber/ontology"))

# Simple query
results = engine.query("world(X)")
print(results)  # [{'X': 'base'}, {'X': 'mechaber'}, ...]

# Boolean query
if engine.ask("world(base)"):
    print("Base world exists")
```

---

## HsrsEngine Class

The main engine for halachic symbolic reasoning using Kripke semantics.

### Constructor

```python
class HsrsEngine:
    def __init__(
        self,
        ontology_path: Path,
        default_world: str = "base"
    )
```

**Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `ontology_path` | `Path` | Required | Path to the ontology directory containing schema, base, and worlds subdirectories |
| `default_world` | `str` | `"base"` | Default world context for queries |

**Raises:**
- `ImportError`: If clingo is not installed

**Example:**
```python
from pathlib import Path
from mistaber.engine import HsrsEngine

engine = HsrsEngine(
    ontology_path=Path("mistaber/ontology"),
    default_world="mechaber"
)
```

### Properties

#### is_loaded

```python
@property
def is_loaded(self) -> bool
```

Returns `True` if the ontology has been successfully loaded.

---

## Query Methods

### query()

Query for atoms matching a pattern.

```python
def query(
    self,
    pattern: str,
    policy: Optional[Dict[str, str]] = None
) -> List[Dict[str, Any]]
```

**Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pattern` | `str` | Required | ASP atom pattern like `"world(X)"` or `"forbidden(W, A, F, C)"` |
| `policy` | `Dict[str, str]` | `None` | Optional policy overrides (merges with config policy) |

**Returns:** `List[Dict[str, Any]]` - List of dictionaries with variable bindings

**Raises:**
- `RuntimeError`: If ontology is not loaded

**Example:**
```python
# Query all worlds
results = engine.query("world(X)")
# [{'X': 'base'}, {'X': 'mechaber'}, {'X': 'rema'}]

# Query forbidden items with policy override
results = engine.query(
    "forbidden(W, achiila, M, ctx_normal)",
    policy={"safek_issur": "strict"}
)

# Query with specific variables
results = engine.query("holds(status(X, Y), mechaber)")
```

### ask()

Boolean query - does this atom hold?

```python
def ask(
    self,
    atom: str,
    world: Optional[str] = None
) -> bool
```

**Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `atom` | `str` | Required | Ground atom like `"world(base)"` or pattern with variables |
| `world` | `str` | `None` | Optional world context (for future world-scoped queries) |

**Returns:** `bool` - `True` if atom holds in any model

**Raises:**
- `RuntimeError`: If ontology is not loaded

**Example:**
```python
# Check if specific world exists
exists = engine.ask("world(mechaber)")  # True

# Check if any world exists (pattern)
has_worlds = engine.ask("world(W)")  # True

# Check specific fact
is_forbidden = engine.ask("forbidden(mechaber, achiila, mixture1, ctx_normal)")
```

### compare()

Compare query results across multiple worlds.

```python
def compare(
    self,
    pattern: str,
    worlds: Optional[List[str]] = None,
    policy: Optional[Dict[str, str]] = None
) -> Dict[str, List[Dict[str, Any]]]
```

**Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pattern` | `str` | Required | ASP atom pattern to compare |
| `worlds` | `List[str]` | `None` | List of worlds to compare (default: all worlds) |
| `policy` | `Dict[str, str]` | `None` | Optional policy overrides |

**Returns:** `Dict[str, List[Dict[str, Any]]]` - Dictionary mapping world name to list of results

**Raises:**
- `RuntimeError`: If ontology is not loaded

**Example:**
```python
# Compare status across all worlds
comparison = engine.compare("holds(status(fish_dairy, X), W)")
# {
#     'mechaber': [{'X': 'sakana', '_world': 'mechaber'}],
#     'rema': [{'X': 'mutar', '_world': 'rema'}]
# }

# Compare specific worlds
comparison = engine.compare(
    "holds(issur(achiila, M), W)",
    worlds=["mechaber", "rema"]
)
```

### analyze()

Analyze a scenario (push mode).

```python
def analyze(
    self,
    scenario: str,
    world: Optional[str] = None,
    policy: Optional[Dict[str, str]] = None
) -> Dict[str, Any]
```

**Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `scenario` | `str` | Required | ASP code describing the scenario |
| `world` | `str` | `None` | World context for analysis (default: default_world) |
| `policy` | `Dict[str, str]` | `None` | Optional policy overrides |

**Returns:** `Dict[str, Any]` - Dictionary with `'world'`, `'atoms'`, and `'scenario'` keys

**Raises:**
- `RuntimeError`: If ontology is not loaded

**Example:**
```python
# Analyze a scenario
scenario = """
is_food(chicken).
is_food(milk).
food_type(chicken, of).
food_type(milk, chalav).
mixture(chicken_milk_mix).
contains(chicken_milk_mix, chicken).
contains(chicken_milk_mix, milk).
"""

result = engine.analyze(scenario, world="mechaber")
print(result['atoms'])
# ['world(base)', 'world(mechaber)', 'holds(issur(achiila, chicken_milk_mix), mechaber)', ...]
```

### explain()

Generate an explanation for why an atom holds using xclingo2.

```python
def explain(
    self,
    atom: str,
    world: Optional[str] = None,
    additional_facts: str = ""
) -> Dict[str, Any]
```

**Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `atom` | `str` | Required | The atom to explain (e.g., `"world(base)"`) |
| `world` | `str` | `None` | World context (default: default_world) |
| `additional_facts` | `str` | `""` | Additional ASP facts to include |

**Returns:** `Dict[str, Any]` containing:
- `atom`: The queried atom
- `world`: The world context
- `using_xclingo`: Whether xclingo was used
- `derivation`: Dictionary representation of derivation tree
- `tree`: Human-readable text representation
- `raw_output`: Raw xclingo output (if used)

**Example:**
```python
result = engine.explain("holds(issur(achiila, M), mechaber)")
print(result['tree'])
# holds(issur(achiila, beef_milk), mechaber)
#   <- asserts(mechaber, issur(achiila, beef_milk))
#      <- is_beheima_chalav_mixture(beef_milk)
#         <- ...
```

### query_preferred()

Query with asprin preference optimization.

```python
def query_preferred(
    self,
    pattern: str,
    world: Optional[str] = None
) -> List[Dict[str, Any]]
```

**Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pattern` | `str` | Required | ASP atom pattern |
| `world` | `str` | `None` | Optional world context |

**Returns:** `List[Dict[str, Any]]` - Optimal results according to preference ordering

Preference hierarchy:
1. madrega strength (d_oraita > d_rabanan > minhag > chumra)
2. safek handling (stringent for biblical, lenient for rabbinic)
3. world priority (explicit priority declarations)
4. rule specificity (more conditions = more specific = preferred)

**Note:** Falls back to regular `query()` if asprin is not available.

**Example:**
```python
# Get preferred (optimal) outcomes
results = engine.query_preferred("derives(W, Conclusion)")
```

---

## Completeness Checking

### check_completeness()

Check if all required OWA predicates have known values.

```python
def check_completeness(
    self,
    query: str,
    facts: Union[Set[str], List[str]]
) -> Tuple[bool, List[MissingFact]]
```

**Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `query` | `str` | Required | ASP atom pattern (e.g., `"is_kosher(chicken)"`) |
| `facts` | `Set[str]` or `List[str]` | Required | Known facts (e.g., `{"is_food(chicken)."}`) |

**Returns:** `Tuple[bool, List[MissingFact]]`:
- `is_complete`: True if all required OWA predicates have values
- `missing_facts`: List of MissingFact objects for unknown predicates

**Example:**
```python
facts = {"is_food(chicken).", "food_cat(chicken, basar)."}
is_complete, missing = engine.check_completeness(
    "is_kosher(chicken)", facts
)

if not is_complete:
    for mf in missing:
        print(f"Need to know: {mf.question}")
```

### query_with_completeness()

Query with completeness checking for OWA predicates.

```python
def query_with_completeness(
    self,
    pattern: str,
    world: Optional[str] = None,
    require_complete: bool = False,
    additional_facts: Optional[Union[Set[str], List[str]]] = None
) -> Dict[str, Any]
```

**Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `pattern` | `str` | Required | ASP atom pattern |
| `world` | `str` | `None` | World context (default: default_world) |
| `require_complete` | `bool` | `False` | If True, return empty results when incomplete |
| `additional_facts` | `Set[str]` or `List[str]` | `None` | Additional facts to include |

**Returns:** `Dict[str, Any]` containing:
- `complete`: bool indicating completeness
- `results`: List of query results
- `missing`: List of MissingFact objects
- `world`: The world context
- `query`: The original pattern

**Example:**
```python
result = engine.query_with_completeness(
    pattern="is_kosher(X)",
    world="base",
    require_complete=True,
    additional_facts={"is_food(chicken).", "is_kosher(chicken)."}
)

if result["complete"]:
    print("Results:", result["results"])
else:
    print("Missing facts:")
    for mf in result["missing"]:
        print(f"  - {mf.question}")
```

---

## Configuration

### configure()

Configure engine runtime settings.

```python
def configure(
    self,
    world: Optional[str] = None,
    interpretation_precedence: Optional[List[str]] = None,
    safek_resolution: Optional[str] = None,
    context: Optional[str] = None,
    policy: Optional[Dict[str, str]] = None
) -> "HsrsEngine"
```

**Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `world` | `str` | `None` | Default world for queries |
| `interpretation_precedence` | `List[str]` | `None` | Ordered list of commentators (first = lowest priority) |
| `safek_resolution` | `str` | `None` | How to resolve doubt: `"chumra"`, `"kula"`, `"madrega"` |
| `context` | `str` | `None` | Normative context: `"lechatchila"`, `"bediavad"` |
| `policy` | `Dict[str, str]` | `None` | Policy overrides dict |

**Returns:** `HsrsEngine` - self (for method chaining)

**Example:**
```python
# Method chaining
engine.configure(
    world="mechaber",
    interpretation_precedence=["taz", "shach"],
    safek_resolution="madrega",
    context="lechatchila",
    policy={
        "safek_issur": "strict",
        "shiur_system": "chazon_ish",
        "minhag_region": "ashkenaz"
    }
).query("forbidden(W, A, F, C)")
```

---

## Data Classes

### EngineConfig

Runtime configuration for HsrsEngine.

```python
@dataclass
class EngineConfig:
    world: str = "base"
    interpretation_precedence: List[str] = field(
        default_factory=lambda: ["taz", "shach"]
    )
    safek_resolution: str = "madrega"
    context: str = "lechatchila"
    policy: Dict[str, str] = field(default_factory=lambda: {
        "safek_issur": "strict",
        "shiur_system": "chazon_ish",
        "minhag_region": "ashkenaz",
    })
```

**Attributes:**
| Attribute | Type | Default | Description |
|-----------|------|---------|-------------|
| `world` | `str` | `"base"` | Default world for queries |
| `interpretation_precedence` | `List[str]` | `["taz", "shach"]` | Commentator priority (first = lowest) |
| `safek_resolution` | `str` | `"madrega"` | Doubt resolution strategy |
| `context` | `str` | `"lechatchila"` | Normative context |
| `policy` | `Dict[str, str]` | See above | Policy parameter overrides |

**Methods:**

```python
def to_asp_facts(self) -> str
```

Convert configuration to ASP facts for solver injection.

### MissingFact

Represents a missing OWA predicate value for an entity.

```python
@dataclass
class MissingFact:
    predicate: str
    entity: str
    question: str
    is_owa: bool = True
```

**Attributes:**
| Attribute | Type | Description |
|-----------|------|-------------|
| `predicate` | `str` | The predicate name (e.g., `"is_kosher"`) |
| `entity` | `str` | The entity argument (e.g., `"chicken"`) |
| `question` | `str` | Human-readable question to resolve the missing fact |
| `is_owa` | `bool` | True if this is an Open World Assumption predicate |

### Machloket

Represents a halachic dispute between authorities.

```python
@dataclass
class Machloket:
    topic: str
    opinions: Dict[str, str]  # world -> conclusion
    sources: Dict[str, str] = field(default_factory=dict)  # world -> makor
```

**Attributes:**
| Attribute | Type | Description |
|-----------|------|-------------|
| `topic` | `str` | The subject of disagreement |
| `opinions` | `Dict[str, str]` | Mapping of world to conclusion |
| `sources` | `Dict[str, str]` | Mapping of world to source citation |

---

## MachloketDetector Class

Detects disputes between halachic authorities (worlds).

### Constructor

```python
class MachloketDetector:
    def __init__(self, engine: HsrsEngine)
```

### find_machloket()

Find all machloket for a pattern across all worlds.

```python
def find_machloket(self, pattern: str) -> List[Machloket]
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `pattern` | `str` | ASP pattern like `"status(X, Y)"` |

**Returns:** `List[Machloket]` - List of disputes found

### find_machloket_between()

Find machloket between specific worlds.

```python
def find_machloket_between(
    self,
    pattern: str,
    worlds: List[str]
) -> List[Machloket]
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `pattern` | `str` | ASP pattern |
| `worlds` | `List[str]` | Worlds to compare |

**Returns:** `List[Machloket]` - List of disputes found

**Example:**
```python
from mistaber.engine.machloket import MachloketDetector

detector = MachloketDetector(engine)

# Find all disputes on status
disputes = detector.find_machloket("status(X, Y)")

# Find disputes between specific authorities
disputes = detector.find_machloket_between(
    "status(fish_dairy, X)",
    ["mechaber", "rema"]
)

for d in disputes:
    print(f"Topic: {d.topic}")
    for world, opinion in d.opinions.items():
        print(f"  {world}: {opinion}")
```

---

## CompletenessChecker Class

Checks if all required OWA predicates have known values.

### Constructor

```python
class CompletenessChecker:
    def __init__(self, engine: HsrsEngine)
```

### check_completeness()

```python
def check_completeness(
    self,
    query: str,
    facts: Union[Set[str], List[str]]
) -> Tuple[bool, List[MissingFact]]
```

See [check_completeness()](#check_completeness) above.

### get_questions()

Get human-readable questions for missing facts.

```python
def get_questions(
    self,
    query: str,
    facts: Union[Set[str], List[str]]
) -> List[str]
```

**Parameters:**
| Parameter | Type | Description |
|-----------|------|-------------|
| `query` | `str` | ASP atom pattern |
| `facts` | `Set[str]` or `List[str]` | Known facts |

**Returns:** `List[str]` - Question strings for missing facts

---

## Exceptions

### RuntimeError

Raised when:
- Ontology is not loaded before querying
- Engine initialization fails

### ImportError

Raised when:
- clingo is not installed
- Required dependencies are missing

---

## Module Imports

```python
# Main engine
from mistaber.engine import HsrsEngine

# Configuration
from mistaber.engine.config import EngineConfig

# Completeness checking
from mistaber.engine.completeness import CompletenessChecker, MissingFact

# Machloket detection
from mistaber.engine.machloket import MachloketDetector, Machloket
```
