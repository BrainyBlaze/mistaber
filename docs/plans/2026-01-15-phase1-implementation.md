# HSRS Phase 1: Ontology + DSL Compiler Implementation Plan

> **For Claude:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task.

**Goal:** Build the foundational ontology schema, predicate registry, and DSL compiler that validates and transforms HLL source to normalized ASP.

**Architecture:** Pure ASP ontology with sort system, canonical predicate registry in YAML enforced by Python compiler, Lark-based parser for HLL DSL with type checking, sort enforcement, normalization, and ASP emission.

**Tech Stack:** Python 3.11+, Lark (parsing), PyYAML, clingo 5.6+ (validation), pytest

---

## Prerequisites

Before starting, ensure dependencies are available:

```bash
pip install lark pyyaml clingo pytest
```

---

## Task 1: Create Directory Structure

**Files:**
- Create: `mistaber/` directory tree

**Step 1: Create all directories**

```bash
mkdir -p mistaber/ontology/schema
mkdir -p mistaber/ontology/base
mkdir -p mistaber/ontology/extensions
mkdir -p mistaber/dsl/vocabulary
mkdir -p mistaber/dsl/compiler
mkdir -p mistaber/dsl/builtins
mkdir -p mistaber/engine
mkdir -p mistaber/corpus/worlds/base
mkdir -p mistaber/corpus/yd
mkdir -p mistaber/processing
mkdir -p data
mkdir -p tests/ontology
mkdir -p tests/dsl
mkdir -p tests/engine
mkdir -p tests/integration/gold_scenarios
```

**Step 2: Create placeholder files**

```bash
touch mistaber/__init__.py
touch mistaber/ontology/__init__.py
touch mistaber/dsl/__init__.py
touch mistaber/dsl/compiler/__init__.py
touch mistaber/dsl/vocabulary/__init__.py
touch mistaber/engine/__init__.py
touch mistaber/processing/__init__.py
touch tests/__init__.py
touch tests/ontology/__init__.py
touch tests/dsl/__init__.py
touch tests/engine/__init__.py
touch tests/integration/__init__.py
touch tests/conftest.py
```

**Step 3: Commit**

```bash
git init
git add .
git commit -m "chore: initialize project directory structure"
```

---

## Task 2: Create Predicate Registry Schema

**Files:**
- Create: `mistaber/dsl/vocabulary/base.yaml`

**Step 1: Write the predicate registry**

This registry must include ALL sorts and predicates from the design document.

```yaml
# mistaber/dsl/vocabulary/base.yaml
# Canonical predicate registry for HSRS
# All predicates must be declared here with arity, sorts, and CWA/OWA flags

sorts:
  # === Physical domain sorts (Domain A) ===
  - name: food
    description: Physical food items
  - name: vessel
    description: Keilim/utensils
  - name: mixture
    description: Ta'aruvot (mixtures)
  - name: action
    description: Actions (cooking, eating, etc.)
  - name: agent
    description: People/actors
  - name: time_point
    description: Discrete time (integer hours)
  - name: location
    description: Places
  - name: quantity
    description: Amounts/measures

  # === Normative domain sorts (Domain B) ===
  - name: issue
    description: Halachic issues (basar_bechalav, etc.)
  - name: ruling
    description: Psak outcomes
  - name: rule_id
    description: Unique identifier for a rule
  - name: source_ref
    description: Citation reference
  - name: posek
    description: Halachic authorities
  - name: world
    description: Posek-world for multi-world semantics
  - name: policy
    description: Psak policy parameters

  # === Classification sorts ===
  - name: food_category
    description: Categories of food (basar, chalav, parve)
  - name: action_type
    description: Types of actions (achiila, bishul, hanaah)
  - name: issur_type
    description: Types of prohibitions (achiila, hanaah, bishul, taarovet, kli)
  - name: temp_status
    description: Temperature status (tzonen, cham, roteiach)
  - name: kli_status
    description: Vessel type status (kli_rishon, kli_sheni, kli_shlishi)
  - name: context
    description: Situational context
  - name: madrega_type
    description: Normative level (d_oraita, d_rabanan)
  - name: status_type
    description: Normative status modality (assur, mutar, chiyuv, etc.)
  - name: stringency_level
    description: Lechatchila vs bediavad
  - name: shiur_type
    description: Measurement types (k_zayit, k_beitza, shishim, noten_taam)
  - name: condition
    description: Override condition type
  - name: integer
    description: Integer values
  - name: policy_type
    description: Policy parameter types
  - name: policy_value
    description: Policy parameter values

predicates:
  # ============================================================
  # SORT MEMBERSHIP PREDICATES (CWA)
  # ============================================================

  - name: food
    arity: 1
    signature: [food]
    hebrew: מאכל
    english: "F is a food item"
    cwa: true

  - name: vessel
    arity: 1
    signature: [vessel]
    hebrew: כלי
    english: "V is a vessel"
    cwa: true

  - name: mixture
    arity: 1
    signature: [mixture]
    hebrew: תערובת
    english: "M is a mixture"
    cwa: true

  - name: world
    arity: 1
    signature: [world]
    hebrew: עולם
    english: "W is a posek-world"
    cwa: true

  - name: rule
    arity: 1
    signature: [rule_id]
    hebrew: כלל
    english: "R is a rule identifier"
    cwa: true

  - name: posek
    arity: 1
    signature: [posek]
    hebrew: פוסק
    english: "P is a halachic authority"
    cwa: true

  # ============================================================
  # FOOD CLASSIFICATION PREDICATES
  # ============================================================

  - name: food_category
    arity: 1
    signature: [food_category]
    hebrew: סוג_מאכל_קטגוריה
    english: "C is a food category"
    cwa: true

  - name: subcategory
    arity: 2
    signature: [food_category, food_category]
    hebrew: תת_קטגוריה
    english: "C1 is a subcategory of C2"
    cwa: true

  - name: food_type
    arity: 2
    signature: [food, food_category]
    hebrew: סוג_מאכל
    english: "food F is of category C"
    cwa: false
    note: "OWA - unknown classification triggers safek"

  - name: contains
    arity: 2
    signature: [mixture, food]
    hebrew: מכיל
    english: "mixture M contains food F"
    cwa: false
    note: "OWA - unknown contents triggers safek"

  - name: ratio
    arity: 2
    signature: [mixture, integer]
    hebrew: יחס
    english: "mixture M has minority:majority ratio 1:N"
    cwa: false

  # ============================================================
  # ISSUR TYPE PREDICATES
  # ============================================================

  - name: issur_type
    arity: 1
    signature: [issur_type]
    hebrew: סוג_איסור
    english: "I is a type of prohibition"
    cwa: true

  # ============================================================
  # MADREGA (NORMATIVE LEVEL) PREDICATES
  # ============================================================

  - name: madrega_type
    arity: 1
    signature: [madrega_type]
    hebrew: סוג_מדרגה
    english: "M is a normative level type"
    cwa: true

  - name: madrega
    arity: 2
    signature: [rule_id, madrega_type]
    hebrew: מדרגה
    english: "rule R has normative level M"
    cwa: true

  - name: stronger
    arity: 2
    signature: [madrega_type, madrega_type]
    hebrew: חזק_יותר
    english: "normative level M1 is stronger than M2"
    cwa: true

  # ============================================================
  # STATUS MODALITY PREDICATES
  # ============================================================

  - name: status
    arity: 1
    signature: [status_type]
    hebrew: מצב
    english: "S is a status type"
    cwa: true

  - name: stringency_level
    arity: 1
    signature: [stringency_level]
    hebrew: רמת_חומרה
    english: "L is a stringency level"
    cwa: true

  # ============================================================
  # CONTEXT PREDICATES
  # ============================================================

  - name: context_type
    arity: 1
    signature: [context]
    hebrew: סוג_הקשר
    english: "C is a context type"
    cwa: true

  - name: more_lenient_context
    arity: 2
    signature: [context, context]
    hebrew: הקשר_מיקל
    english: "context C1 is more lenient than C2"
    cwa: true

  # ============================================================
  # TEMPORAL PREDICATES
  # ============================================================

  - name: hours_since_use
    arity: 2
    signature: [vessel, integer]
    hebrew: שעות_משימוש
    english: "vessel V was last used H hours ago"
    cwa: false

  - name: temperature
    arity: 2
    signature: [food, temp_status]
    hebrew: טמפרטורה
    english: "food F is at temperature T"
    cwa: false

  - name: temp_status
    arity: 1
    signature: [temp_status]
    hebrew: מצב_טמפרטורה
    english: "T is a temperature status"
    cwa: true

  - name: ben_yomo
    arity: 1
    signature: [vessel]
    hebrew: בן_יומו
    english: "vessel V was used within 24 hours"
    cwa: false
    derived: true

  - name: eino_ben_yomo
    arity: 1
    signature: [vessel]
    hebrew: אינו_בן_יומו
    english: "vessel V was not used within 24 hours"
    cwa: false
    derived: true

  # ============================================================
  # VESSEL (KLI) PREDICATES
  # ============================================================

  - name: kli_status
    arity: 1
    signature: [kli_status]
    hebrew: מצב_כלי
    english: "K is a vessel type status"
    cwa: true

  - name: vessel_status
    arity: 2
    signature: [vessel, kli_status]
    hebrew: סטטוס_כלי
    english: "vessel V has status K"
    cwa: false

  # ============================================================
  # SHIUR (MEASUREMENT) PREDICATES
  # ============================================================

  - name: shiur_type
    arity: 1
    signature: [shiur_type]
    hebrew: סוג_שיעור
    english: "S is a measurement type"
    cwa: true

  - name: shiur
    arity: 3
    signature: [food, shiur_type, integer]
    hebrew: שיעור
    english: "food F has shiur S of amount N"
    cwa: false

  # ============================================================
  # WORLD STRUCTURE PREDICATES (CWA)
  # ============================================================

  - name: inherits
    arity: 2
    signature: [world, world]
    hebrew: יורש
    english: "world W1 inherits from world W2"
    cwa: true

  - name: scope
    arity: 2
    signature: [rule_id, world]
    hebrew: תחולה
    english: "rule R is scoped to world W"
    cwa: true

  - name: overrides
    arity: 4
    signature: [rule_id, rule_id, world, condition]
    hebrew: דוחה
    english: "rule R1 overrides R2 in world W when condition C holds"
    cwa: true

  - name: priority
    arity: 3
    signature: [world, world, world]
    hebrew: קדימות
    english: "in context of W3, world W1 has priority over W2"
    cwa: true

  - name: ancestor
    arity: 2
    signature: [world, world]
    hebrew: אב
    english: "world W1 is an ancestor of W2"
    cwa: true
    derived: true

  - name: active_in_world
    arity: 2
    signature: [rule_id, world]
    hebrew: פעיל_בעולם
    english: "rule R is active in world W"
    cwa: false
    derived: true

  - name: overridden_in
    arity: 2
    signature: [rule_id, world]
    hebrew: נדחה_ב
    english: "rule R is overridden in world W"
    cwa: false
    derived: true

  # ============================================================
  # POLICY PREDICATES
  # ============================================================

  - name: policy_type
    arity: 1
    signature: [policy_type]
    hebrew: סוג_מדיניות
    english: "P is a policy type"
    cwa: true

  - name: policy_value
    arity: 2
    signature: [policy_type, policy_value]
    hebrew: ערך_מדיניות
    english: "policy type P has value V"
    cwa: true

  - name: policy
    arity: 3
    signature: [world, policy_type, policy_value]
    hebrew: מדיניות
    english: "in world W, policy P has value V"
    cwa: true

  # ============================================================
  # SOURCE ATTRIBUTION (CWA, mandatory)
  # ============================================================

  - name: makor
    arity: 2
    signature: [rule_id, source_ref]
    hebrew: מקור
    english: "rule R has source S"
    cwa: true
    mandatory: true
    note: "Every normative rule MUST have at least one makor"

  # ============================================================
  # NORMATIVE CONCLUSIONS (OWA, derived)
  # ============================================================

  - name: forbidden
    arity: 4
    signature: [world, action_type, food, context]
    hebrew: אסור
    english: "in world W, action A on food F in context C is forbidden"
    cwa: false
    derived: true

  - name: permitted
    arity: 4
    signature: [world, action_type, food, context]
    hebrew: מותר
    english: "in world W, action A on food F in context C is permitted"
    cwa: false
    derived: true

  - name: safek
    arity: 4
    signature: [world, action_type, food, context]
    hebrew: ספק
    english: "in world W, action A on food F in context C is uncertain"
    cwa: false
    derived: true

  - name: derives
    arity: 2
    signature: [world, ruling]
    hebrew: נגזר
    english: "world W derives conclusion C"
    cwa: false
    derived: true

  - name: machloket
    arity: 3
    signature: [issue, world, world]
    hebrew: מחלוקת
    english: "there is a dispute about issue I between worlds W1 and W2"
    cwa: false
    derived: true

  # ============================================================
  # SAFEK HANDLING PREDICATES
  # ============================================================

  - name: unknown
    arity: 2
    signature: [food_category, food]
    hebrew: לא_ידוע
    english: "the property P of F is unknown"
    cwa: false
    derived: true

  - name: classification_unknown
    arity: 1
    signature: [food]
    hebrew: סיווג_לא_ידוע
    english: "the classification of food F is unknown"
    cwa: false

  - name: known_food_type
    arity: 1
    signature: [food]
    hebrew: סיווג_ידוע
    english: "food F has a known classification"
    cwa: false
    derived: true

  - name: potentially_forbidden
    arity: 4
    signature: [world, action_type, food, context]
    hebrew: אולי_אסור
    english: "action A on food F in context C might be forbidden in world W"
    cwa: false
    derived: true

  - name: safek_resolved
    arity: 4
    signature: [world, action_type, food, context]
    hebrew: ספק_נפתר
    english: "the safek for action A on food F in context C is resolved in world W"
    cwa: false
    derived: true

  - name: madrega_of_safek
    arity: 5
    signature: [world, action_type, food, context, madrega_type]
    hebrew: מדרגת_ספק
    english: "the safek for action A on food F in context C has madrega M in world W"
    cwa: false
    derived: true

# ============================================================
# ENUMERATION VALUES
# ============================================================

action_types:
  - achiila    # eating
  - bishul     # cooking
  - hanaah     # benefit

issur_types:
  - achiila    # eating prohibition
  - hanaah     # benefit prohibition
  - bishul     # cooking prohibition
  - taarovet   # mixture prohibition
  - kli        # vessel prohibition

food_categories:
  - maakhal    # food (root)
  - basar      # meat
  - chalav     # dairy
  - parve      # neutral
  - beheima    # domesticated animal
  - chaya      # wild animal
  - of         # fowl
  - dag        # fish
  - mashkeh    # liquid/beverage
  - tavlin     # spices

temp_statuses:
  - tzonen     # cold
  - cham       # hot (yad soledet)
  - roteiach   # boiling

kli_statuses:
  - kli_rishon   # first vessel (directly on fire)
  - kli_sheni    # second vessel (poured from first)
  - kli_shlishi  # third vessel (poured from second)

madrega_types:
  - d_oraita   # Torah level
  - d_rabanan  # Rabbinic level
  - minhag     # custom
  - chumra     # stringency

status_types:
  - assur      # forbidden
  - mutar      # permitted
  - chiyuv     # obligation
  - reshut     # optional
  - mitzvah    # meritorious
  - sakanah    # danger (distinct from issur)

stringency_levels:
  - lechatchila  # ab initio
  - bediavad     # post facto

shiur_types:
  - k_zayit      # olive volume
  - k_beitza     # egg volume
  - shishim      # 1:60 ratio
  - noten_taam   # taste threshold

context_types:
  - ctx_normal     # normal circumstances
  - ctx_hefsed     # significant loss
  - ctx_shaat_hadchak  # pressing circumstances

policy_types:
  - safek_issur        # How to handle uncertainty
  - shiur_system       # Which measurement system
  - minhag_region      # Regional customs
  - shaat_hadchak      # Emergency leniency
  - hefsed_merubeh     # Significant loss leniency

policy_values:
  safek_issur:
    - strict           # l'chumra
    - lenient          # l'kula (for d'rabanan)
  shiur_system:
    - chazon_ish
    - rav_chaim_naeh
  minhag_region:
    - ashkenaz
    - sepharad
    - teiman
  shaat_hadchak:
    - applies
    - not_applies
  hefsed_merubeh:
    - applies
    - not_applies
```

**Step 2: Commit**

```bash
git add mistaber/dsl/vocabulary/base.yaml
git commit -m "feat: add canonical predicate registry with all sorts and predicates"
```

---

## Task 3: Create Registry Loader

**Files:**
- Create: `mistaber/dsl/vocabulary/registry.py`
- Create: `tests/dsl/test_registry.py`

**Step 1: Write the failing test**

```python
# tests/dsl/test_registry.py
import pytest
from mistaber.dsl.vocabulary.registry import PredicateRegistry

def test_load_registry():
    registry = PredicateRegistry.load()
    assert registry is not None
    assert len(registry.predicates) > 0

def test_get_predicate():
    registry = PredicateRegistry.load()
    pred = registry.get_predicate("food_type")
    assert pred is not None
    assert pred.arity == 2
    assert pred.signature == ["food", "food_category"]
    assert pred.cwa is False

def test_get_nonexistent_predicate():
    registry = PredicateRegistry.load()
    pred = registry.get_predicate("nonexistent")
    assert pred is None

def test_validate_arity_correct():
    registry = PredicateRegistry.load()
    assert registry.validate_arity("food_type", 2) is True

def test_validate_arity_incorrect():
    registry = PredicateRegistry.load()
    assert registry.validate_arity("food_type", 1) is False

def test_is_cwa():
    registry = PredicateRegistry.load()
    assert registry.is_cwa("food") is True
    assert registry.is_cwa("food_type") is False

def test_get_sorts():
    registry = PredicateRegistry.load()
    sorts = registry.get_sorts()
    assert "food" in sorts
    assert "world" in sorts
    assert "mixture" in sorts
    assert "action" in sorts
    assert "agent" in sorts
    assert "posek" in sorts
    assert "policy" in sorts

def test_is_valid_sort():
    registry = PredicateRegistry.load()
    assert registry.is_valid_sort("food") is True
    assert registry.is_valid_sort("world") is True
    assert registry.is_valid_sort("invalid_sort") is False

def test_get_signature():
    registry = PredicateRegistry.load()
    sig = registry.get_signature("food_type")
    assert sig == ["food", "food_category"]

def test_validate_sorts_correct():
    registry = PredicateRegistry.load()
    # food_type(F, C) where F:food, C:food_category
    # Using known sorts
    assert registry.validate_sorts("food_type", ["food", "food_category"]) is True

def test_validate_sorts_incorrect():
    registry = PredicateRegistry.load()
    # food_type expects [food, food_category] not [world, food_category]
    assert registry.validate_sorts("food_type", ["world", "food_category"]) is False
```

**Step 2: Run test to verify it fails**

```bash
pytest tests/dsl/test_registry.py -v
```

Expected: FAIL with "ModuleNotFoundError: No module named 'core.dsl.vocabulary.registry'"

**Step 3: Write the implementation**

```python
# mistaber/dsl/vocabulary/registry.py
"""
Predicate registry loader and validator.
Loads the canonical predicate definitions from base.yaml.
"""
from dataclasses import dataclass
from pathlib import Path
from typing import Optional
import yaml


@dataclass
class Predicate:
    """A predicate definition from the registry."""
    name: str
    arity: int
    signature: list[str]
    hebrew: str
    english: str
    cwa: bool
    mandatory: bool = False
    derived: bool = False
    note: Optional[str] = None


@dataclass
class Sort:
    """A sort definition from the registry."""
    name: str
    description: str


class PredicateRegistry:
    """
    Registry of all valid predicates with their signatures and properties.
    Used by the DSL compiler for validation.
    """

    def __init__(
        self,
        predicates: dict[str, Predicate],
        sorts: dict[str, Sort],
        action_types: list[str],
        issur_types: list[str],
        food_categories: list[str],
        temp_statuses: list[str],
        kli_statuses: list[str],
        madrega_types: list[str],
        status_types: list[str],
        stringency_levels: list[str],
        shiur_types: list[str],
        context_types: list[str],
        policy_types: list[str],
        policy_values: dict[str, list[str]],
    ):
        self.predicates = predicates
        self.sorts = sorts
        self.action_types = action_types
        self.issur_types = issur_types
        self.food_categories = food_categories
        self.temp_statuses = temp_statuses
        self.kli_statuses = kli_statuses
        self.madrega_types = madrega_types
        self.status_types = status_types
        self.stringency_levels = stringency_levels
        self.shiur_types = shiur_types
        self.context_types = context_types
        self.policy_types = policy_types
        self.policy_values = policy_values

    @classmethod
    def load(cls, path: Optional[Path] = None) -> "PredicateRegistry":
        """Load the registry from YAML file."""
        if path is None:
            path = Path(__file__).parent / "base.yaml"

        with open(path) as f:
            data = yaml.safe_load(f)

        # Parse sorts
        sorts = {}
        for s in data.get("sorts", []):
            sorts[s["name"]] = Sort(
                name=s["name"],
                description=s["description"]
            )

        # Parse predicates
        predicates = {}
        for p in data.get("predicates", []):
            predicates[p["name"]] = Predicate(
                name=p["name"],
                arity=p["arity"],
                signature=p["signature"],
                hebrew=p["hebrew"],
                english=p["english"],
                cwa=p.get("cwa", True),
                mandatory=p.get("mandatory", False),
                derived=p.get("derived", False),
                note=p.get("note"),
            )

        return cls(
            predicates=predicates,
            sorts=sorts,
            action_types=data.get("action_types", []),
            issur_types=data.get("issur_types", []),
            food_categories=data.get("food_categories", []),
            temp_statuses=data.get("temp_statuses", []),
            kli_statuses=data.get("kli_statuses", []),
            madrega_types=data.get("madrega_types", []),
            status_types=data.get("status_types", []),
            stringency_levels=data.get("stringency_levels", []),
            shiur_types=data.get("shiur_types", []),
            context_types=data.get("context_types", []),
            policy_types=data.get("policy_types", []),
            policy_values=data.get("policy_values", {}),
        )

    def get_predicate(self, name: str) -> Optional[Predicate]:
        """Get a predicate by name."""
        return self.predicates.get(name)

    def validate_arity(self, name: str, arity: int) -> bool:
        """Check if a predicate has the expected arity."""
        pred = self.get_predicate(name)
        if pred is None:
            return False
        return pred.arity == arity

    def is_cwa(self, name: str) -> bool:
        """Check if a predicate is closed-world assumption."""
        pred = self.get_predicate(name)
        if pred is None:
            return False
        return pred.cwa

    def is_owa(self, name: str) -> bool:
        """Check if a predicate is open-world assumption."""
        return not self.is_cwa(name)

    def get_sorts(self) -> list[str]:
        """Get all sort names."""
        return list(self.sorts.keys())

    def is_valid_sort(self, name: str) -> bool:
        """Check if a sort name is valid."""
        return name in self.sorts

    def get_signature(self, name: str) -> Optional[list[str]]:
        """Get the signature (sort list) for a predicate."""
        pred = self.get_predicate(name)
        if pred is None:
            return None
        return pred.signature

    def validate_sorts(self, pred_name: str, arg_sorts: list[str]) -> bool:
        """
        Check if argument sorts match predicate signature.
        Returns True if the sorts are compatible.
        """
        expected_sig = self.get_signature(pred_name)
        if expected_sig is None:
            return False
        if len(arg_sorts) != len(expected_sig):
            return False
        for arg_sort, expected_sort in zip(arg_sorts, expected_sig):
            if arg_sort != expected_sort:
                return False
        return True

    def is_mandatory(self, name: str) -> bool:
        """Check if a predicate is mandatory (must have at least one fact)."""
        pred = self.get_predicate(name)
        if pred is None:
            return False
        return pred.mandatory

    def is_derived(self, name: str) -> bool:
        """Check if a predicate is derived (computed, not asserted)."""
        pred = self.get_predicate(name)
        if pred is None:
            return False
        return pred.derived

    def get_enum_values(self, enum_name: str) -> list[str]:
        """Get values for an enumeration type."""
        enum_map = {
            "action_type": self.action_types,
            "issur_type": self.issur_types,
            "food_category": self.food_categories,
            "temp_status": self.temp_statuses,
            "kli_status": self.kli_statuses,
            "madrega_type": self.madrega_types,
            "status_type": self.status_types,
            "stringency_level": self.stringency_levels,
            "shiur_type": self.shiur_types,
            "context": self.context_types,
            "policy_type": self.policy_types,
        }
        return enum_map.get(enum_name, [])
```

**Step 4: Create __init__.py for vocabulary**

```python
# mistaber/dsl/vocabulary/__init__.py
from .registry import PredicateRegistry, Predicate, Sort

__all__ = ["PredicateRegistry", "Predicate", "Sort"]
```

**Step 5: Run test to verify it passes**

```bash
pytest tests/dsl/test_registry.py -v
```

Expected: All tests PASS

**Step 6: Commit**

```bash
git add mistaber/dsl/vocabulary/registry.py mistaber/dsl/vocabulary/__init__.py tests/dsl/test_registry.py
git commit -m "feat: add predicate registry loader with sort validation"
```

---

## Task 4: Create HLL Grammar

**Files:**
- Create: `mistaber/dsl/grammar.lark`

**Step 1: Write the Lark grammar**

```lark
// mistaber/dsl/grammar.lark
// HLL (Halachic Logic Language) Grammar
// Compiles to normalized ASP

start: (directive | rule | fact | comment)*

// Directives
directive: world_directive
         | rule_directive
         | makor_directive
         | madrega_directive

world_directive: "@world" "(" IDENTIFIER ")"
rule_directive: "@rule" "(" IDENTIFIER ")"
makor_directive: "@makor" "(" source_list ")"
madrega_directive: "@madrega" "(" IDENTIFIER ")"

source_list: "[" source ("," source)* "]"
source: IDENTIFIER "(" STRING ")"

// Rules and facts
rule: head ":-" body "."
fact: head "."

head: atom
body: literal ("," literal)*

literal: atom
       | "not" atom

atom: IDENTIFIER "(" term_list ")"
    | IDENTIFIER "(" ")"
    | IDENTIFIER

term_list: term ("," term)*

term: IDENTIFIER
    | STRING
    | NUMBER
    | variable

variable: UPPER_IDENTIFIER

// Comments
comment: "%" /[^\n]*/

// Terminals
IDENTIFIER: /[a-z_][a-zA-Z0-9_]*/
UPPER_IDENTIFIER: /[A-Z][a-zA-Z0-9_]*/
STRING: "\"" /[^"]*/ "\""
NUMBER: /[0-9]+/

%import common.WS
%ignore WS
%ignore comment
```

**Step 2: Commit**

```bash
git add mistaber/dsl/grammar.lark
git commit -m "feat: add HLL grammar specification"
```

---

## Task 5: Create HLL Parser

**Files:**
- Create: `mistaber/dsl/compiler/parser.py`
- Create: `tests/dsl/test_parser.py`

**Step 1: Write the failing test**

```python
# tests/dsl/test_parser.py
import pytest
from mistaber.dsl.compiler.parser import HLLParser, ParseError

def test_parse_simple_fact():
    parser = HLLParser()
    result = parser.parse("food(chicken).")
    assert result is not None
    assert len(result.facts) == 1
    assert result.facts[0].predicate == "food"
    assert result.facts[0].args == ["chicken"]

def test_parse_rule():
    parser = HLLParser()
    source = "forbidden(W, achiila, F, C) :- food_type(F, basar)."
    result = parser.parse(source)
    assert len(result.rules) == 1
    assert result.rules[0].head.predicate == "forbidden"

def test_parse_world_directive():
    parser = HLLParser()
    source = "@world(rema)\nfood(chicken)."
    result = parser.parse(source)
    assert result.world == "rema"

def test_parse_rule_directive():
    parser = HLLParser()
    source = "@rule(r_test)\nfood(chicken)."
    result = parser.parse(source)
    assert result.rule_id == "r_test"

def test_parse_makor_directive():
    parser = HLLParser()
    source = '@makor([sa("yd:87:1"), gemara("chulin:115b")])\nfood(chicken).'
    result = parser.parse(source)
    assert len(result.sources) == 2
    assert result.sources[0] == ("sa", "yd:87:1")
    assert result.sources[1] == ("gemara", "chulin:115b")

def test_parse_madrega_directive():
    parser = HLLParser()
    source = "@madrega(d_oraita)\nfood(chicken)."
    result = parser.parse(source)
    assert result.madrega == "d_oraita"

def test_parse_negation():
    parser = HLLParser()
    source = "permitted(W, A, F, C) :- not forbidden(W, A, F, C)."
    result = parser.parse(source)
    assert len(result.rules) == 1
    assert result.rules[0].body[0].negated is True

def test_parse_invalid_syntax():
    parser = HLLParser()
    with pytest.raises(ParseError):
        parser.parse("invalid syntax here")
```

**Step 2: Run test to verify it fails**

```bash
pytest tests/dsl/test_parser.py -v
```

Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write the implementation**

```python
# mistaber/dsl/compiler/parser.py
"""
HLL (Halachic Logic Language) Parser.
Parses HLL source into an AST for further processing.
"""
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional
from lark import Lark, Transformer, v_args, UnexpectedInput


class ParseError(Exception):
    """Raised when parsing fails."""
    pass


@dataclass
class Atom:
    """An atomic formula."""
    predicate: str
    args: list[str] = field(default_factory=list)
    negated: bool = False


@dataclass
class Fact:
    """A ground fact."""
    predicate: str
    args: list[str] = field(default_factory=list)


@dataclass
class Rule:
    """A rule with head and body."""
    head: Atom
    body: list[Atom] = field(default_factory=list)


@dataclass
class ParseResult:
    """Result of parsing an HLL source file."""
    facts: list[Fact] = field(default_factory=list)
    rules: list[Rule] = field(default_factory=list)
    world: Optional[str] = None
    rule_id: Optional[str] = None
    sources: list[tuple[str, str]] = field(default_factory=list)
    madrega: Optional[str] = None


class HLLTransformer(Transformer):
    """Transform parse tree to AST."""

    def __init__(self):
        super().__init__()
        self.result = ParseResult()

    def start(self, items):
        return self.result

    def world_directive(self, items):
        self.result.world = str(items[0])

    def rule_directive(self, items):
        self.result.rule_id = str(items[0])

    def makor_directive(self, items):
        # items[0] is the source_list
        pass

    def source_list(self, items):
        for item in items:
            if isinstance(item, tuple):
                self.result.sources.append(item)

    def source(self, items):
        source_type = str(items[0])
        source_ref = str(items[1]).strip('"')
        self.result.sources.append((source_type, source_ref))
        return (source_type, source_ref)

    def madrega_directive(self, items):
        self.result.madrega = str(items[0])

    def fact(self, items):
        head = items[0]
        self.result.facts.append(Fact(
            predicate=head.predicate,
            args=head.args
        ))

    def rule(self, items):
        head = items[0]
        body = items[1] if len(items) > 1 else []
        self.result.rules.append(Rule(head=head, body=body))

    def head(self, items):
        return items[0]

    def body(self, items):
        return list(items)

    def literal(self, items):
        if len(items) == 1:
            return items[0]
        # Negated literal
        atom = items[0]
        atom.negated = True
        return atom

    def atom(self, items):
        if len(items) == 0:
            return Atom(predicate="")
        predicate = str(items[0])
        args = []
        if len(items) > 1 and items[1] is not None:
            args = items[1]
        return Atom(predicate=predicate, args=args)

    def term_list(self, items):
        return [str(item) for item in items]

    def term(self, items):
        return str(items[0])

    def variable(self, items):
        return str(items[0])

    def IDENTIFIER(self, token):
        return str(token)

    def UPPER_IDENTIFIER(self, token):
        return str(token)

    def STRING(self, token):
        return str(token)

    def NUMBER(self, token):
        return str(token)


class HLLParser:
    """Parser for HLL source code."""

    def __init__(self):
        grammar_path = Path(__file__).parent.parent / "grammar.lark"
        with open(grammar_path) as f:
            grammar = f.read()
        self.parser = Lark(grammar, start="start", parser="lalr")

    def parse(self, source: str) -> ParseResult:
        """Parse HLL source code into an AST."""
        try:
            tree = self.parser.parse(source)
            transformer = HLLTransformer()
            return transformer.transform(tree)
        except UnexpectedInput as e:
            raise ParseError(f"Parse error at line {e.line}, column {e.column}: {e}")
```

**Step 4: Run test to verify it passes**

```bash
pytest tests/dsl/test_parser.py -v
```

Expected: All tests PASS

**Step 5: Commit**

```bash
git add mistaber/dsl/compiler/parser.py tests/dsl/test_parser.py
git commit -m "feat: add HLL parser"
```

---

## Task 6: Create Type Checker with Sort Enforcement

**Files:**
- Create: `mistaber/dsl/compiler/type_checker.py`
- Create: `tests/dsl/test_type_checker.py`

**Step 1: Write the failing test**

```python
# tests/dsl/test_type_checker.py
import pytest
from mistaber.dsl.compiler.parser import HLLParser
from mistaber.dsl.compiler.type_checker import TypeChecker, TypeCheckError

@pytest.fixture
def checker():
    return TypeChecker()

@pytest.fixture
def parser():
    return HLLParser()

def test_valid_predicate(checker, parser):
    result = parser.parse("food(chicken).")
    errors = checker.check(result)
    assert len(errors) == 0

def test_undeclared_predicate(checker, parser):
    result = parser.parse("undefined_predicate(x).")
    errors = checker.check(result)
    assert len(errors) == 1
    assert "undeclared predicate" in errors[0].message.lower()

def test_arity_mismatch(checker, parser):
    result = parser.parse("food_type(chicken).")  # Should be arity 2
    errors = checker.check(result)
    assert len(errors) == 1
    assert "arity" in errors[0].message.lower()

def test_missing_makor_for_normative_rule(checker, parser):
    source = """
    @world(base)
    @rule(r_test)
    forbidden(W, achiila, F, ctx_normal) :- food_type(F, basar).
    """
    result = parser.parse(source)
    errors = checker.check(result)
    assert len(errors) == 1
    assert "makor" in errors[0].message.lower()

def test_valid_normative_rule_with_makor(checker, parser):
    source = '''
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    forbidden(W, achiila, F, ctx_normal) :- food_type(F, basar).
    '''
    result = parser.parse(source)
    errors = checker.check(result)
    assert len(errors) == 0

def test_warn_owa_with_negation(checker, parser):
    source = """
    permitted(W, A, F, C) :- not food_type(F, basar).
    """
    result = parser.parse(source)
    errors = checker.check(result)
    # Should have a warning about OWA predicate with negation
    warnings = [e for e in errors if e.severity == "warning"]
    assert len(warnings) >= 1

def test_valid_enumeration_value(checker, parser):
    # achiila is a valid action_type
    source = '''
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    forbidden(W, achiila, F, ctx_normal) :- food_type(F, basar).
    '''
    result = parser.parse(source)
    errors = checker.check(result)
    errors_only = [e for e in errors if e.severity == "error"]
    assert len(errors_only) == 0

def test_invalid_madrega_value(checker, parser):
    source = '''
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    @madrega(invalid_level)
    forbidden(W, achiila, F, ctx_normal) :- food(F).
    '''
    result = parser.parse(source)
    errors = checker.check(result)
    errors_only = [e for e in errors if e.severity == "error"]
    assert any("madrega" in e.message.lower() for e in errors_only)
```

**Step 2: Run test to verify it fails**

```bash
pytest tests/dsl/test_type_checker.py -v
```

Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write the implementation**

```python
# mistaber/dsl/compiler/type_checker.py
"""
Type checker for HLL.
Validates predicates against the registry, including sort enforcement.
"""
from dataclasses import dataclass
from typing import Literal
from mistaber.dsl.vocabulary.registry import PredicateRegistry
from mistaber.dsl.compiler.parser import ParseResult, Atom


@dataclass
class TypeCheckError:
    """A type checking error or warning."""
    message: str
    severity: Literal["error", "warning"]
    predicate: str = ""
    line: int = 0


class TypeChecker:
    """
    Type checker for HLL programs.
    Validates against the predicate registry.

    Checks performed:
    1. Predicate is declared in registry
    2. Arity matches declaration
    3. Sort constraints are satisfied
    4. Normative rules have makor
    5. OWA predicates with negation generate warnings
    6. Enumeration values are valid
    """

    # Predicates that indicate normative rules
    NORMATIVE_PREDICATES = {"forbidden", "permitted", "safek"}

    def __init__(self, registry: PredicateRegistry = None):
        self.registry = registry or PredicateRegistry.load()

    def check(self, ast: ParseResult) -> list[TypeCheckError]:
        """Check an HLL AST for type errors."""
        errors = []

        # Check madrega directive if present
        if ast.madrega:
            if ast.madrega not in self.registry.madrega_types:
                errors.append(TypeCheckError(
                    message=f"Invalid madrega value: '{ast.madrega}'. Valid values: {self.registry.madrega_types}",
                    severity="error"
                ))

        # Check all facts
        for fact in ast.facts:
            errors.extend(self._check_atom(Atom(
                predicate=fact.predicate,
                args=fact.args
            )))

        # Check all rules
        has_normative_rule = False
        for rule in ast.rules:
            errors.extend(self._check_atom(rule.head))
            if rule.head.predicate in self.NORMATIVE_PREDICATES:
                has_normative_rule = True
            for lit in rule.body:
                errors.extend(self._check_atom(lit))
                # Warn about OWA predicates with negation
                if lit.negated and self.registry.is_owa(lit.predicate):
                    errors.append(TypeCheckError(
                        message=f"Using negation on OWA predicate '{lit.predicate}' may cause unsafe permissiveness",
                        severity="warning",
                        predicate=lit.predicate
                    ))

        # Check makor requirement for normative rules
        if has_normative_rule and len(ast.sources) == 0:
            errors.append(TypeCheckError(
                message="Normative rules require @makor directive with source citations",
                severity="error"
            ))

        return errors

    def _check_atom(self, atom: Atom) -> list[TypeCheckError]:
        """Check a single atom."""
        errors = []

        # Check if predicate is declared
        pred = self.registry.get_predicate(atom.predicate)
        if pred is None:
            errors.append(TypeCheckError(
                message=f"Undeclared predicate: '{atom.predicate}'",
                severity="error",
                predicate=atom.predicate
            ))
            return errors

        # Check arity
        if len(atom.args) != pred.arity:
            errors.append(TypeCheckError(
                message=f"Arity mismatch for '{atom.predicate}': expected {pred.arity}, got {len(atom.args)}",
                severity="error",
                predicate=atom.predicate
            ))
            return errors

        # Check enumeration values for known positions
        errors.extend(self._check_enum_args(atom, pred))

        return errors

    def _check_enum_args(self, atom: Atom, pred) -> list[TypeCheckError]:
        """Check that arguments at enum positions have valid values."""
        errors = []

        # Map sort names to their enum lists
        enum_sorts = {
            "action_type": self.registry.action_types,
            "issur_type": self.registry.issur_types,
            "food_category": self.registry.food_categories,
            "temp_status": self.registry.temp_statuses,
            "kli_status": self.registry.kli_statuses,
            "madrega_type": self.registry.madrega_types,
            "status_type": self.registry.status_types,
            "stringency_level": self.registry.stringency_levels,
            "shiur_type": self.registry.shiur_types,
            "context": self.registry.context_types,
            "policy_type": self.registry.policy_types,
        }

        for i, (arg, sort) in enumerate(zip(atom.args, pred.signature)):
            # Skip variables (uppercase)
            if arg and arg[0].isupper():
                continue
            # Skip strings
            if arg and arg.startswith('"'):
                continue

            # Check if this sort has enum values
            if sort in enum_sorts:
                valid_values = enum_sorts[sort]
                if arg not in valid_values:
                    errors.append(TypeCheckError(
                        message=f"Invalid value '{arg}' for {sort} in '{atom.predicate}'. Valid values: {valid_values}",
                        severity="error",
                        predicate=atom.predicate
                    ))

        return errors


class TypeCheckException(Exception):
    """Raised when type checking fails with errors."""
    def __init__(self, errors: list[TypeCheckError]):
        self.errors = errors
        messages = [e.message for e in errors if e.severity == "error"]
        super().__init__(f"Type check failed with {len(messages)} error(s): {'; '.join(messages)}")
```

**Step 4: Run test to verify it passes**

```bash
pytest tests/dsl/test_type_checker.py -v
```

Expected: All tests PASS

**Step 5: Commit**

```bash
git add mistaber/dsl/compiler/type_checker.py tests/dsl/test_type_checker.py
git commit -m "feat: add HLL type checker with sort enforcement"
```

---

## Task 7: Create DSL Normalizer

**Files:**
- Create: `mistaber/dsl/compiler/normalizer.py`
- Create: `tests/dsl/test_normalizer.py`

**Step 1: Write the failing test**

```python
# tests/dsl/test_normalizer.py
import pytest
from mistaber.dsl.compiler.parser import HLLParser, Atom, Fact, Rule
from mistaber.dsl.compiler.normalizer import Normalizer

@pytest.fixture
def parser():
    return HLLParser()

@pytest.fixture
def normalizer():
    return Normalizer()

def test_normalize_issur_to_forbidden(normalizer, parser):
    """issur(achiila, X) -> forbidden(W, achiila, X, Ctx)"""
    result = parser.parse("issur(achiila, chicken).")
    normalized = normalizer.normalize(result)
    # Should have expanded issur to forbidden
    assert len(normalized.facts) == 1
    assert normalized.facts[0].predicate == "forbidden"
    assert len(normalized.facts[0].args) == 4  # W, action, food, ctx

def test_normalize_mutar_to_permitted(normalizer, parser):
    """mutar(achiila, X) -> permitted(W, achiila, X, Ctx)"""
    result = parser.parse("mutar(achiila, chicken).")
    normalized = normalizer.normalize(result)
    assert len(normalized.facts) == 1
    assert normalized.facts[0].predicate == "permitted"

def test_normalize_basar_to_food_type(normalizer, parser):
    """basar(X) -> food_type(X, basar)"""
    result = parser.parse("basar(chicken).")
    normalized = normalizer.normalize(result)
    assert len(normalized.facts) == 1
    assert normalized.facts[0].predicate == "food_type"
    assert normalized.facts[0].args == ["chicken", "basar"]

def test_normalize_chalav_to_food_type(normalizer, parser):
    """chalav(X) -> food_type(X, chalav)"""
    result = parser.parse("chalav(milk).")
    normalized = normalizer.normalize(result)
    assert normalized.facts[0].predicate == "food_type"
    assert normalized.facts[0].args == ["milk", "chalav"]

def test_normalize_parve_to_food_type(normalizer, parser):
    """parve(X) -> food_type(X, parve)"""
    result = parser.parse("parve(vegetables).")
    normalized = normalizer.normalize(result)
    assert normalized.facts[0].predicate == "food_type"
    assert normalized.facts[0].args == ["vegetables", "parve"]

def test_no_normalization_for_standard_predicates(normalizer, parser):
    """Standard predicates pass through unchanged"""
    result = parser.parse("food(chicken).")
    normalized = normalizer.normalize(result)
    assert len(normalized.facts) == 1
    assert normalized.facts[0].predicate == "food"
    assert normalized.facts[0].args == ["chicken"]

def test_normalize_rule_body(normalizer, parser):
    """Normalization applies to rule bodies too"""
    source = "forbidden(W, achiila, F, C) :- basar(F)."
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    assert len(normalized.rules) == 1
    # Body should have food_type(F, basar) instead of basar(F)
    assert normalized.rules[0].body[0].predicate == "food_type"
```

**Step 2: Run test to verify it fails**

```bash
pytest tests/dsl/test_normalizer.py -v
```

Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write the implementation**

```python
# mistaber/dsl/compiler/normalizer.py
"""
HLL Normalizer.
Transforms surface syntax to normalized ASP predicates.

Surface forms (Hebrew-friendly):
  - issur(action, X) -> forbidden(W, action, X, Ctx)
  - mutar(action, X) -> permitted(W, action, X, Ctx)
  - basar(X) -> food_type(X, basar)
  - chalav(X) -> food_type(X, chalav)
  - parve(X) -> food_type(X, parve)
  - ta'arovet(X, Y) -> mixture(M), contains(M, X), contains(M, Y)
"""
from dataclasses import dataclass, field
from copy import deepcopy
from mistaber.dsl.compiler.parser import ParseResult, Fact, Rule, Atom


class Normalizer:
    """
    Normalizes HLL surface syntax to canonical ASP predicates.
    """

    # Surface predicates that expand to food_type/2
    FOOD_TYPE_SHORTCUTS = {
        "basar": "basar",
        "chalav": "chalav",
        "parve": "parve",
        "beheima": "beheima",
        "chaya": "chaya",
        "of": "of",
        "dag": "dag",
        "mashkeh": "mashkeh",
        "tavlin": "tavlin",
    }

    def normalize(self, ast: ParseResult) -> ParseResult:
        """
        Normalize an HLL AST by expanding surface syntax.
        Returns a new ParseResult with normalized predicates.
        """
        result = ParseResult(
            world=ast.world,
            rule_id=ast.rule_id,
            sources=list(ast.sources),
            madrega=ast.madrega,
        )

        # Normalize facts
        for fact in ast.facts:
            normalized_facts = self._normalize_fact(fact, ast.world)
            result.facts.extend(normalized_facts)

        # Normalize rules
        for rule in ast.rules:
            normalized_rule = self._normalize_rule(rule, ast.world)
            result.rules.append(normalized_rule)

        return result

    def _normalize_fact(self, fact: Fact, world: str = None) -> list[Fact]:
        """Normalize a single fact, potentially expanding to multiple facts."""
        # Check for food type shortcuts
        if fact.predicate in self.FOOD_TYPE_SHORTCUTS:
            category = self.FOOD_TYPE_SHORTCUTS[fact.predicate]
            if len(fact.args) == 1:
                return [Fact(
                    predicate="food_type",
                    args=[fact.args[0], category]
                )]

        # Check for issur/mutar shortcuts
        if fact.predicate == "issur" and len(fact.args) == 2:
            # issur(action, food) -> forbidden(W, action, food, ctx_normal)
            w = world if world else "W"
            return [Fact(
                predicate="forbidden",
                args=[w, fact.args[0], fact.args[1], "ctx_normal"]
            )]

        if fact.predicate == "mutar" and len(fact.args) == 2:
            # mutar(action, food) -> permitted(W, action, food, ctx_normal)
            w = world if world else "W"
            return [Fact(
                predicate="permitted",
                args=[w, fact.args[0], fact.args[1], "ctx_normal"]
            )]

        # No normalization needed
        return [fact]

    def _normalize_rule(self, rule: Rule, world: str = None) -> Rule:
        """Normalize a rule's head and body."""
        # Normalize head
        normalized_head = self._normalize_atom(rule.head, world)

        # Normalize body
        normalized_body = []
        for lit in rule.body:
            normalized_body.append(self._normalize_atom(lit, world))

        return Rule(head=normalized_head, body=normalized_body)

    def _normalize_atom(self, atom: Atom, world: str = None) -> Atom:
        """Normalize a single atom."""
        # Check for food type shortcuts
        if atom.predicate in self.FOOD_TYPE_SHORTCUTS:
            category = self.FOOD_TYPE_SHORTCUTS[atom.predicate]
            if len(atom.args) == 1:
                return Atom(
                    predicate="food_type",
                    args=[atom.args[0], category],
                    negated=atom.negated
                )

        # Check for issur/mutar shortcuts
        if atom.predicate == "issur" and len(atom.args) == 2:
            w = world if world else "W"
            return Atom(
                predicate="forbidden",
                args=[w, atom.args[0], atom.args[1], "ctx_normal"],
                negated=atom.negated
            )

        if atom.predicate == "mutar" and len(atom.args) == 2:
            w = world if world else "W"
            return Atom(
                predicate="permitted",
                args=[w, atom.args[0], atom.args[1], "ctx_normal"],
                negated=atom.negated
            )

        # No normalization needed
        return atom
```

**Step 4: Run test to verify it passes**

```bash
pytest tests/dsl/test_normalizer.py -v
```

Expected: All tests PASS

**Step 5: Commit**

```bash
git add mistaber/dsl/compiler/normalizer.py tests/dsl/test_normalizer.py
git commit -m "feat: add HLL normalizer for surface syntax expansion"
```

---

## Task 8: Create ASP Emitter

**Files:**
- Create: `mistaber/dsl/compiler/emitter.py`
- Create: `tests/dsl/test_emitter.py`

**Step 1: Write the failing test**

```python
# tests/dsl/test_emitter.py
import pytest
from mistaber.dsl.compiler.parser import HLLParser
from mistaber.dsl.compiler.normalizer import Normalizer
from mistaber.dsl.compiler.emitter import ASPEmitter

@pytest.fixture
def parser():
    return HLLParser()

@pytest.fixture
def normalizer():
    return Normalizer()

@pytest.fixture
def emitter():
    return ASPEmitter()

def test_emit_simple_fact(parser, normalizer, emitter):
    result = parser.parse("food(chicken).")
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    assert "food(chicken)." in asp

def test_emit_rule(parser, normalizer, emitter):
    result = parser.parse("ben_yomo(V) :- vessel(V), hours_since_use(V, H).")
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    assert "ben_yomo(V) :-" in asp
    assert "vessel(V)" in asp
    assert "hours_since_use(V, H)" in asp

def test_emit_negation(parser, normalizer, emitter):
    result = parser.parse("permitted(W, A, F, C) :- not forbidden(W, A, F, C).")
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    assert "not forbidden(W, A, F, C)" in asp

def test_emit_with_world_generates_scope(parser, normalizer, emitter):
    source = """
    @world(rema)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    food(chicken).
    """
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    assert "rule(r_test)." in asp
    assert "scope(r_test, rema)." in asp
    assert 'makor(r_test, sa("yd:87:1")).' in asp

def test_emit_trace_rule_annotation(parser, normalizer, emitter):
    source = """
    @world(base)
    @rule(r_basar)
    @makor([sa("yd:87:1")])
    forbidden(W, achiila, M, ctx_normal) :- mixture(M), food_type(F, basar).
    """
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    # Should include xclingo2 trace annotation
    assert "%!trace_rule" in asp

def test_emit_madrega(parser, normalizer, emitter):
    source = """
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    @madrega(d_oraita)
    food(chicken).
    """
    result = parser.parse(source)
    normalized = normalizer.normalize(result)
    asp = emitter.emit(normalized)
    assert "madrega(r_test, d_oraita)." in asp
```

**Step 2: Run test to verify it fails**

```bash
pytest tests/dsl/test_emitter.py -v
```

Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write the implementation**

```python
# mistaber/dsl/compiler/emitter.py
"""
ASP Emitter for HLL.
Transforms HLL AST to normalized ASP code.
"""
from mistaber.dsl.compiler.parser import ParseResult, Rule, Fact, Atom


class ASPEmitter:
    """
    Emits ASP code from HLL AST.
    Handles world scoping, makor metadata, and xclingo2 annotations.
    """

    def emit(self, ast: ParseResult) -> str:
        """Emit ASP code from HLL AST."""
        lines = []

        # Header comment
        if ast.world:
            lines.append(f"% World: {ast.world}")
        if ast.rule_id:
            lines.append(f"% Rule ID: {ast.rule_id}")
        lines.append("")

        # Emit rule metadata if present
        if ast.rule_id:
            lines.append(f"rule({ast.rule_id}).")

            if ast.world:
                lines.append(f"scope({ast.rule_id}, {ast.world}).")

            for source_type, source_ref in ast.sources:
                lines.append(f'makor({ast.rule_id}, {source_type}("{source_ref}")).')

            if ast.madrega:
                lines.append(f"madrega({ast.rule_id}, {ast.madrega}).")

            lines.append("")

        # Emit facts
        for fact in ast.facts:
            lines.append(self._emit_fact(fact))

        # Emit rules
        for rule in ast.rules:
            # Add trace annotation for xclingo2
            if ast.rule_id:
                trace_msg = self._generate_trace_message(rule, ast.rule_id)
                lines.append(f'%!trace_rule {{"{trace_msg}"}}')
            lines.append(self._emit_rule(rule))

        return "\n".join(lines)

    def _emit_fact(self, fact: Fact) -> str:
        """Emit a single fact."""
        if fact.args:
            args_str = ", ".join(fact.args)
            return f"{fact.predicate}({args_str})."
        return f"{fact.predicate}."

    def _emit_rule(self, rule: Rule) -> str:
        """Emit a single rule."""
        head = self._emit_atom(rule.head)
        if not rule.body:
            return f"{head}."

        body_parts = [self._emit_atom(lit) for lit in rule.body]
        body = ", ".join(body_parts)
        return f"{head} :- {body}."

    def _emit_atom(self, atom: Atom) -> str:
        """Emit a single atom."""
        prefix = "not " if atom.negated else ""
        if atom.args:
            args_str = ", ".join(atom.args)
            return f"{prefix}{atom.predicate}({args_str})"
        return f"{prefix}{atom.predicate}"

    def _generate_trace_message(self, rule: Rule, rule_id: str) -> str:
        """Generate a trace message for xclingo2."""
        head = rule.head
        if head.predicate == "forbidden":
            return f"{rule_id}: action on food is forbidden"
        elif head.predicate == "permitted":
            return f"{rule_id}: action on food is permitted"
        elif head.predicate == "safek":
            return f"{rule_id}: status is uncertain"
        else:
            return f"{rule_id}: {head.predicate} derived"
```

**Step 4: Run test to verify it passes**

```bash
pytest tests/dsl/test_emitter.py -v
```

Expected: All tests PASS

**Step 5: Commit**

```bash
git add mistaber/dsl/compiler/emitter.py tests/dsl/test_emitter.py
git commit -m "feat: add ASP emitter"
```

---

## Task 9: Create Compiler Facade

**Files:**
- Create: `mistaber/dsl/compiler/compile.py`
- Create: `tests/dsl/test_compile.py`

**Step 1: Write the failing test**

```python
# tests/dsl/test_compile.py
import pytest
from mistaber.dsl.compiler.compile import compile_hll, CompileError

def test_compile_valid_source():
    source = '''
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    food(chicken).
    '''
    asp = compile_hll(source)
    assert "food(chicken)." in asp
    assert "rule(r_test)." in asp

def test_compile_rejects_undeclared_predicate():
    source = "undefined_pred(x)."
    with pytest.raises(CompileError) as exc:
        compile_hll(source)
    assert "undeclared" in str(exc.value).lower()

def test_compile_rejects_arity_mismatch():
    source = "food_type(x)."  # Should be arity 2
    with pytest.raises(CompileError) as exc:
        compile_hll(source)
    assert "arity" in str(exc.value).lower()

def test_compile_rejects_missing_makor():
    source = '''
    @world(base)
    @rule(r_test)
    forbidden(W, achiila, F, ctx_normal) :- food(F).
    '''
    with pytest.raises(CompileError) as exc:
        compile_hll(source)
    assert "makor" in str(exc.value).lower()

def test_compile_with_warnings_succeeds():
    # OWA with negation generates warning but still compiles
    source = '''
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    permitted(W, A, F, C) :- not food_type(F, basar).
    '''
    asp, warnings = compile_hll(source, return_warnings=True)
    assert asp is not None
    assert len(warnings) > 0

def test_compile_normalizes_surface_syntax():
    # basar(X) should become food_type(X, basar)
    source = '''
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    forbidden(W, achiila, F, ctx_normal) :- basar(F).
    '''
    asp = compile_hll(source)
    # Should have normalized basar(F) to food_type(F, basar)
    assert "food_type(F, basar)" in asp

def test_compile_file(tmp_path):
    # Test compiling from a file
    source = '''
    @world(base)
    @rule(r_test)
    @makor([sa("yd:87:1")])
    food(chicken).
    '''
    hll_file = tmp_path / "test.hll"
    hll_file.write_text(source)

    from mistaber.dsl.compiler.compile import compile_hll_file
    asp = compile_hll_file(hll_file)
    assert "food(chicken)." in asp
```

**Step 2: Run test to verify it fails**

```bash
pytest tests/dsl/test_compile.py -v
```

Expected: FAIL with "ModuleNotFoundError"

**Step 3: Write the implementation**

```python
# mistaber/dsl/compiler/compile.py
"""
HLL Compiler facade.
Provides a simple interface to compile HLL to ASP.
"""
from pathlib import Path
from typing import Union
from mistaber.dsl.compiler.parser import HLLParser, ParseError
from mistaber.dsl.compiler.type_checker import TypeChecker, TypeCheckError
from mistaber.dsl.compiler.normalizer import Normalizer
from mistaber.dsl.compiler.emitter import ASPEmitter


class CompileError(Exception):
    """Raised when compilation fails."""
    pass


def compile_hll(
    source: str,
    return_warnings: bool = False
) -> Union[str, tuple[str, list[TypeCheckError]]]:
    """
    Compile HLL source to ASP.

    Args:
        source: HLL source code
        return_warnings: If True, return (asp, warnings) tuple

    Returns:
        ASP source code, or (asp, warnings) if return_warnings=True

    Raises:
        CompileError: If parsing or type checking fails
    """
    # Parse
    parser = HLLParser()
    try:
        ast = parser.parse(source)
    except ParseError as e:
        raise CompileError(f"Parse error: {e}")

    # Type check (before normalization, on original AST)
    checker = TypeChecker()
    errors = checker.check(ast)

    # Separate errors from warnings
    hard_errors = [e for e in errors if e.severity == "error"]
    warnings = [e for e in errors if e.severity == "warning"]

    if hard_errors:
        messages = [e.message for e in hard_errors]
        raise CompileError(f"Type errors: {'; '.join(messages)}")

    # Normalize
    normalizer = Normalizer()
    normalized_ast = normalizer.normalize(ast)

    # Emit ASP
    emitter = ASPEmitter()
    asp = emitter.emit(normalized_ast)

    if return_warnings:
        return asp, warnings
    return asp


def compile_hll_file(
    path: Path,
    return_warnings: bool = False
) -> Union[str, tuple[str, list[TypeCheckError]]]:
    """
    Compile an HLL file to ASP.

    Args:
        path: Path to HLL source file
        return_warnings: If True, return (asp, warnings) tuple

    Returns:
        ASP source code, or (asp, warnings) if return_warnings=True

    Raises:
        CompileError: If parsing or type checking fails
    """
    with open(path) as f:
        source = f.read()
    return compile_hll(source, return_warnings=return_warnings)
```

**Step 4: Update compiler __init__.py**

```python
# mistaber/dsl/compiler/__init__.py
from .parser import HLLParser, ParseError, ParseResult, Atom, Fact, Rule
from .type_checker import TypeChecker, TypeCheckError
from .normalizer import Normalizer
from .emitter import ASPEmitter
from .compile import compile_hll, compile_hll_file, CompileError

__all__ = [
    "HLLParser", "ParseError", "ParseResult", "Atom", "Fact", "Rule",
    "TypeChecker", "TypeCheckError",
    "Normalizer",
    "ASPEmitter",
    "compile_hll", "compile_hll_file", "CompileError",
]
```

**Step 5: Run test to verify it passes**

```bash
pytest tests/dsl/test_compile.py -v
```

Expected: All tests PASS

**Step 6: Commit**

```bash
git add mistaber/dsl/compiler/compile.py mistaber/dsl/compiler/__init__.py tests/dsl/test_compile.py
git commit -m "feat: add HLL compiler facade with normalization"
```

---

## Task 10: Create Ontology Schema Files

**Files:**
- Create: `mistaber/ontology/schema/sorts.lp`
- Create: `mistaber/ontology/schema/constraints.lp`
- Create: `mistaber/ontology/schema/disjointness.lp`

**Step 1: Write sorts.lp**

```prolog
% mistaber/ontology/schema/sorts.lp
% Sort declarations for HSRS ontology

% === Physical domain sorts ===
#defined food/1.
#defined vessel/1.
#defined mixture/1.

% === Normative domain sorts ===
#defined world/1.
#defined rule/1.
#defined posek/1.

% === Food categories ===
food_category(maakhal).
food_category(basar).
food_category(chalav).
food_category(parve).
food_category(beheima).
food_category(chaya).
food_category(of).
food_category(dag).
food_category(mashkeh).
food_category(tavlin).

% Hierarchy
subcategory(basar, maakhal).
subcategory(chalav, maakhal).
subcategory(parve, maakhal).
subcategory(beheima, basar).
subcategory(chaya, basar).
subcategory(of, basar).
subcategory(dag, basar).

% Transitive closure
subcategory_of(X, Y) :- subcategory(X, Y).
subcategory_of(X, Z) :- subcategory(X, Y), subcategory_of(Y, Z).

% === Action types ===
action_type(achiila).
action_type(bishul).
action_type(hanaah).

% === Issur types ===
issur_type(achiila).
issur_type(hanaah).
issur_type(bishul).
issur_type(taarovet).
issur_type(kli).

% === Temperature statuses ===
temp_status(tzonen).
temp_status(cham).
temp_status(roteiach).

% === Kli statuses ===
kli_status(kli_rishon).
kli_status(kli_sheni).
kli_status(kli_shlishi).

% === Normative levels ===
madrega_type(d_oraita).
madrega_type(d_rabanan).
madrega_type(minhag).
madrega_type(chumra).

% Strength ordering
stronger(d_oraita, d_rabanan).
stronger(d_rabanan, minhag).
stronger(minhag, chumra).

% === Status modalities ===
status(assur).
status(mutar).
status(chiyuv).
status(reshut).
status(mitzvah).
status(sakanah).

% === Stringency levels ===
stringency_level(lechatchila).
stringency_level(bediavad).

% === Shiur types ===
shiur_type(k_zayit).
shiur_type(k_beitza).
shiur_type(shishim).
shiur_type(noten_taam).

% === Context types ===
context_type(ctx_normal).
context_type(ctx_hefsed).
context_type(ctx_shaat_hadchak).

% === Policy types ===
policy_type(safek_issur).
policy_type(shiur_system).
policy_type(minhag_region).
policy_type(shaat_hadchak).
policy_type(hefsed_merubeh).

% Policy values
policy_value(safek_issur, strict).
policy_value(safek_issur, lenient).
policy_value(shiur_system, chazon_ish).
policy_value(shiur_system, rav_chaim_naeh).
policy_value(minhag_region, ashkenaz).
policy_value(minhag_region, sepharad).
policy_value(minhag_region, teiman).
policy_value(shaat_hadchak, applies).
policy_value(shaat_hadchak, not_applies).
policy_value(hefsed_merubeh, applies).
policy_value(hefsed_merubeh, not_applies).
```

**Step 2: Write constraints.lp**

```prolog
% mistaber/ontology/schema/constraints.lp
% Integrity constraints for HSRS ontology

% Every food must have exactly one top-level classification
% (basar, chalav, or parve) unless explicitly marked unknown
:- food(F),
   not food_type(F, basar),
   not food_type(F, chalav),
   not food_type(F, parve),
   not classification_unknown(F).

% A mixture must contain at least one food
:- mixture(M), not has_contents(M).
has_contents(M) :- mixture(M), contains(M, _).

% Rules must have at least one makor
:- rule(R), not has_makor(R).
has_makor(R) :- rule(R), makor(R, _).

% Rules must be scoped to a world
:- rule(R), not has_scope(R).
has_scope(R) :- rule(R), scope(R, _).

% World inheritance must be acyclic
ancestor(W1, W2) :- inherits(W1, W2).
ancestor(W1, W3) :- inherits(W1, W2), ancestor(W2, W3).
:- ancestor(W, W).

% Valid action type check
:- forbidden(_, A, _, _), not action_type(A).
:- permitted(_, A, _, _), not action_type(A).

% Valid context type check
:- forbidden(_, _, _, C), not context_type(C).
:- permitted(_, _, _, C), not context_type(C).

% Valid madrega type check
:- madrega(_, M), not madrega_type(M).

% Valid policy type and value check
:- policy(_, P, _), not policy_type(P).
:- policy(_, P, V), not policy_value(P, V).
```

**Step 3: Write disjointness.lp**

```prolog
% mistaber/ontology/schema/disjointness.lp
% Disjointness axioms for HSRS ontology

% Food classification is mutually exclusive at top level
:- food_type(F, basar), food_type(F, chalav).
:- food_type(F, basar), food_type(F, parve).
:- food_type(F, chalav), food_type(F, parve).

% Subcategories are mutually exclusive within meat
:- food_type(F, beheima), food_type(F, chaya).
:- food_type(F, beheima), food_type(F, of).
:- food_type(F, beheima), food_type(F, dag).
:- food_type(F, chaya), food_type(F, of).
:- food_type(F, chaya), food_type(F, dag).
:- food_type(F, of), food_type(F, dag).

% Temperature states are mutually exclusive
:- temperature(F, tzonen), temperature(F, cham).
:- temperature(F, tzonen), temperature(F, roteiach).
:- temperature(F, cham), temperature(F, roteiach).

% Kli statuses are mutually exclusive
:- vessel_status(V, kli_rishon), vessel_status(V, kli_sheni).
:- vessel_status(V, kli_rishon), vessel_status(V, kli_shlishi).
:- vessel_status(V, kli_sheni), vessel_status(V, kli_shlishi).

% Normative levels are mutually exclusive per rule
:- madrega(R, M1), madrega(R, M2), M1 != M2.

% Status modalities constraints
% Cannot be both forbidden and permitted in same world/context
:- forbidden(W, A, F, C), permitted(W, A, F, C).
```

**Step 4: Commit**

```bash
git add mistaber/ontology/schema/sorts.lp mistaber/ontology/schema/constraints.lp mistaber/ontology/schema/disjointness.lp
git commit -m "feat: add ontology schema files with all sorts and constraints"
```

---

## Task 11: Create Ontology Base Files

**Files:**
- Create: `mistaber/ontology/base/substance.lp`
- Create: `mistaber/ontology/base/issur_types.lp`
- Create: `mistaber/ontology/base/madrega.lp`
- Create: `mistaber/ontology/base/status.lp`
- Create: `mistaber/ontology/base/context.lp`
- Create: `mistaber/ontology/base/shiur.lp`
- Create: `mistaber/ontology/base/temporal.lp`

**Step 1: Write substance.lp**

```prolog
% mistaber/ontology/base/substance.lp
% Substance-related predicates and rules

% Include schema
#include "../schema/sorts.lp".

% Inheritance of food types through subcategory
food_type(F, Parent) :-
    food_type(F, Child),
    subcategory_of(Child, Parent).

% A mixture inherits properties based on contents
mixture_contains_basar(M) :- mixture(M), contains(M, F), food_type(F, basar).
mixture_contains_chalav(M) :- mixture(M), contains(M, F), food_type(F, chalav).
mixture_is_basar_bechalav(M) :- mixture_contains_basar(M), mixture_contains_chalav(M).

% Unknown classification handling
known_food_type(F) :- food_type(F, _).
classification_unknown(F) :- food(F), not known_food_type(F).
```

**Step 2: Write issur_types.lp**

```prolog
% mistaber/ontology/base/issur_types.lp
% Issur (prohibition) type definitions and relationships

% Base issur types (defined in schema)
% issur_type(achiila).   % eating
% issur_type(hanaah).    % benefit
% issur_type(bishul).    % cooking
% issur_type(taarovet).  % mixture
% issur_type(kli).       % vessel

% Issur type relationships
% Certain issurim imply others
implies_issur(achiila, hanaah) :- .  % If eating forbidden, benefit usually is too (with exceptions)

% Issur type to action type mapping
issur_to_action(achiila, achiila).
issur_to_action(hanaah, hanaah).
issur_to_action(bishul, bishul).
```

**Step 3: Write madrega.lp**

```prolog
% mistaber/ontology/base/madrega.lp
% Normative level (madrega) definitions and relationships

% Madrega hierarchy (defined in schema)
% d_oraita > d_rabanan > minhag > chumra

% Transitive strength
stronger_transitive(M1, M2) :- stronger(M1, M2).
stronger_transitive(M1, M3) :- stronger(M1, M2), stronger_transitive(M2, M3).

% Rule priority based on madrega
rule_madrega_stronger(R1, R2) :-
    rule(R1), rule(R2), R1 != R2,
    madrega(R1, M1), madrega(R2, M2),
    stronger_transitive(M1, M2).

% Default madrega for rules without explicit level
default_madrega(R, d_rabanan) :-
    rule(R),
    not madrega(R, d_oraita),
    not madrega(R, d_rabanan),
    not madrega(R, minhag),
    not madrega(R, chumra).
```

**Step 4: Write status.lp**

```prolog
% mistaber/ontology/base/status.lp
% Status modality definitions and relationships

% Status types (defined in schema)
% status(assur).      % forbidden
% status(mutar).      % permitted
% status(chiyuv).     % obligation
% status(reshut).     % optional
% status(mitzvah).    % meritorious
% status(sakanah).    % danger

% Stringency levels (defined in schema)
% stringency_level(lechatchila).  % ab initio
% stringency_level(bediavad).     % post facto

% Status relationships
% Something forbidden lechatchila may be permitted bediavad
permitted_bediavad(W, A, F, C) :-
    forbidden(W, A, F, C),
    has_bediavad_heter(W, A, F, C).

% Sakanah is distinct from issur but may overlap
status_conflict(F, assur, sakanah) :-
    forbidden(_, _, F, _),
    sakanah(F).

% Sakanah predicate
sakanah(F) :- food(F), has_sakanah_status(F).
```

**Step 5: Write context.lp**

```prolog
% mistaber/ontology/base/context.lp
% Context-related predicates and rules

% Default context is normal
context(ctx_normal).
context(ctx_hefsed).
context(ctx_shaat_hadchak).

% Context hierarchy (hefsed and shaat_hadchak allow more leniency)
more_lenient_context(ctx_hefsed, ctx_normal).
more_lenient_context(ctx_shaat_hadchak, ctx_normal).
more_lenient_context(ctx_shaat_hadchak, ctx_hefsed).

% Transitive leniency
more_lenient_transitive(C1, C2) :- more_lenient_context(C1, C2).
more_lenient_transitive(C1, C3) :- more_lenient_context(C1, C2), more_lenient_transitive(C2, C3).

% Context-based permission inheritance
% What's permitted in stricter context is permitted in more lenient
permitted(W, A, F, C_lenient) :-
    permitted(W, A, F, C_strict),
    more_lenient_transitive(C_lenient, C_strict).

% Context applicability
context_applies(ctx_hefsed) :- hefsed_condition_met.
context_applies(ctx_shaat_hadchak) :- shaat_hadchak_condition_met.
context_applies(ctx_normal) :- not context_applies(ctx_hefsed), not context_applies(ctx_shaat_hadchak).
```

**Step 6: Write shiur.lp**

```prolog
% mistaber/ontology/base/shiur.lp
% Measurement (shiur) definitions and rules

% Shiur types (defined in schema)
% shiur_type(k_zayit).     % olive volume
% shiur_type(k_beitza).    % egg volume
% shiur_type(shishim).     % 1:60 ratio
% shiur_type(noten_taam).  % taste threshold

% Shiur system values (in appropriate units)
% These vary by posek/shiur_system policy
shiur_value(k_zayit, 27, chazon_ish).    % 27cc
shiur_value(k_zayit, 29, rav_chaim_naeh). % 29cc
shiur_value(k_beitza, 54, chazon_ish).    % 54cc
shiur_value(k_beitza, 58, rav_chaim_naeh). % 58cc

% Bitul threshold
bitul_threshold(60).  % Standard 1:60 ratio

% Bitul rules
nullified(M) :-
    mixture(M),
    ratio(M, R),
    bitul_threshold(T),
    R >= T.

% Amount comparison with shiur
above_shiur(F, S) :-
    food(F),
    shiur(F, S, Amount),
    shiur_value(S, Threshold, System),
    policy(_, shiur_system, System),
    Amount >= Threshold.

below_shiur(F, S) :-
    food(F),
    shiur(F, S, Amount),
    shiur_value(S, Threshold, System),
    policy(_, shiur_system, System),
    Amount < Threshold.
```

**Step 7: Write temporal.lp**

```prolog
% mistaber/ontology/base/temporal.lp
% Temporal reasoning predicates

% Ben yomo: vessel used within 24 hours
ben_yomo(V) :-
    vessel(V),
    hours_since_use(V, H),
    H < 24.

eino_ben_yomo(V) :-
    vessel(V),
    hours_since_use(V, H),
    H >= 24.

% Kavush: soaking for 24 hours transfers taste like cooking
kavush_complete(F, V) :-
    soaking(F, V),
    hours_soaking(F, V, H),
    H >= 24.

% Noten taam lifgam: taste that worsens (after 24 hours usually)
pagum(V) :-
    eino_ben_yomo(V),
    not used_with_davar_charif(V).

% Not pagum if used with sharp food
not_pagum(V) :-
    vessel(V),
    ben_yomo(V).

not_pagum(V) :-
    eino_ben_yomo(V),
    used_with_davar_charif(V).

% Yad soledet bo threshold (temperature that causes cooking)
% Default threshold (can be overridden by world/policy)
yad_soledet_threshold(45).  % Celsius, approximately

is_yad_soledet(F) :-
    food(F),
    temperature_celsius(F, T),
    yad_soledet_threshold(Threshold),
    T >= Threshold.
```

**Step 8: Commit**

```bash
git add mistaber/ontology/base/substance.lp mistaber/ontology/base/issur_types.lp mistaber/ontology/base/madrega.lp mistaber/ontology/base/status.lp mistaber/ontology/base/context.lp mistaber/ontology/base/shiur.lp mistaber/ontology/base/temporal.lp
git commit -m "feat: add all ontology base files"
```

---

## Task 12: Create DSL Builtins

**Files:**
- Create: `mistaber/dsl/builtins/temporal.lp`
- Create: `mistaber/dsl/builtins/bitul.lp`
- Create: `mistaber/dsl/builtins/measures.lp`

**Step 1: Write temporal.lp**

```prolog
% mistaber/dsl/builtins/temporal.lp
% Temporal builtin rules for HLL

% Re-export base temporal rules
#include "../../ontology/base/temporal.lp".

% Convenience predicates for HLL rules

% Check if vessel was recently used with specific food type
recently_used_for(V, Category) :-
    vessel(V),
    ben_yomo(V),
    last_used_for(V, F),
    food_type(F, Category).

% Time-based status changes
status_changed_by_time(V, ben_yomo, eino_ben_yomo) :-
    vessel(V),
    hours_since_use(V, H),
    H >= 24.
```

**Step 2: Write bitul.lp**

```prolog
% mistaber/dsl/builtins/bitul.lp
% Bitul (nullification) builtin rules for HLL

% Standard bitul threshold
bitul_ratio(60).

% Check if issur is nullified in mixture
issur_batel(M) :-
    mixture(M),
    ratio(M, R),
    bitul_ratio(T),
    R >= T,
    not min_lo_batel(M).

% Min (same species) is not nullified
min_lo_batel(M) :-
    mixture(M),
    contains(M, F1),
    contains(M, F2),
    F1 != F2,
    same_species(F1, F2).

% Same species check
same_species(F1, F2) :-
    food_type(F1, Category),
    food_type(F2, Category),
    specific_category(Category).

specific_category(beheima).
specific_category(chaya).
specific_category(of).
specific_category(dag).

% Davar sheyesh lo matirin - something that will become permitted
% is not nullified
davar_sheyesh_lo_matirin(M) :-
    mixture(M),
    contains(M, F),
    will_become_permitted(F).

% Override bitul for davar sheyesh lo matirin
min_lo_batel(M) :-
    mixture(M),
    davar_sheyesh_lo_matirin(M).
```

**Step 3: Write measures.lp**

```prolog
% mistaber/dsl/builtins/measures.lp
% Measurement builtin rules for HLL

% Re-export shiur definitions
#include "../../ontology/base/shiur.lp".

% Convenience predicates for checking shiurim

% Check if amount is halachically significant
shiur_significant(F, achiila) :-
    food(F),
    above_shiur(F, k_zayit).

shiur_significant(M, taarovet) :-
    mixture(M),
    not nullified(M).

% Check taste threshold
has_taam(M, F) :-
    mixture(M),
    contains(M, F),
    not nullified(M),
    noten_taam(M, F).

% Noten taam check (simplified - would need actual taste data)
noten_taam(M, F) :-
    mixture(M),
    contains(M, F),
    ratio(M, R),
    R < 60.
```

**Step 4: Commit**

```bash
git add mistaber/dsl/builtins/temporal.lp mistaber/dsl/builtins/bitul.lp mistaber/dsl/builtins/measures.lp
git commit -m "feat: add DSL builtin rules"
```

---

## Task 13: Create Extensions README

**Files:**
- Create: `mistaber/ontology/extensions/README.md`

**Step 1: Write README.md**

```markdown
# Ontology Extensions

This directory contains extensions to the base HSRS ontology. Extensions are added through a controlled review process.

## Extension Protocol

### 1. Proposal

Before adding new concepts, create a proposal with:
- **Concept name** (Hebrew and transliterated)
- **Source citation** (must have at least one makor)
- **Sort membership** (which sort does this belong to?)
- **Relationship to existing concepts**
- **Example usage**

### 2. Schema Definition

Define the new concept with proper sort and constraints:

```prolog
% Extension: [concept_name]
% Source: [citation]
% Added: [date]
% Reviewer: [name]

% Sort membership
new_concept(X) :- ...

% Constraints
:- new_concept(X), violates_constraint(X).
```

### 3. Consistency Check

Run clingo to verify no conflicts:

```bash
clingo mistaber/ontology/schema/*.lp mistaber/ontology/base/*.lp mistaber/ontology/extensions/new_extension.lp --warn=none 0
```

Expected: SATISFIABLE

### 4. Human Review

All extensions require human review before merging:
- Verify source citations are accurate
- Verify halachic accuracy of encoding
- Verify no conflicts with existing rules

### 5. Version Tracking

Each extension file must include:
- Creation date
- Author/reviewer
- Source citations
- Change log

## Naming Conventions

- Files: `snake_case.lp`
- Predicates: `snake_case/N`
- Constants: `snake_case`
- Comments: English with Hebrew terms in parentheses

## Directory Structure

```
extensions/
├── README.md           # This file
├── custom_foods.lp     # Domain-specific food classifications
├── local_minhagim.lp   # Local customs extensions
└── ...
```

## Example Extension

```prolog
% Extension: kitniyot
% Source: Shulchan Arukh OC 453:1
% Added: 2026-01-20
% Reviewer: Rabbi X

% Kitniyot category (Ashkenazi custom)
food_category(kitniyot).

% Kitniyot items
kitniyot_item(rice).
kitniyot_item(corn).
kitniyot_item(beans).

% Forbidden on Pesach for Ashkenazim (minhag level)
forbidden(W, achiila, F, ctx_pesach) :-
    active_in_world(r_kitniyot, W),
    food(F),
    kitniyot_item(FoodName),
    food_name(F, FoodName).

% Rule metadata
rule(r_kitniyot).
scope(r_kitniyot, ashkenaz).
makor(r_kitniyot, sa("oc:453:1")).
madrega(r_kitniyot, minhag).
```
```

**Step 2: Commit**

```bash
git add mistaber/ontology/extensions/README.md
git commit -m "docs: add ontology extensions protocol"
```

---

## Task 14: Create Ontology Validation Tests

**Files:**
- Create: `tests/ontology/test_schema.py`

**Step 1: Write the test**

```python
# tests/ontology/test_schema.py
import pytest
import subprocess
from pathlib import Path

ONTOLOGY_DIR = Path("mistaber/ontology")

def run_clingo(files: list[Path], extra_args: list[str] = None) -> tuple[int, str, str]:
    """Run clingo on the given files and return (returncode, stdout, stderr)."""
    cmd = ["clingo", "--warn=none"] + [str(f) for f in files]
    if extra_args:
        cmd.extend(extra_args)
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode, result.stdout, result.stderr

def test_schema_is_satisfiable():
    """Schema files should be satisfiable (have at least one answer set)."""
    files = [
        ONTOLOGY_DIR / "schema" / "sorts.lp",
        ONTOLOGY_DIR / "schema" / "constraints.lp",
        ONTOLOGY_DIR / "schema" / "disjointness.lp",
    ]
    # Check files exist
    for f in files:
        assert f.exists(), f"Missing file: {f}"

    returncode, stdout, stderr = run_clingo(files, ["0"])
    assert "SATISFIABLE" in stdout or "Answer:" in stdout, f"Schema is unsatisfiable: {stderr}"

def test_disjointness_prevents_invalid_classification():
    """Cannot classify food as both basar and chalav."""
    files = [
        ONTOLOGY_DIR / "schema" / "sorts.lp",
        ONTOLOGY_DIR / "schema" / "disjointness.lp",
    ]

    invalid_facts = """
    food(test_food).
    food_type(test_food, basar).
    food_type(test_food, chalav).
    """

    temp_file = Path("/tmp/test_invalid.lp")
    temp_file.write_text(invalid_facts)

    returncode, stdout, stderr = run_clingo(files + [temp_file])
    assert "UNSATISFIABLE" in stdout, "Should reject food classified as both basar and chalav"

def test_base_files_load_correctly():
    """Base ontology files should load without errors."""
    files = list((ONTOLOGY_DIR / "base").glob("*.lp"))

    for f in files:
        assert f.exists(), f"Missing file: {f}"

    # Load schema first, then base files
    schema_files = list((ONTOLOGY_DIR / "schema").glob("*.lp"))
    all_files = schema_files + files

    returncode, stdout, stderr = run_clingo(all_files, ["0"])
    assert returncode == 0 or "SATISFIABLE" in stdout, f"Base files have errors: {stderr}"

def test_food_type_inheritance():
    """Food type should inherit through subcategory."""
    files = [
        ONTOLOGY_DIR / "schema" / "sorts.lp",
        ONTOLOGY_DIR / "base" / "substance.lp",
    ]

    test_facts = """
    food(chicken).
    food_type(chicken, of).
    """

    temp_file = Path("/tmp/test_inheritance.lp")
    temp_file.write_text(test_facts)

    returncode, stdout, stderr = run_clingo(files + [temp_file], ["0"])
    # Should derive food_type(chicken, basar) and food_type(chicken, maakhal)
    assert "food_type(chicken,basar)" in stdout.replace(" ", "") or \
           "food_type(chicken, basar)" in stdout, \
        f"Should inherit basar from of: {stdout}"

def test_all_madrega_types_defined():
    """All madrega types should be defined in schema."""
    files = [ONTOLOGY_DIR / "schema" / "sorts.lp"]
    returncode, stdout, stderr = run_clingo(files, ["0"])

    for madrega in ["d_oraita", "d_rabanan", "minhag", "chumra"]:
        assert f"madrega_type({madrega})" in stdout, f"Missing madrega_type: {madrega}"

def test_all_status_types_defined():
    """All status types should be defined in schema."""
    files = [ONTOLOGY_DIR / "schema" / "sorts.lp"]
    returncode, stdout, stderr = run_clingo(files, ["0"])

    for status in ["assur", "mutar", "chiyuv", "reshut", "mitzvah", "sakanah"]:
        assert f"status({status})" in stdout, f"Missing status: {status}"

def test_all_shiur_types_defined():
    """All shiur types should be defined in schema."""
    files = [ONTOLOGY_DIR / "schema" / "sorts.lp"]
    returncode, stdout, stderr = run_clingo(files, ["0"])

    for shiur in ["k_zayit", "k_beitza", "shishim", "noten_taam"]:
        assert f"shiur_type({shiur})" in stdout, f"Missing shiur_type: {shiur}"

def test_all_kli_statuses_defined():
    """All kli statuses should be defined in schema."""
    files = [ONTOLOGY_DIR / "schema" / "sorts.lp"]
    returncode, stdout, stderr = run_clingo(files, ["0"])

    for kli in ["kli_rishon", "kli_sheni", "kli_shlishi"]:
        assert f"kli_status({kli})" in stdout, f"Missing kli_status: {kli}"
```

**Step 2: Run test**

```bash
pytest tests/ontology/test_schema.py -v
```

Expected: All tests PASS (assuming clingo is installed)

**Step 3: Commit**

```bash
git add tests/ontology/test_schema.py
git commit -m "test: add ontology schema validation tests"
```

---

## Task 15: Create Integration Test with Gold Scenario

**Files:**
- Create: `tests/integration/gold_scenarios/basar_bechalav.yaml`
- Create: `tests/integration/test_gold_scenarios.py`

**Step 1: Write gold scenario**

```yaml
# tests/integration/gold_scenarios/basar_bechalav.yaml
scenario: basic_basar_bechalav
description: "Meat and milk cooked together - basic case"

# Input facts
facts:
  - "food(beef_1)."
  - "food(milk_1)."
  - "food_type(beef_1, beheima)."
  - "food_type(milk_1, chalav)."
  - "mixture(m1)."
  - "contains(m1, beef_1)."
  - "contains(m1, milk_1)."
  - "temperature(m1, roteiach)."

# Expected derivations per world
expected:
  base:
    must_derive:
      - "mixture_contains_basar(m1)"
      - "mixture_contains_chalav(m1)"
      - "mixture_is_basar_bechalav(m1)"
    must_not_derive: []
```

**Step 2: Write test runner**

```python
# tests/integration/test_gold_scenarios.py
import pytest
import subprocess
import yaml
from pathlib import Path

SCENARIOS_DIR = Path("tests/integration/gold_scenarios")
ONTOLOGY_DIR = Path("mistaber/ontology")

def load_scenario(name: str) -> dict:
    """Load a gold scenario from YAML."""
    path = SCENARIOS_DIR / f"{name}.yaml"
    with open(path) as f:
        return yaml.safe_load(f)

def run_scenario(scenario: dict) -> str:
    """Run clingo with scenario facts and return output."""
    # Collect ontology files
    schema_files = list((ONTOLOGY_DIR / "schema").glob("*.lp"))
    base_files = list((ONTOLOGY_DIR / "base").glob("*.lp"))
    files = schema_files + base_files

    # Write facts to temp file
    facts_content = "\n".join(scenario["facts"])
    temp_file = Path("/tmp/scenario_facts.lp")
    temp_file.write_text(facts_content)

    cmd = ["clingo", "--warn=none", "0"] + [str(f) for f in files] + [str(temp_file)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.stdout

def test_basar_bechalav_scenario():
    """Test basic basar bechalav scenario."""
    scenario = load_scenario("basar_bechalav")
    output = run_scenario(scenario)

    # Check expected derivations
    for world, expectations in scenario["expected"].items():
        for must_derive in expectations.get("must_derive", []):
            # Normalize whitespace for comparison
            normalized = must_derive.replace(" ", "")
            output_normalized = output.replace(" ", "")
            assert normalized in output_normalized, \
                f"Expected to derive {must_derive} in world {world}, got: {output}"

@pytest.mark.parametrize("scenario_file", list(SCENARIOS_DIR.glob("*.yaml")))
def test_all_gold_scenarios(scenario_file):
    """Run all gold scenarios."""
    with open(scenario_file) as f:
        scenario = yaml.safe_load(f)

    output = run_scenario(scenario)
    assert "SATISFIABLE" in output or "Answer:" in output, \
        f"Scenario {scenario_file.name} is unsatisfiable"
```

**Step 3: Run test**

```bash
pytest tests/integration/test_gold_scenarios.py -v
```

Expected: All tests PASS

**Step 4: Commit**

```bash
git add tests/integration/gold_scenarios/basar_bechalav.yaml tests/integration/test_gold_scenarios.py
git commit -m "test: add gold scenario integration tests"
```

---

## Task 16: Final Phase 1 Validation

**Step 1: Run all tests**

```bash
pytest tests/ -v --tb=short
```

Expected: All tests PASS

**Step 2: Verify clingo loads all ontology files**

```bash
clingo mistaber/ontology/schema/*.lp mistaber/ontology/base/*.lp --warn=none 0
```

Expected: "SATISFIABLE" with answer sets

**Step 3: Test compiler end-to-end**

```bash
python -c "
from mistaber.dsl.compiler import compile_hll

source = '''
@world(base)
@rule(r_test)
@makor([sa(\"yd:87:1\")])
food(chicken).
food_type(chicken, of).
'''

asp = compile_hll(source)
print(asp)
"
```

Expected: Valid ASP output

**Step 4: Test normalization**

```bash
python -c "
from mistaber.dsl.compiler import compile_hll

source = '''
@world(base)
@rule(r_test)
@makor([sa(\"yd:87:1\")])
forbidden(W, achiila, F, ctx_normal) :- basar(F).
'''

asp = compile_hll(source)
print(asp)
# Should show food_type(F, basar) instead of basar(F)
"
```

Expected: Normalized ASP with `food_type(F, basar)`

**Step 5: Create final commit**

```bash
git add -A
git commit -m "feat: complete Phase 1 - ontology and DSL compiler"
```

---

## Phase 1 Completion Checklist

- [ ] Directory structure created
- [ ] Predicate registry (`base.yaml`) complete with ALL sorts and predicates
- [ ] Registry loader with sort validation
- [ ] HLL grammar specification
- [ ] HLL parser with tests
- [ ] Type checker with sort enforcement and enum validation
- [ ] DSL normalizer for surface syntax expansion
- [ ] ASP emitter with tests
- [ ] Compiler facade with tests
- [ ] Ontology schema files (sorts, constraints, disjointness)
- [ ] Ontology base files (substance, issur_types, madrega, status, context, shiur, temporal)
- [ ] DSL builtins (temporal, bitul, measures)
- [ ] Extensions README with protocol
- [ ] Ontology validation tests
- [ ] Gold scenario integration test
- [ ] All tests passing

---

## Revision Notes (v2.0)

This plan was revised to address 14 gaps identified in validation against design document v1.1:

### Critical Gaps Fixed:
1. **Added missing sorts**: action, agent, location, quantity, issue, ruling, posek, policy
2. **Added missing ontology base files**: issur_types.lp, madrega.lp, status.lp, shiur.lp
3. **Added sort enforcement** in type checker (Task 6)
4. **Added DSL normalizer.py** (Task 7)
5. **Added status modalities**: assur/mutar/chiyuv/reshut/mitzvah/sakanah, lechatchila/bediavad
6. **Added issur types**: taarovet, kli
7. **Added shiur types**: k_zayit, k_beitza, shishim, noten_taam
8. **Added kli status**: kli_rishon, kli_sheni, kli_shlishi
9. **Added food categories**: mashkeh, tavlin

### Moderate Gaps Fixed:
10. **Added extensions README** with protocol (Task 13)
11. **Added DSL builtins** (Task 12)
12. **Added world-related predicates**: active_in_world, overridden_in, ancestor, derives, machloket
13. **Added policy predicates**: policy/3, policy_type/1, policy_value/2
14. **Added safek infrastructure**: unknown/2, classification_unknown/1, known_food_type/1, potentially_forbidden/4, safek_resolved/4, madrega_of_safek/5
