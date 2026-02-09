# mistaber/engine/completeness.py
"""Completeness checking for Open World Assumption (OWA) predicates.

In OWA, missing facts are unknown (not false). Before querying, we must verify
that all required OWA predicates have values for the relevant entities -
otherwise the query result is uncertain (safek).

This module provides:
- MissingFact: Represents an OWA predicate without a known value
- CompletenessChecker: Analyzes queries to determine if all required facts are present

Usage:
    engine = MistaberEngine(ontology_path)
    checker = CompletenessChecker(engine)

    facts = {"is_food(chicken).", "food_cat(chicken, basar)."}
    query = "is_kosher(chicken)"

    is_complete, missing = checker.check_completeness(query, facts)
    if not is_complete:
        questions = checker.get_questions(query, facts)
        for q in questions:
            print(f"Please clarify: {q}")
"""

import re
from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Set, Tuple, Union

try:
    import yaml  # noqa: F401

    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False


@dataclass
class MissingFact:
    """Represents a missing OWA predicate value for an entity.

    When completeness checking identifies that an OWA predicate does not have
    a known value for an entity, a MissingFact is created to represent this gap.

    Attributes:
        predicate: The predicate name (e.g., "is_kosher")
        entity: The entity argument (e.g., "chicken")
        question: Human-readable question to resolve the missing fact
        is_owa: True if this is an Open World Assumption predicate
    """

    predicate: str
    entity: str
    question: str
    is_owa: bool = True

    def __str__(self) -> str:
        """Return a string representation of the missing fact."""
        return f"Missing {self.predicate}({self.entity}): {self.question}"


class CompletenessChecker:
    """Checks if all required OWA predicates have known values before querying.

    In halachic reasoning, many predicates use Open World Assumption (OWA) -
    the absence of a fact means "unknown" rather than "false". Before we can
    make definitive conclusions, we need to ensure all relevant OWA predicates
    have known values.

    This class:
    1. Loads predicate definitions from the vocabulary registry
    2. Identifies which predicates are OWA vs CWA
    3. Analyzes queries to determine which predicates are required
    4. Checks if all required OWA predicates have known values
    5. Generates human-readable questions for missing facts

    Attributes:
        OWA_PREDICATES: Class-level dict mapping OWA predicate names to their
            signatures and question templates.
    """

    # OWA predicates from base.yaml with signatures and question templates
    # These are predicates where cwa: false in the vocabulary
    OWA_PREDICATES: Dict[str, Dict[str, Any]] = {
        # Kosher status predicates
        "is_kosher": {
            "signature": ["food"],
            "question_template": "Is {0} inherently kosher?",
            "hebrew": "כשר",
        },
        "is_treif": {
            "signature": ["food"],
            "question_template": "Is {0} inherently non-kosher (treif)?",
            "hebrew": "טריף",
        },
        # Issur predicates
        "issur_achiila": {
            "signature": ["food"],
            "question_template": "Does {0} have an eating prohibition?",
            "hebrew": "איסור_אכילה",
        },
        "issur_hanaah": {
            "signature": ["food"],
            "question_template": "Does {0} have a benefit prohibition?",
            "hebrew": "איסור_הנאה",
        },
        # Madrega predicates
        "is_d_oraita": {
            "signature": ["food"],
            "question_template": "Is {0} subject to Biblical-level prohibition?",
            "hebrew": "דאורייתא",
        },
        "is_d_rabanan": {
            "signature": ["food"],
            "question_template": "Is {0} subject to Rabbinic-level prohibition?",
            "hebrew": "דרבנן",
        },
        "is_minhag": {
            "signature": ["food"],
            "question_template": "Is {0} subject to customary practice?",
            "hebrew": "מנהג",
        },
        "is_chumra": {
            "signature": ["food"],
            "question_template": "Is {0} subject to stringency beyond requirement?",
            "hebrew": "חומרה",
        },
        # Status modalities
        "status": {
            "signature": ["food", "status_type"],
            "question_template": "What is the normative status of {0}?",
            "hebrew": "סטטוס",
            "derived": True,
        },
        "assur": {
            "signature": ["food"],
            "question_template": "Is {0} prohibited?",
            "hebrew": "אסור",
        },
        "mutar": {
            "signature": ["food"],
            "question_template": "Is {0} permitted?",
            "hebrew": "מותר",
        },
        "chiyuv": {
            "signature": ["food"],
            "question_template": "Is {0} obligatory?",
            "hebrew": "חיוב",
        },
        "reshut": {
            "signature": ["food"],
            "question_template": "Is {0} optional?",
            "hebrew": "רשות",
        },
        "mitzvah": {
            "signature": ["food"],
            "question_template": "Is {0} a meritorious action?",
            "hebrew": "מצוה",
        },
        "sakanah": {
            "signature": ["food"],
            "question_template": "Is {0} dangerous (medical/safety)?",
            "hebrew": "סכנה",
        },
        # Stringency level
        "lechatchila": {
            "signature": ["food"],
            "question_template": "Is {0} permissible ab initio (lechatchila)?",
            "hebrew": "לכתחילה",
        },
        "bediavad": {
            "signature": ["food"],
            "question_template": "Is {0} permissible post facto (bediavad)?",
            "hebrew": "בדיעבד",
        },
        # Temporal predicates
        "before": {
            "signature": ["time_point", "time_point"],
            "question_template": "Is {0} before {1}?",
            "hebrew": "לפני",
        },
        "at_time": {
            "signature": ["food", "time_point"],
            "question_template": "What is the state of {0} at time {1}?",
            "hebrew": "בזמן",
        },
        # Vessel predicates
        "kli_rishon": {
            "signature": ["vessel"],
            "question_template": "Is {0} a primary cooking vessel (kli rishon)?",
            "hebrew": "כלי_ראשון",
        },
        "kli_sheni": {
            "signature": ["vessel"],
            "question_template": "Is {0} a secondary vessel (kli sheni)?",
            "hebrew": "כלי_שני",
        },
        "kli_shlishi": {
            "signature": ["vessel"],
            "question_template": "Is {0} a tertiary vessel (kli shlishi)?",
            "hebrew": "כלי_שלישי",
        },
        "absorbed_in_vessel": {
            "signature": ["food", "vessel"],
            "question_template": "Has {0} been absorbed into vessel {1}?",
            "hebrew": "נבלע_בכלי",
        },
        # Temperature status
        "is_tzonen": {
            "signature": ["food"],
            "question_template": "Is {0} cold/room temperature?",
            "hebrew": "צונן",
        },
        "is_cham": {
            "signature": ["food"],
            "question_template": "Is {0} hot (yad soledet bo)?",
            "hebrew": "חם",
        },
        "is_roteiach": {
            "signature": ["food"],
            "question_template": "Is {0} boiling/actively cooking?",
            "hebrew": "רותח",
        },
        # Shiur predicates
        "noten_taam": {
            "signature": ["food", "food"],
            "question_template": "Does {0} impart taste to {1}?",
            "hebrew": "נותן_טעם",
        },
        # World structure
        "accessible": {
            "signature": ["world", "world"],
            "question_template": "Is world {1} accessible from world {0}?",
            "hebrew": "נגיש",
        },
        "holds_in": {
            "signature": ["food", "world"],
            "question_template": "Does the property hold for {0} in world {1}?",
            "hebrew": "תקף_ב",
        },
        # Derived conclusions (OWA)
        "permitted": {
            "signature": ["food"],
            "question_template": "Is {0} permitted for consumption?",
            "hebrew": "מותר_לאכול",
            "derived": True,
        },
        "forbidden": {
            "signature": ["food"],
            "question_template": "Is {0} forbidden for consumption?",
            "hebrew": "אסור_לאכול",
            "derived": True,
        },
        "requires_bedika": {
            "signature": ["food"],
            "question_template": "Does {0} require inspection?",
            "hebrew": "טעון_בדיקה",
            "derived": True,
        },
        "requires_sheilah": {
            "signature": ["issue"],
            "question_template": "Does {0} require consultation with authority?",
            "hebrew": "טעון_שאלה",
            "derived": True,
        },
        # Safek predicates
        "safek": {
            "signature": ["food"],
            "question_template": "Is the status of {0} doubtful?",
            "hebrew": "ספק",
        },
        "safek_d_oraita": {
            "signature": ["food"],
            "question_template": "Is {0} subject to Biblical doubt?",
            "hebrew": "ספק_דאורייתא",
        },
        "safek_d_rabanan": {
            "signature": ["food"],
            "question_template": "Is {0} subject to Rabbinic doubt?",
            "hebrew": "ספק_דרבנן",
        },
        "sfek_sfeika": {
            "signature": ["food"],
            "question_template": "Is {0} subject to double doubt?",
            "hebrew": "ספק_ספיקא",
        },
    }

    # CWA predicates - these don't need completeness checking
    # (absence = false in closed world)
    CWA_PREDICATES: Set[str] = {
        "is_food",
        "is_vessel",
        "is_mixture",
        "is_agent",
        "is_location",
        "food_cat",
        "food_type",
        "min_beheima",
        "min_chaya",
        "min_of",
        "min_dag",
        "is_mashkeh",
        "is_tavlin",
        "issur_type",
        "madrega",
        "stringency",
        "context_type",
        "during",
        "kli_status",
        "in_vessel",
        "temp_status",
        "shiur_type",
        "has_shiur",
        "ratio",
        "action_type",
        "performed",
        "achiila",
        "bishul",
        "hanaah",
        "mixed_with",
        "actual_world",
        "policy_setting",
        "follows_shitah",
        "makor",
        "cites",
        "world",
    }

    def __init__(self, engine: Any):
        """Initialize the completeness checker.

        Args:
            engine: MistaberEngine instance for accessing ontology state
        """
        self._engine = engine
        self._registry: Optional[Any] = None
        self._load_predicate_registry()

    def _load_predicate_registry(self) -> None:
        """Load predicate definitions from dsl/vocabulary/base.yaml if available.

        This method attempts to load the PredicateRegistry from the vocabulary
        file to get authoritative definitions. If unavailable, falls back to
        the hardcoded OWA_PREDICATES dictionary.
        """
        if not YAML_AVAILABLE:
            return

        # Try to load from the vocabulary registry
        try:
            from mistaber.dsl.vocabulary.registry import PredicateRegistry

            # Determine the base.yaml path from engine's ontology_path
            base_yaml = self._engine.ontology_path.parent / "dsl" / "vocabulary" / "base.yaml"

            if base_yaml.exists():
                self._registry = PredicateRegistry.load(base_yaml)
        except (ImportError, FileNotFoundError, Exception):
            # Fall back to hardcoded predicates
            pass

    def check_completeness(
        self, query: str, facts: Union[Set[str], List[str]]
    ) -> Tuple[bool, List[MissingFact]]:
        """Check if all required OWA predicates have known values for the query.

        Analyzes the query to determine which predicates and entities are involved,
        then checks if all OWA predicates have known values (either positive or
        negated assertions).

        Args:
            query: ASP atom pattern (e.g., "is_kosher(chicken)")
            facts: Set or list of fact strings (e.g., {"is_food(chicken)."})

        Returns:
            Tuple of (is_complete, missing_facts):
            - is_complete: True if all required OWA predicates have values
            - missing_facts: List of MissingFact objects for unknown predicates
        """
        if not query or not query.strip():
            # Empty query is trivially complete
            return (True, [])

        # Convert facts to set for efficient lookup
        facts_set = set(facts) if not isinstance(facts, set) else facts

        # Parse the query to extract predicate and entities
        try:
            required_predicates = self._analyze_required_predicates(query)
        except (ValueError, IndexError):
            # Malformed query - treat as complete (can't analyze)
            return (True, [])

        missing: List[MissingFact] = []

        # Extract entities from facts to know what we need to check
        entities_in_query = self._extract_entities_from_query(query)
        entities_in_facts = self._extract_entities_from_facts(facts_set)

        # For queries with variables (X, Y, etc.), check all known entities
        query_has_variable = any(
            c.isupper() and (i == 0 or not query[i - 1].isalpha())
            for i, c in enumerate(query)
            if c.isalpha()
        )

        if query_has_variable:
            # Check entities based on what's declared in facts
            entities_to_check = entities_in_facts
        else:
            entities_to_check = entities_in_query

        # Check each required OWA predicate
        for pred_name in required_predicates:
            if pred_name in self.CWA_PREDICATES:
                # CWA predicates don't need completeness checking
                continue

            if pred_name not in self.OWA_PREDICATES:
                # Unknown predicate - skip (may be user-defined CWA)
                continue

            pred_info = self.OWA_PREDICATES[pred_name]

            # Check if this is a derived predicate
            is_derived = pred_info.get("derived", False)

            # For derived predicates, check if base facts are present
            if is_derived:
                # Derived predicates are complete if their base predicates are complete
                # This is a simplification - full analysis would trace derivation chains
                continue

            # Check if we have values for all relevant entities
            for entity in entities_to_check:
                if not self._fact_is_known(pred_name, entity, facts_set):
                    # Generate question for this missing fact
                    question = self._generate_question(pred_name, entity, pred_info)
                    missing.append(
                        MissingFact(
                            predicate=pred_name, entity=entity, question=question, is_owa=True
                        )
                    )

        is_complete = len(missing) == 0
        return (is_complete, missing)

    def _analyze_required_predicates(self, query: str) -> Set[str]:
        """Analyze query to determine which predicates are required.

        Extracts predicate names from the query pattern. Currently handles
        simple atoms like "pred(args)" and nested terms.

        Args:
            query: ASP atom pattern

        Returns:
            Set of predicate names that appear in the query
        """
        predicates: Set[str] = set()

        if not query:
            return predicates

        # Extract predicate name from pattern like "pred(args)"
        # Handle nested predicates as well

        # Match predicate names followed by opening paren
        pred_pattern = re.compile(r"([a-z_][a-z0-9_]*)\s*\(")
        matches = pred_pattern.findall(query)

        for match in matches:
            predicates.add(match)

        # Also add the main predicate if it doesn't have parens
        if "(" not in query and query.strip():
            predicates.add(query.strip())

        return predicates

    def _extract_entities_from_query(self, query: str) -> Set[str]:
        """Extract entity arguments from query pattern.

        Args:
            query: ASP atom pattern like "is_kosher(chicken)"

        Returns:
            Set of entity names (constants, not variables)
        """
        entities: Set[str] = set()

        if "(" not in query or ")" not in query:
            return entities

        # Extract arguments between parens
        try:
            paren_start = query.index("(")
            paren_end = query.rindex(")")
            args_str = query[paren_start + 1 : paren_end]

            # Parse arguments, handling nested terms
            args = self._parse_args(args_str)

            for arg in args:
                arg = arg.strip()
                # Skip variables (start with uppercase) and numbers
                if arg and not arg[0].isupper() and not arg[0].isdigit():
                    # It's a constant - extract the base entity name
                    if "(" in arg:
                        # Nested term - extract the predicate name
                        arg = arg.split("(")[0]
                    entities.add(arg)
        except (ValueError, IndexError):
            pass

        return entities

    def _extract_entities_from_facts(self, facts: Set[str]) -> Set[str]:
        """Extract all entities mentioned in facts.

        Looks for is_food declarations and other entity-declaring facts.

        Args:
            facts: Set of fact strings

        Returns:
            Set of entity names
        """
        entities: Set[str] = set()

        # Patterns for entity-declaring predicates
        entity_declaring_preds = ["is_food", "is_vessel", "is_mixture", "is_agent", "is_location"]

        for fact in facts:
            fact = fact.strip().rstrip(".")
            for pred in entity_declaring_preds:
                if fact.startswith(f"{pred}("):
                    try:
                        paren_start = fact.index("(")
                        paren_end = fact.rindex(")")
                        entity = fact[paren_start + 1 : paren_end].strip()
                        if entity and not entity[0].isupper():
                            entities.add(entity)
                    except (ValueError, IndexError):
                        pass

        return entities

    def _parse_args(self, args_str: str) -> List[str]:
        """Parse comma-separated arguments handling nested terms.

        Args:
            args_str: String like "arg1, arg2, nested(a,b)"

        Returns:
            List of argument strings
        """
        args = []
        current = []
        paren_depth = 0

        for char in args_str:
            if char == "(":
                paren_depth += 1
                current.append(char)
            elif char == ")":
                paren_depth -= 1
                current.append(char)
            elif char == "," and paren_depth == 0:
                args.append("".join(current).strip())
                current = []
            else:
                current.append(char)

        if current:
            args.append("".join(current).strip())

        return args

    def _fact_is_known(self, pred_name: str, entity: str, facts: Set[str]) -> bool:
        """Check if a fact is known (either positive or negated assertion).

        Args:
            pred_name: Predicate name to check
            entity: Entity to check
            facts: Set of known facts

        Returns:
            True if the fact or its negation is present in facts
        """
        # Check for positive assertion
        positive_patterns = [
            f"{pred_name}({entity}).",
            f"{pred_name}({entity})",
            f"{pred_name}( {entity} ).",
            f"{pred_name}( {entity} )",
        ]

        # Check for negated assertion
        negated_patterns = [
            f"-{pred_name}({entity}).",
            f"-{pred_name}({entity})",
            f"-{pred_name}( {entity} ).",
            f"-{pred_name}( {entity} )",
            f"not {pred_name}({entity}).",
            f"not {pred_name}({entity})",
        ]

        for pattern in positive_patterns + negated_patterns:
            if pattern in facts:
                return True

        # Also check with different whitespace
        for fact in facts:
            fact_clean = fact.strip().rstrip(".")
            # Remove potential leading negation for comparison
            fact_for_check = fact_clean.lstrip("-").strip()
            if fact_for_check.startswith("not "):
                fact_for_check = fact_for_check[4:].strip()

            # Check if this fact is about our predicate and entity
            if fact_for_check.startswith(f"{pred_name}("):
                try:
                    paren_start = fact_for_check.index("(")
                    paren_end = fact_for_check.rindex(")")
                    args_str = fact_for_check[paren_start + 1 : paren_end]
                    args = self._parse_args(args_str)
                    if args and args[0].strip() == entity:
                        return True
                except (ValueError, IndexError):
                    continue

        return False

    def _generate_question(self, pred_name: str, entity: str, pred_info: Dict[str, Any]) -> str:
        """Generate a human-readable question for a missing fact.

        Args:
            pred_name: Predicate name
            entity: Entity argument
            pred_info: Predicate info from OWA_PREDICATES

        Returns:
            Human-readable question string
        """
        template: str = pred_info.get("question_template", "What is {0} for {1}?")

        # Format template with entity
        try:
            question: str = template.format(entity, entity)
        except (IndexError, KeyError):
            question = f"What is the value of {pred_name}({entity})?"

        return question

    def get_questions(self, query: str, facts: Union[Set[str], List[str]]) -> List[str]:
        """Get human-readable questions for missing facts.

        Convenience method that returns just the question strings from
        check_completeness.

        Args:
            query: ASP atom pattern
            facts: Set or list of fact strings

        Returns:
            List of question strings for missing facts
        """
        is_complete, missing = self.check_completeness(query, facts)
        return [mf.question for mf in missing]

    def _extract_known_facts(self) -> Set[str]:
        """Extract facts from the engine's current state.

        Queries the engine's clingo control to get all currently known atoms.

        Returns:
            Set of fact strings
        """
        facts: Set[str] = set()

        if not self._engine._is_loaded or self._engine._ctl is None:
            return facts

        try:
            with self._engine._ctl.solve(yield_=True) as handle:
                for model in handle:
                    for atom in model.symbols(shown=True):
                        facts.add(f"{atom}.")
                    break  # Only need first model
        except Exception:
            pass

        return facts
