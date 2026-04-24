"""HLL Parser - Transforms source code into AST using Lark grammar."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Union

from lark import Lark, Token, Transformer
from lark.exceptions import LarkError, UnexpectedCharacters, UnexpectedToken


class ParseError(Exception):
    """Raised when parsing fails."""

    pass


@dataclass
class Atom:
    """Represents an atom in the AST."""

    predicate: str
    args: List[str] = field(default_factory=list)
    negated: bool = False


@dataclass
class Fact:
    """Represents a fact in the AST."""

    predicate: str
    args: List[str] = field(default_factory=list)


@dataclass
class Rule:
    """Represents a rule in the AST."""

    head: Atom
    body: List[Union["Atom", "Comparison"]] = field(default_factory=list)


@dataclass
class Constraint:
    """Represents an integrity constraint (headless rule) in the AST."""

    body: List[Union["Atom", "Comparison"]] = field(default_factory=list)


@dataclass
class Comparison:
    """Represents a comparison in a rule/constraint body (e.g., X != Y, R >= T).

    left and right can be simple strings or ArithExpr for arithmetic.
    """

    left: Any  # str or ArithExpr
    op: str
    right: Any  # str or ArithExpr


@dataclass
class ArithExpr:
    """Represents an arithmetic expression (e.g., T_now - T_meat, X + 1)."""

    terms: List[str]
    ops: List[str]

    def __str__(self):
        parts = [str(self.terms[0])]
        for op, term in zip(self.ops, self.terms[1:]):
            parts.append(f" {op} {term}")
        return "".join(parts)


@dataclass
class Aggregate:
    """Represents an ASP aggregate expression (e.g., #max{T : p(T)})."""

    func: str  # max, min, count, sum
    elements: List[Tuple[List[str], List[Any]]]  # [(terms, conditions), ...]

    def __str__(self):
        parts = []
        for terms, conditions in self.elements:
            terms_str = ", ".join(str(t) for t in terms)
            conds = []
            for c in conditions:
                if isinstance(c, Comparison):
                    left = str(c.left)
                    right = str(c.right)
                    conds.append(f"{left} {c.op} {right}")
                elif isinstance(c, Atom):
                    prefix = "not " if c.negated else ""
                    if c.args:
                        conds.append(f"{prefix}{c.predicate}({', '.join(c.args)})")
                    else:
                        conds.append(f"{prefix}{c.predicate}")
                else:
                    conds.append(str(c))
            conds_str = ", ".join(conds)
            parts.append(f"{terms_str} : {conds_str}")
        return f"#{self.func}{{{'; '.join(parts)}}}"


@dataclass
class DeclareDirective:
    """@declare(predicate_name, [sort1, sort2, ...], key=value, ...)."""

    name: str
    signature: List[str]
    kwargs: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SortDirective:
    """@sort(name, domain, "description", key=value, ...)."""

    name: str
    domain: str
    description: str
    kwargs: Dict[str, Any] = field(default_factory=dict)


@dataclass
class SubsortDirective:
    """@subsort(child, parent)."""

    child: str
    parent: str


@dataclass
class EnumDirective:
    """@enum(type_name, [value1, value2, ...])."""

    name: str
    values: List[str]


@dataclass
class WorldDefDirective:
    """@world_def(name, parent_or_parents, key=value, ...)."""

    name: str
    parents: List[str]
    kwargs: Dict[str, Any] = field(default_factory=dict)


@dataclass
class EndorsesDirective:
    """@endorses(world, proposition, makor=[...], madrega=..., when=..., encoding_note=...).

    M12 Phase 12B.0: `sources` and `madrega` are first-class fields so the
    emitter can synthesize deterministic stable rule-ids and emit companion
    `endorses_rule/3` + `rule/1` + `scope/2` + `makor/2` + `madrega/2` facts
    for runtime provenance attribution. Remaining kwargs (``when``,
    ``encoding_note``) stay in the free-form ``kwargs`` dict.
    """

    world: str
    proposition: Atom
    sources: List[Tuple[str, str]] = field(default_factory=list)
    madrega: str = ""
    kwargs: Dict[str, Any] = field(default_factory=dict)


@dataclass
class InterpretsDirective:
    """@interprets(commentator, target_world)."""

    commentator: str
    target: str


@dataclass
class InterpretationDirective:
    """@interpretation(commentator, rule_id, action_type, condition)."""

    commentator: str
    rule_id: str
    action: str
    condition: str
    sources: Optional[List[Tuple[str, str]]] = None
    encoding_note: Optional[str] = None


@dataclass
class ShowDirective:
    """@show(predicate/arity)."""

    predicate: str
    arity: int


@dataclass
class EncodingNoteDirective:
    """@encoding_note("text")."""

    text: str


@dataclass
class ConstraintDirective:
    """@constraint(name, category, "description")."""

    name: str
    category: str
    description: str


@dataclass
class RuleBlock:
    """A @rule metadata block with associated @makor and @madrega.

    Each @rule directive in a file opens a new block. Subsequent
    @makor and @madrega attach to that block. first_rule_idx marks
    the index into ParseResult.rules where this block's ASP rules start.
    """

    rule_id: str
    sources: Optional[List[Tuple[str, str]]] = None
    madrega: Optional[str] = None
    first_rule_idx: int = 0


@dataclass
class ParseResult:
    """Result of parsing HLL source code."""

    facts: List[Fact] = field(default_factory=list)
    rules: List[Rule] = field(default_factory=list)
    constraints: List[Constraint] = field(default_factory=list)
    world: Optional[str] = None
    rule_blocks: List["RuleBlock"] = field(default_factory=list)
    declares: List[DeclareDirective] = field(default_factory=list)
    sorts: List[SortDirective] = field(default_factory=list)
    subsorts: List[SubsortDirective] = field(default_factory=list)
    enums: List[EnumDirective] = field(default_factory=list)
    world_defs: List[WorldDefDirective] = field(default_factory=list)
    endorsements: List[EndorsesDirective] = field(default_factory=list)
    interprets_list: List[InterpretsDirective] = field(default_factory=list)
    interpretations: List[InterpretationDirective] = field(default_factory=list)
    shows: List[ShowDirective] = field(default_factory=list)
    encoding_notes: List[EncodingNoteDirective] = field(default_factory=list)
    constraint_defs: List[ConstraintDirective] = field(default_factory=list)
    warnings: List[str] = field(default_factory=list)


def _kv_pairs_to_dict(kv_pairs: list) -> Dict[str, Any]:
    """Convert a list of (key, value) tuples from kv_pair parsing into a dict."""
    result = {}
    for pair in kv_pairs:
        if isinstance(pair, tuple) and len(pair) == 2:
            result[pair[0]] = pair[1]
    return result


class HLLTransformer(Transformer):
    """Lark transformer that builds AST from parse tree."""

    def __init__(self):
        super().__init__()
        self.facts = []
        self.rules = []
        self.constraints = []
        self.world = None
        self.declares = []
        self.sort_directives = []
        self.subsorts = []
        self.enums = []
        self.world_defs = []
        self.endorsements = []
        self.interprets_list = []
        self.interpretations = []
        self.shows = []
        self.encoding_notes = []
        self.constraint_defs = []
        self.rule_blocks: List[RuleBlock] = []
        self._current_block: Optional[RuleBlock] = None
        self._warnings: List[str] = []
        self._world_count = 0

    def start(self, items):
        """Process the top-level start rule."""
        warnings = list(self._warnings)
        if self._world_count > 1:
            warnings.append(
                "Multiple @world directives found; only the last one takes effect. "
                "Use a single @world per file."
            )
        seen_ids: set = set()
        for block in self.rule_blocks:
            if block.rule_id in seen_ids:
                warnings.append(
                    f"Duplicate @rule ID '{block.rule_id}' — each rule block must have a unique ID."
                )
            seen_ids.add(block.rule_id)

        return ParseResult(
            facts=self.facts,
            rules=self.rules,
            constraints=self.constraints,
            world=self.world,
            rule_blocks=self.rule_blocks,
            declares=self.declares,
            sorts=self.sort_directives,
            subsorts=self.subsorts,
            enums=self.enums,
            world_defs=self.world_defs,
            endorsements=self.endorsements,
            interprets_list=self.interprets_list,
            interpretations=self.interpretations,
            shows=self.shows,
            encoding_notes=self.encoding_notes,
            constraint_defs=self.constraint_defs,
            warnings=warnings,
        )

    # ── Original directives ───────────────────────────────────────

    def world_directive(self, items):
        """Process world directive: @world(identifier)."""
        self._world_count += 1
        self.world = str(items[0])
        return None

    def rule_directive(self, items):
        """Process @rule(identifier). Opens a new metadata block."""
        block = RuleBlock(
            rule_id=str(items[0]),
            first_rule_idx=len(self.rules),
        )
        self.rule_blocks.append(block)
        self._current_block = block
        return None

    def makor_directive(self, items):
        """Process @makor([source_list]). Attaches to current rule block."""
        if self._current_block is None:
            self._warnings.append("Orphan @makor directive: no preceding @rule to attach to.")
            return None
        if self._current_block.sources is not None:
            self._warnings.append(
                f"Duplicate @makor in @rule({self._current_block.rule_id}); "
                f"only the last one takes effect."
            )
        self._current_block.sources = items[0]
        return None

    def madrega_directive(self, items):
        """Process @madrega(identifier). Attaches to current rule block."""
        if self._current_block is None:
            self._warnings.append("Orphan @madrega directive: no preceding @rule to attach to.")
            return None
        if self._current_block.madrega is not None:
            self._warnings.append(
                f"Duplicate @madrega in @rule({self._current_block.rule_id}); "
                f"only the last one takes effect."
            )
        self._current_block.madrega = str(items[0])
        return None

    def source_list(self, items):
        """Process list of sources."""
        return items

    def source(self, items):
        """Process a single source: identifier(string)."""
        source_type = str(items[0])
        source_ref = str(items[1]).strip('"')
        return (source_type, source_ref)

    # ── New declaration directives ────────────────────────────────

    def declare_directive(self, items):
        """Process @declare(name, [sorts], key=value, ...)."""
        name = str(items[0])
        signature = items[1]  # sort_list
        kv_pairs = [item for item in items[2:] if isinstance(item, tuple)]
        self.declares.append(
            DeclareDirective(name=name, signature=signature, kwargs=_kv_pairs_to_dict(kv_pairs))
        )
        return None

    def sort_directive(self, items):
        """Process @sort(name, domain, "description", key=value, ...)."""
        name = str(items[0])
        domain = str(items[1])
        description = str(items[2]).strip('"')
        kv_pairs = [item for item in items[3:] if isinstance(item, tuple)]
        self.sort_directives.append(
            SortDirective(
                name=name,
                domain=domain,
                description=description,
                kwargs=_kv_pairs_to_dict(kv_pairs),
            )
        )
        return None

    def subsort_directive(self, items):
        """Process @subsort(child, parent)."""
        self.subsorts.append(SubsortDirective(child=str(items[0]), parent=str(items[1])))
        return None

    def enum_directive(self, items):
        """Process @enum(type_name, [value1, value2, ...])."""
        name = str(items[0])
        values = items[1]  # id_list
        self.enums.append(EnumDirective(name=name, values=values))
        return None

    def world_def_directive(self, items):
        """Process @world_def(name[, parent_or_parents][, key=value, ...]).

        Parent is optional for root worlds (e.g. ``@world_def(base)``).
        A bare IDENTIFIER immediately after the name is a parent_spec (str);
        a bracketed list is a parent_spec (list); kv_pairs are tuples. This
        lets us distinguish the rootless-with-kwargs shape like
        ``@world_def(base, era="...")`` from the parent-plus-kwargs shape.
        """
        name = str(items[0])
        rest = items[1:]
        parents: list[str] = []
        # Parent is the first non-tuple item after name (tuples are kv_pairs).
        if rest and not isinstance(rest[0], tuple):
            parent_spec = rest[0]
            if isinstance(parent_spec, str):
                parents = [parent_spec]
            else:
                parents = list(parent_spec)
            rest = rest[1:]
        kv_pairs = [item for item in rest if isinstance(item, tuple)]
        self.world_defs.append(
            WorldDefDirective(name=name, parents=parents, kwargs=_kv_pairs_to_dict(kv_pairs))
        )
        return None

    def endorses_directive(self, items):
        """Process @endorses(world, proposition, key=value, ...).

        M12 Phase 12B.0: extract ``makor`` (list of ``(source_type, source_ref)``
        tuples) and ``madrega`` (identifier string) into dedicated
        ``EndorsesDirective`` fields so the emitter can synthesize companion
        rule-ids. Remaining kwargs stay in ``kwargs`` dict.
        """
        world = str(items[0])
        proposition = items[1]  # Atom
        kv_pairs = [item for item in items[2:] if isinstance(item, tuple)]
        kwargs = _kv_pairs_to_dict(kv_pairs)
        sources_raw = kwargs.pop("makor", [])
        madrega = kwargs.pop("madrega", "")
        # Normalize makor to list-of-tuples shape. Grammar path yields a
        # list of source_call tuples when `makor=[...]`. Guard against a
        # single bare source_call being passed (rare but legal via the
        # grammar since source_call is an alternative in kv_value).
        if isinstance(sources_raw, tuple) and len(sources_raw) == 2:
            sources: List[Tuple[str, str]] = [sources_raw]
        elif isinstance(sources_raw, list):
            sources = [s for s in sources_raw if isinstance(s, tuple) and len(s) == 2]
        else:
            sources = []
        self.endorsements.append(
            EndorsesDirective(
                world=world,
                proposition=proposition,
                sources=sources,
                madrega=str(madrega) if madrega else "",
                kwargs=kwargs,
            )
        )
        return None

    def interprets_directive(self, items):
        """Process @interprets(commentator, target)."""
        self.interprets_list.append(
            InterpretsDirective(commentator=str(items[0]), target=str(items[1]))
        )
        return None

    def interpretation_directive(self, items):
        """Process @interpretation(commentator, rule_id, action, condition) with optional sub-directives."""
        commentator = str(items[0])
        rule_id = str(items[1])
        action = str(items[2])
        condition = str(items[3])
        sources = None
        encoding_note = None
        for item in items[4:]:
            if isinstance(item, list):  # source_list from interp_makor
                sources = item
            elif isinstance(item, str):  # text from interp_encoding_note
                encoding_note = item
        self.interpretations.append(
            InterpretationDirective(
                commentator=commentator,
                rule_id=rule_id,
                action=action,
                condition=condition,
                sources=sources,
                encoding_note=encoding_note,
            )
        )
        return None

    def interp_makor(self, items):
        """Process @makor sub-directive within @interpretation."""
        return items[0]  # source_list already parsed

    def interp_encoding_note(self, items):
        """Process @encoding_note sub-directive within @interpretation."""
        return str(items[0]).strip('"')

    def show_directive(self, items):
        """Process @show(predicate/arity)."""
        self.shows.append(ShowDirective(predicate=str(items[0]), arity=int(str(items[1]))))
        return None

    def encoding_note_directive(self, items):
        """Process @encoding_note("text")."""
        self.encoding_notes.append(EncodingNoteDirective(text=str(items[0]).strip('"')))
        return None

    def constraint_directive(self, items):
        """Process @constraint(name, category, "description")."""
        self.constraint_defs.append(
            ConstraintDirective(
                name=str(items[0]),
                category=str(items[1]),
                description=str(items[2]).strip('"'),
            )
        )
        return None

    # ── Helper transformers for new grammar rules ─────────────────

    def sort_list(self, items):
        """Process a list of sort identifiers."""
        return [str(item) for item in items]

    def id_list(self, items):
        """Process a list of identifiers."""
        return [str(item) for item in items]

    def parent_spec(self, items):
        """Process parent specification (single or list)."""
        if len(items) == 1:
            item = items[0]
            if isinstance(item, list):
                return item  # id_list
            return str(item)  # single IDENTIFIER
        return items

    def kv_pair(self, items):
        """Process key=value pair."""
        key = str(items[0])
        value = items[1]
        return (key, value)

    def kv_value(self, items):
        """Process a keyword argument value."""
        if not items:
            return None
        val = items[0]
        if isinstance(val, Token):
            s = str(val)
            if val.type == "TRUE":
                return True
            if val.type == "FALSE":
                return False
            if s.startswith('"') and s.endswith('"'):
                return s.strip('"')
            # Try int
            try:
                return int(s)
            except ValueError:
                return s
        if isinstance(val, list):
            return val
        if isinstance(val, bool):
            return val
        return val

    def TRUE(self, token):
        """Process TRUE token."""
        return token

    def FALSE(self, token):
        """Process FALSE token."""
        return token

    def kv_list(self, items):
        """Process a list of keyword values."""
        return list(items)

    def source_call(self, items):
        """Process an IDENTIFIER("STRING") term inside a kv_value.

        Used to allow @endorses (and future directives) to carry
        structured `makor=[biur_hagra("yd:87:1"), ...]` arguments with
        the same (source_type, source_ref) shape as the top-level
        `@makor(source_list)` directive.
        """
        source_type = str(items[0])
        source_ref = str(items[1]).strip('"')
        return (source_type, source_ref)

    def constraint(self, items):
        """Process an integrity constraint: :- body."""
        body = items[0]  # body returns list of atoms
        c = Constraint(body=body)
        self.constraints.append(c)
        return c

    # ── Original rules/facts transformers ─────────────────────────

    def fact(self, items):
        """Process a fact."""
        atom = items[0]
        fact = Fact(predicate=atom.predicate, args=atom.args)
        self.facts.append(fact)
        return fact

    def rule(self, items):
        """Process a rule."""
        head = items[0]
        body = items[1]
        rule = Rule(head=head, body=body)
        self.rules.append(rule)
        return rule

    def head(self, items):
        """Process rule/fact head."""
        return items[0]

    def body(self, items):
        """Process rule body."""
        return items

    def literal(self, items):
        """Process a literal (pos_literal or neg_literal)."""
        return items[0]

    def pos_literal(self, items):
        """Process positive literal (non-negated atom)."""
        return items[0]

    def neg_literal(self, items):
        """Process negative literal (negated atom)."""
        atom = items[0]
        atom.negated = True
        return atom

    def comparison(self, items):
        """Process comparison: arith_expr CMP_OP arith_expr."""
        left = items[0]
        op = str(items[1])
        right = items[2]
        return Comparison(left=left, op=op, right=right)

    def arith_expr(self, items):
        """Process arithmetic expression: term (ARITH_OP term)*.

        If single term, return it as a string. Otherwise return ArithExpr.
        """
        if len(items) == 1:
            return self._term_to_string(items[0])
        # items alternate: term, op, term, op, term, ...
        terms = []
        ops = []
        for i, item in enumerate(items):
            if i % 2 == 0:
                terms.append(self._term_to_string(item))
            else:
                ops.append(str(item))
        return ArithExpr(terms=terms, ops=ops)

    def ARITH_OP(self, token):
        """Process arithmetic operator token."""
        return token

    def aggregate(self, items):
        """Process aggregate: AGG_FUNC { agg_elements }."""
        func = str(items[0]).lstrip("#")
        elements = items[1]  # list of (terms, conditions)
        return Aggregate(func=func, elements=elements)

    def AGG_FUNC(self, token):
        """Process aggregate function token."""
        return token

    def agg_elements(self, items):
        """Process aggregate elements separated by ;."""
        return list(items)

    def agg_element(self, items):
        """Process single aggregate element: terms : conditions."""
        terms = items[0]  # agg_terms
        conditions = items[1]  # agg_condition
        return (terms, conditions)

    def agg_terms(self, items):
        """Process aggregate term list."""
        return [self._term_to_string(item) for item in items]

    def agg_condition(self, items):
        """Process aggregate condition list."""
        return list(items)

    def agg_cond_literal(self, items):
        """Process a single aggregate condition literal."""
        return items[0]

    def CMP_OP(self, token):
        """Process comparison operator token."""
        return token

    def atom(self, items):
        """Process an atom."""
        predicate = str(items[0])
        args = []

        if len(items) > 1:
            args = items[1]  # term_list returns list of terms

        return Atom(predicate=predicate, args=args, negated=False)

    def term_list(self, items):
        """Process term list."""
        return [self._term_to_string(item) for item in items]

    def term(self, items):
        """Process a term."""
        if len(items) == 1:
            return items[0]
        else:
            name = str(items[0])
            args = items[1]
            args_str = ", ".join(self._term_to_string(arg) for arg in args)
            return f"{name}({args_str})"

    def variable(self, items):
        """Process a variable."""
        return items[0]

    def _term_to_string(self, term):
        """Convert a term to string representation.

        STRING tokens preserve their quotes so that compound terms like
        sa("yd:87:1") round-trip correctly through parser → emitter.
        Aggregate and ArithExpr objects return their own __str__.
        """
        if isinstance(term, (Aggregate, ArithExpr)):
            return term  # Keep as typed object, emit handles it
        if isinstance(term, Token):
            return str(term)
        elif isinstance(term, str):
            return term
        else:
            return str(term)

    # Terminal handlers
    def IDENTIFIER(self, token):
        """Process IDENTIFIER token."""
        return token

    def UPPER_IDENTIFIER(self, token):
        """Process UPPER_IDENTIFIER (variable) token."""
        return token

    def STRING(self, token):
        """Process STRING token."""
        return token

    def NUMBER(self, token):
        """Process NUMBER token."""
        return token


class HLLParser:
    """Main HLL parser class."""

    def __init__(self):
        """Initialize parser with grammar."""
        grammar_path = Path(__file__).parent.parent / "grammar.lark"
        with open(grammar_path, "r") as f:
            grammar = f.read()

        self.parser = Lark(
            grammar,
            parser="lalr",
            start="start",
        )

    # Directive syntax reference for contextual error messages.
    # Maps directive name → (syntax_template, positional_args_description)
    _DIRECTIVE_SYNTAX = {
        "@sort": (
            '@sort(name, domain, "description", hebrew="...", english="...")',
            "3rd argument must be a quoted string (description), "
            "followed by optional key=value pairs. "
            "Domains: physical, normative, classification, temporal, meta",
        ),
        "@declare": (
            '@declare(name, [sort1, sort2, ...], hebrew="...", english="...")',
            "2nd argument must be a bracketed sort list [sort1, sort2], "
            "followed by required hebrew= and english= keyword pairs",
        ),
        "@enum": (
            "@enum(sort_name, [value1, value2, ...])",
            "2nd argument must be a bracketed value list [val1, val2, ...]",
        ),
        "@subsort": (
            "@subsort(child_sort, parent_sort)",
            "Exactly 2 identifiers: child sort and parent sort",
        ),
        "@world_def": (
            "@world_def(world_name, parent) or @world_def(world_name, [parent1, parent2])",
            "2nd argument is a parent world name or bracketed list of parents",
        ),
        "@endorses": (
            '@endorses(world, predicate(args), when="...")',
            "2nd argument is an atom (predicate with args), followed by optional key=value pairs",
        ),
        "@interprets": (
            "@interprets(commentator, authority)",
            "Exactly 2 identifiers: commentator and authority names",
        ),
        "@interpretation": (
            "@interpretation(commentator, rule_id, action, parameter)",
            "Exactly 4 identifiers. "
            "Actions: adds_condition, removes_condition, restricts_scope, expands_scope",
        ),
        "@world": ("@world(world_name)", "Single identifier: the world name"),
        "@rule": ("@rule(rule_id)", "Single identifier: the rule ID"),
        "@makor": (
            '@makor([source_type("reference"), ...])',
            'Bracketed list of source citations, each as type("ref")',
        ),
        "@madrega": (
            "@madrega(level)",
            "Single identifier. Levels: d_oraita, d_rabanan, minhag, chumra",
        ),
        "@show": ("@show(predicate/arity)", "Predicate name, slash, integer arity"),
        "@encoding_note": (
            '@encoding_note("explanation text")',
            "Single quoted string with the rationale",
        ),
        "@constraint": (
            '@constraint(name, category, "description")',
            "3 arguments: name, category (integrity/disjointness/completeness), "
            "and a quoted description string",
        ),
    }

    def parse(self, source: str) -> ParseResult:
        """Parse HLL source code into AST.

        Args:
            source: HLL source code string

        Returns:
            ParseResult containing facts, rules, and directives

        Raises:
            ParseError: If parsing fails with a detailed, actionable message
        """
        try:
            tree = self.parser.parse(source)
            transformer = HLLTransformer()
            result: ParseResult = transformer.transform(tree)
            return result

        except (UnexpectedToken, UnexpectedCharacters) as e:
            raise ParseError(self._format_parse_error(e, source)) from e
        except LarkError as e:
            raise ParseError(f"Parse error: {e}") from e
        except Exception as e:
            raise ParseError(f"Unexpected error during parsing: {e}") from e

    def _format_parse_error(self, e: "UnexpectedToken | UnexpectedCharacters", source: str) -> str:
        """Format a Lark parse error into an actionable message.

        Detects which directive the user was writing and shows
        the correct syntax so the agent can fix the error directly.
        """
        line_num = getattr(e, "line", None)
        col = getattr(e, "column", None)

        # Get the source line
        lines = source.splitlines()
        error_line = lines[line_num - 1].rstrip() if line_num and line_num <= len(lines) else ""

        # Build location string
        loc = f"line {line_num}" if line_num else "unknown location"
        if col:
            loc += f", column {col}"

        # Detect which directive is being parsed
        directive_name = None
        for d in self._DIRECTIVE_SYNTAX:
            if error_line.lstrip().startswith(d):
                directive_name = d
                break

        # Build the error message
        parts = [f"Parse error at {loc}:"]

        # Show the offending line with a pointer
        if error_line:
            parts.append(f"  {error_line}")
            if col:
                parts.append(f"  {' ' * (col - 1)}^")

        # Token-specific message
        if isinstance(e, UnexpectedToken):
            token = e.token
            expected = e.expected
            if token.type == "$END":
                parts.append("Unexpected end of input.")
            else:
                parts.append(f"Unexpected {token.type.lower()} '{token}' here.")
            if expected:
                human = [self._terminal_name(t) for t in sorted(expected)]
                parts.append(f"Expected: {', '.join(human)}")
        else:
            parts.append(str(e).split("\n")[0])

        # Directive-specific help
        if directive_name:
            syntax, help_text = self._DIRECTIVE_SYNTAX[directive_name]
            parts.append("")
            parts.append(f"Correct syntax for {directive_name}:")
            parts.append(f"  {syntax}")
            parts.append(f"  ({help_text})")

        return "\n".join(parts)

    @staticmethod
    def _terminal_name(terminal: str) -> str:
        """Convert Lark terminal names to human-readable descriptions."""
        names = {
            "STRING": 'a quoted string ("...")',
            "IDENTIFIER": "an identifier (lowercase name)",
            "NUMBER": "a number",
            "COMMA": "a comma (,)",
            "RPAR": "a closing parenthesis ())",
            "LPAR": "an opening parenthesis (()",
            "LSQB": "an opening bracket ([)",
            "RSQB": "a closing bracket (])",
            "DOT": "a period (.)",
            "CMP_OP": "a comparison operator (=, !=, <, >, <=, >=)",
            "ARITH_OP": "an arithmetic operator (+, -, *, /)",
            "COLON": "a colon (:)",
            "SEMICOLON": "a semicolon (;)",
            "RBRACE": "a closing brace (})",
            "SLASH": "a slash (/)",
        }
        return names.get(terminal, terminal)
