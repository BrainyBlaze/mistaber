"""HLL Parser - Transforms source code into AST using Lark grammar."""

from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Tuple

from lark import Lark, Token, Transformer
from lark.exceptions import LarkError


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
    body: List[Atom] = field(default_factory=list)


@dataclass
class ParseResult:
    """Result of parsing HLL source code."""

    facts: List[Fact] = field(default_factory=list)
    rules: List[Rule] = field(default_factory=list)
    world: Optional[str] = None
    rule_id: Optional[str] = None
    sources: Optional[List[Tuple[str, str]]] = None
    madrega: Optional[str] = None


class HLLTransformer(Transformer):
    """Lark transformer that builds AST from parse tree."""

    def __init__(self):
        super().__init__()
        self.facts = []
        self.rules = []
        self.world = None
        self.rule_id = None
        self.sources = []
        self.madrega = None

    def start(self, items):
        """Process the top-level start rule."""
        # Items are already processed by their respective rules
        return ParseResult(
            facts=self.facts,
            rules=self.rules,
            world=self.world,
            rule_id=self.rule_id,
            sources=self.sources if self.sources else None,
            madrega=self.madrega,
        )

    def world_directive(self, items):
        """Process world directive: @world(identifier)."""
        self.world = str(items[0])
        return None

    def rule_directive(self, items):
        """Process rule directive: @rule(identifier)."""
        self.rule_id = str(items[0])
        return None

    def makor_directive(self, items):
        """Process makor directive: @makor([source_list])."""
        # items[0] is the source_list
        self.sources = items[0]
        return None

    def madrega_directive(self, items):
        """Process madrega directive: @madrega(identifier)."""
        self.madrega = str(items[0])
        return None

    def source_list(self, items):
        """Process list of sources."""
        return items  # Return list of (type, ref) tuples

    def source(self, items):
        """Process a single source: identifier(string)."""
        source_type = str(items[0])
        source_ref = str(items[1]).strip('"')
        return (source_type, source_ref)

    def fact(self, items):
        """Process a fact."""
        # items[0] is the head (atom)
        atom = items[0]
        fact = Fact(predicate=atom.predicate, args=atom.args)
        self.facts.append(fact)
        return fact

    def rule(self, items):
        """Process a rule."""
        # items[0] is head, items[1] is body (list of atoms)
        head = items[0]
        body = items[1]
        rule = Rule(head=head, body=body)
        self.rules.append(rule)
        return rule

    def head(self, items):
        """Process rule/fact head."""
        return items[0]  # Return the atom

    def body(self, items):
        """Process rule body."""
        return items  # Return list of literals (atoms)

    def literal(self, items):
        """Process a literal (pos_literal or neg_literal)."""
        # Items[0] is either pos_literal or neg_literal result
        return items[0]

    def pos_literal(self, items):
        """Process positive literal (non-negated atom)."""
        return items[0]  # Return the atom as-is

    def neg_literal(self, items):
        """Process negative literal (negated atom)."""
        atom = items[0]
        atom.negated = True
        return atom

    def atom(self, items):
        """Process an atom."""
        predicate = str(items[0])
        args = []

        if len(items) > 1:
            # Has arguments
            args = items[1]  # term_list returns list of terms

        return Atom(predicate=predicate, args=args, negated=False)

    def term_list(self, items):
        """Process term list."""
        return [self._term_to_string(item) for item in items]

    def term(self, items):
        """Process a term."""
        if len(items) == 1:
            # Simple identifier, string, number, or variable
            return items[0]
        else:
            # Compound term: identifier(term_list)
            name = str(items[0])
            args = items[1]
            # Represent compound term as string for now
            args_str = ",".join(self._term_to_string(arg) for arg in args)
            return f"{name}({args_str})"

    def variable(self, items):
        """Process a variable."""
        return items[0]

    def _term_to_string(self, term):
        """Convert a term to string representation."""
        if isinstance(term, Token):
            value = str(term)
            # Remove quotes from strings
            if value.startswith('"') and value.endswith('"'):
                return value.strip('"')
            return value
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
        # Load grammar from file
        grammar_path = Path(__file__).parent.parent / "grammar.lark"
        with open(grammar_path, "r") as f:
            grammar = f.read()

        # Create Lark parser
        self.parser = Lark(
            grammar,
            parser="lalr",
            start="start",
        )

    def parse(self, source: str) -> ParseResult:
        """Parse HLL source code into AST.

        Args:
            source: HLL source code string

        Returns:
            ParseResult containing facts, rules, and directives

        Raises:
            ParseError: If parsing fails
        """
        try:
            # Parse source code
            tree = self.parser.parse(source)

            # Transform parse tree to AST
            transformer = HLLTransformer()
            result: ParseResult = transformer.transform(tree)

            return result

        except LarkError as e:
            raise ParseError(f"Parse error: {e}") from e
        except Exception as e:
            raise ParseError(f"Unexpected error during parsing: {e}") from e
