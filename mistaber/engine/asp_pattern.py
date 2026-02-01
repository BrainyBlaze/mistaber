"""Minimal ASP term parser + unifier.

The engine needs to match user query patterns (e.g. `holds(issur(achiila,X,B),W)`)
against solver atoms. We keep this dependency-free so it can be unit tested even
when clingo isn't installed.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple


@dataclass(frozen=True)
class Term:
    kind: str  # "fun" | "const" | "var" | "wild" | "int" | "str"
    name: str = ""
    args: Tuple["Term", ...] = ()
    value: object = None


class _Tokenizer:
    def __init__(self, text: str):
        self.text = text
        self.i = 0

    def _skip_ws(self) -> None:
        while self.i < len(self.text) and self.text[self.i].isspace():
            self.i += 1

    def peek(self) -> str:
        self._skip_ws()
        return self.text[self.i] if self.i < len(self.text) else ""

    def consume(self, ch: str) -> None:
        self._skip_ws()
        if self.i >= len(self.text) or self.text[self.i] != ch:
            raise ValueError(f"Expected '{ch}' at position {self.i}")
        self.i += 1

    def read_ident(self) -> str:
        self._skip_ws()
        if self.i >= len(self.text):
            raise ValueError("Unexpected end of input while reading identifier")
        c = self.text[self.i]
        if not (c.isalpha() or c == "_"):
            raise ValueError(f"Expected identifier at position {self.i}")
        start = self.i
        self.i += 1
        while self.i < len(self.text):
            c = self.text[self.i]
            if c.isalnum() or c == "_":
                self.i += 1
                continue
            break
        return self.text[start : self.i]

    def read_int(self) -> int:
        self._skip_ws()
        start = self.i
        if start >= len(self.text) or not self.text[start].isdigit():
            raise ValueError(f"Expected integer at position {self.i}")
        while self.i < len(self.text) and self.text[self.i].isdigit():
            self.i += 1
        return int(self.text[start : self.i])

    def read_string(self) -> str:
        self._skip_ws()
        if self.peek() != '"':
            raise ValueError(f"Expected string at position {self.i}")
        self.i += 1  # opening quote
        out: List[str] = []
        while self.i < len(self.text):
            c = self.text[self.i]
            self.i += 1
            if c == '"':
                return "".join(out)
            if c == "\\":
                if self.i >= len(self.text):
                    raise ValueError("Unterminated escape in string")
                out.append(self.text[self.i])
                self.i += 1
                continue
            out.append(c)
        raise ValueError("Unterminated string literal")

    def eof(self) -> bool:
        self._skip_ws()
        return self.i >= len(self.text)


def parse_term(text: str) -> Term:
    """Parse a single ASP term/atom from text.

    Supports:
    - identifiers / constants: `base`, `ashk_mb`
    - variables: `X`, `World`
    - anonymous variables: `_` and `_Anything` (treated as wildcards)
    - integers: `60`
    - strings: `"yd:87:3"`
    - nested terms: `holds(issur(achiila,M,d_oraita),mechaber)`
    """

    tok = _Tokenizer(text)
    term = _parse_term(tok)

    # Allow trailing '.' in source facts.
    if tok.peek() == ".":
        tok.consume(".")

    if not tok.eof():
        raise ValueError(f"Unexpected trailing input at position {tok.i}")
    return term


def _parse_term(tok: _Tokenizer) -> Term:
    c = tok.peek()

    if not c:
        raise ValueError("Empty input")

    if c == '"':
        return Term(kind="str", value=tok.read_string())

    if c.isdigit():
        return Term(kind="int", value=tok.read_int())

    # identifier / variable / functor
    ident = tok.read_ident()

    # Function term
    if tok.peek() == "(":
        tok.consume("(")
        args: List[Term] = []
        if tok.peek() != ")":
            while True:
                args.append(_parse_term(tok))
                if tok.peek() == ",":
                    tok.consume(",")
                    continue
                break
        tok.consume(")")
        return Term(kind="fun", name=ident, args=tuple(args))

    # Variables start uppercase in our DSL, and underscore-prefixed vars are
    # treated as wildcards (ASP anonymous variable convention).
    if ident[0].isupper():
        return Term(kind="var", name=ident)
    if ident[0] == "_":
        return Term(kind="wild", name=ident)
    return Term(kind="const", name=ident)


def term_to_source(term: Term) -> str:
    """Return a compact, canonical string form (no whitespace)."""
    if term.kind == "fun":
        inner = ",".join(term_to_source(a) for a in term.args)
        return f"{term.name}({inner})"
    if term.kind == "const":
        return term.name
    if term.kind == "var":
        return term.name
    if term.kind == "wild":
        return term.name
    if term.kind == "int":
        return str(term.value)
    if term.kind == "str":
        s = str(term.value)
        s = s.replace("\\", "\\\\").replace('"', '\\"')
        return f'"{s}"'
    raise ValueError(f"Unknown term kind: {term.kind}")


def unify_terms(pattern: Term, candidate: Term) -> Optional[Dict[str, str]]:
    """Unify pattern against candidate; return variable bindings as strings."""
    env: Dict[str, Term] = {}
    if _unify(pattern, candidate, env):
        return {k: term_to_source(v) for k, v in env.items()}
    return None


def _unify(pattern: Term, candidate: Term, env: Dict[str, Term]) -> bool:
    # Wildcards match anything and do not bind.
    if pattern.kind == "wild":
        return True

    # Variables bind once, then must match their bound value.
    if pattern.kind == "var":
        bound = env.get(pattern.name)
        if bound is None:
            env[pattern.name] = candidate
            return True
        return bound == candidate

    # Atoms/terms must match by kind and value.
    if pattern.kind != candidate.kind:
        return False

    if pattern.kind == "const":
        return pattern.name == candidate.name

    if pattern.kind == "int":
        return pattern.value == candidate.value

    if pattern.kind == "str":
        return pattern.value == candidate.value

    if pattern.kind == "fun":
        if pattern.name != candidate.name:
            return False
        if len(pattern.args) != len(candidate.args):
            return False
        for p, c in zip(pattern.args, candidate.args):
            if not _unify(p, c, env):
                return False
        return True

    return False

