"""
ASP Emitter for HLL.
Transforms HLL AST to normalized ASP code.
"""

from typing import List

from mistaber.dsl.compiler.parser import (
    Aggregate,
    ArithExpr,
    Atom,
    Comparison,
    Constraint,
    Fact,
    ParseResult,
    Rule,
    RuleBlock,
)


class EmitterError(Exception):
    """Raised when emission fails due to invalid input."""

    pass


class ASPEmitter:
    """
    Emits ASP code from HLL AST.
    Handles world scoping, makor metadata, xclingo2 annotations,
    and new declaration directives.
    """

    # Characters that could be used for ASP code injection
    DANGEROUS_CHARS = {";", "\n", "\r", "%", ".", ":-", "#"}

    # Typographic characters we replace with ASCII equivalents before emitting
    # comments, because asprin's lexer rejects non-ASCII bytes even inside `%`
    # comments (clingo itself is UTF-8 tolerant, but asprin 3.x is not).
    _TYPOGRAPHIC_REPLACEMENTS = {
        "\u2014": "--",  # em dash
        "\u2013": "-",  # en dash
        "\u2212": "-",  # minus sign
        "\u2018": "'",  # left single quote
        "\u2019": "'",  # right single quote
        "\u201c": '"',  # left double quote
        "\u201d": '"',  # right double quote
        "\u2026": "...",  # horizontal ellipsis
        "\u00a0": " ",  # non-breaking space
        "\u2192": "->",  # right arrow
        "\u2190": "<-",  # left arrow
    }

    @classmethod
    def _ascii_safe_comment(cls, text: str) -> str:
        """Return an ASCII-only rendering of comment text.

        Asprin's lexer rejects any non-ASCII byte, even inside `%` line comments.
        We transliterate common typographic punctuation (em dash, smart quotes,
        ellipsis, etc.) and strip remaining non-ASCII characters (e.g. Hebrew)
        from emitted comments. Full Unicode is preserved in the .hll source and
        in dashboard-facing YAML; only the comment bytes written to .lp are
        ASCII-sanitized to keep the toolchain portable.
        """
        if not text:
            return ""
        for ch, repl in cls._TYPOGRAPHIC_REPLACEMENTS.items():
            text = text.replace(ch, repl)
        # Drop any remaining non-ASCII bytes (Hebrew, symbols, etc.)
        return text.encode("ascii", "ignore").decode("ascii")

    @staticmethod
    def _sanitize_argument(arg: str) -> str:
        """Sanitize an argument to prevent ASP code injection."""
        if not arg:
            return arg

        for char in [";", "\n", "\r", "%", "#"]:
            if char in arg:
                raise EmitterError(
                    f"Invalid character '{char}' in argument '{arg}'. "
                    f"Arguments cannot contain: ; \\n \\r % # or :-"
                )

        if ":-" in arg or "." in arg:
            if not (arg.replace(".", "").replace("-", "").isdigit() or "(" in arg):
                raise EmitterError(
                    f"Invalid sequence in argument '{arg}'. "
                    f"Arguments cannot contain ASP operators like ':-' or standalone '.'"
                )

        return arg

    @staticmethod
    def _validate_identifier(identifier: str, context: str) -> None:
        """Validate an identifier (predicate name, world, rule_id, etc.)."""
        if not identifier:
            raise EmitterError(f"{context} cannot be empty")

        for char in [";", "\n", "\r", "%", "#", ".", ":", "(", ")"]:
            if char in identifier:
                raise EmitterError(f"Invalid character '{char}' in {context} '{identifier}'")

        if not (identifier[0].islower() or identifier[0] == "_"):
            raise EmitterError(
                f"{context} '{identifier}' must start with lowercase letter or underscore"
            )

    def emit(self, ast: ParseResult) -> str:
        """Emit ASP code from HLL AST."""
        if ast is None:
            raise EmitterError("ParseResult cannot be None")

        lines: List[str] = []

        # Header comment
        if ast.world:
            self._validate_identifier(ast.world, "World identifier")
            lines.append(f"% World: {ast.world}")
        if ast.rule_blocks:
            block_ids = ", ".join(b.rule_id for b in ast.rule_blocks)
            lines.append(f"% Rule IDs: {block_ids}")
        if ast.world or ast.rule_blocks:
            lines.append("")

        # Emit encoding notes as comments
        for note in ast.encoding_notes:
            for note_line in note.text.split("\n"):
                lines.append(f"% Encoding note: {self._ascii_safe_comment(note_line.strip())}")
            lines.append("")

        # Emit world definitions
        for wd in ast.world_defs:
            self._validate_identifier(wd.name, "World name")
            lines.append(f"% World definition: {wd.name}")
            lines.append(f"world({wd.name}).")
            for parent in wd.parents:
                self._validate_identifier(parent, "Parent world")
                lines.append(f"accessible({wd.name}, {parent}).")
            # Emit optional metadata
            era = wd.kwargs.get("era")
            if era:
                lines.append(f'world_era({wd.name}, "{era}").')
            endorsement = wd.kwargs.get("endorsement")
            if endorsement:
                lines.append(f"world_endorsement_mode({wd.name}, {endorsement}).")
            awareness = wd.kwargs.get("awareness", [])
            for other in awareness:
                lines.append(f"world_aware_of({wd.name}, {other}).")
            enc_note = wd.kwargs.get("encoding_note")
            if enc_note:
                lines.append(f"% Encoding note: {self._ascii_safe_comment(enc_note)}")
            lines.append("")

        # Emit interprets directives
        for interp in ast.interprets_list:
            self._validate_identifier(interp.commentator, "Commentator")
            self._validate_identifier(interp.target, "Interpretation target")
            lines.append(f"interprets({interp.commentator}, {interp.target}).")

        # Emit interpretation directives
        for interpretation in ast.interpretations:
            self._validate_identifier(interpretation.commentator, "Commentator")
            self._validate_identifier(interpretation.rule_id, "Rule ID")
            self._validate_identifier(interpretation.action, "Interpretation action")
            self._validate_identifier(interpretation.condition, "Interpretation condition")
            lines.append(
                f"{interpretation.action}({interpretation.commentator}, {interpretation.rule_id}, {interpretation.condition})."
            )
            # Emit makor for interpretation if provided
            if interpretation.sources:
                for source_type, source_ref in interpretation.sources:
                    self._validate_identifier(source_type, "Source type")
                    self._sanitize_argument(source_ref)
                    lines.append(
                        f'makor(interpretation({interpretation.commentator}, {interpretation.rule_id}), {source_type}("{source_ref}")).'
                    )
            # Emit encoding note if provided
            if interpretation.encoding_note:
                lines.append(
                    f"% Interpretation note: {self._ascii_safe_comment(interpretation.encoding_note)}"
                )

        # Emit endorsements with M12 Phase 12B.0 runtime provenance attribution.
        # Each @endorses synthesizes a deterministic stable rule-id and emits
        # rule/scope/makor/madrega facts plus a companion endorses_rule/3 atom
        # so holds_via_rule/5 can attribute inheritance chains to a first-hop
        # rule. Severity predicates ({issur, chumra, forbidden}) MUST carry a
        # `madrega`; all @endorses MUST carry `makor`. Empty-source attribution
        # is forbidden (user-approved M12 Phase 12B constraint — recreates M11
        # attribution gap otherwise).
        severity_preds = {"issur", "chumra", "forbidden"}
        for idx, endorse in enumerate(ast.endorsements):
            self._validate_identifier(endorse.world, "World")
            prop_str = self._emit_atom(endorse.proposition)
            rule_id = f"r_endorse_{endorse.world}_{idx}"
            self._validate_identifier(rule_id, "Synthesized endorse rule ID")

            head_pred = endorse.proposition.predicate
            if head_pred in severity_preds and not endorse.madrega:
                raise EmitterError(
                    f"@endorses directive at world {endorse.world!r} emits severity "
                    f"predicate {head_pred!r} but has no `madrega=` kwarg. Structured "
                    f"severity metadata required (M12 Phase 12B.0 constraint)."
                )
            if not endorse.sources:
                raise EmitterError(
                    f"@endorses directive at world {endorse.world!r} with proposition "
                    f"{prop_str!r} has no `makor=` kwarg. Structured source metadata "
                    f"required; empty-source attribution forbidden "
                    f"(M12 Phase 12B.0 constraint)."
                )

            # Emit rule metadata block.
            lines.append(f"rule({rule_id}).")
            lines.append(f"scope({rule_id}, {endorse.world}).")
            for source_type, source_ref in endorse.sources:
                self._validate_identifier(source_type, "Source type")
                self._sanitize_argument(source_ref)
                lines.append(f'makor({rule_id}, {source_type}("{source_ref}")).')
            if endorse.madrega:
                self._validate_identifier(endorse.madrega, "Madrega value")
                lines.append(f"madrega({rule_id}, {endorse.madrega}).")

            # Emit endorses body + companion endorses_rule/3 with rule-id.
            when = endorse.kwargs.get("when")
            if when:
                lines.append(f"endorses({endorse.world}, {prop_str}) :- {when}.")
                lines.append(
                    f"endorses_rule({endorse.world}, {prop_str}, {rule_id}) :- {when}."
                )
            else:
                lines.append(f"endorses({endorse.world}, {prop_str}).")
                lines.append(f"endorses_rule({endorse.world}, {prop_str}, {rule_id}).")

            enc_note = endorse.kwargs.get("encoding_note")
            if enc_note:
                lines.append(f"% Endorsement note: {self._ascii_safe_comment(enc_note)}")

        # Emit constraint definitions (just the comment/metadata)
        for cdef in ast.constraint_defs:
            lines.append(
                f"% Constraint: {cdef.name} ({cdef.category}) -- "
                f"{self._ascii_safe_comment(cdef.description)}"
            )

        # Separator if we had directives
        if ast.world_defs or ast.interprets_list or ast.interpretations or ast.endorsements:
            lines.append("")

        # Emit rule metadata for each block
        for block in ast.rule_blocks:
            self._validate_identifier(block.rule_id, "Rule ID")
            lines.append(f"rule({block.rule_id}).")

            if ast.world:
                lines.append(f"scope({block.rule_id}, {ast.world}).")

            if block.sources:
                for source_type, source_ref in block.sources:
                    self._validate_identifier(source_type, "Source type")
                    self._sanitize_argument(source_ref)
                    lines.append(f'makor({block.rule_id}, {source_type}("{source_ref}")).')

            if block.madrega:
                self._validate_identifier(block.madrega, "Madrega value")
                lines.append(f"madrega({block.rule_id}, {block.madrega}).")

            lines.append("")

        # Emit facts
        for fact in ast.facts:
            lines.append(self._emit_fact(fact))

        # Emit rules with per-block trace annotations.
        #
        # M12 Phase 12B.0: when an @rule-block-owned rule has head predicate
        # `asserts` or `endorses`, emit a companion `asserts_rule/3` or
        # `endorses_rule/3` rule with the block's rule-id as the attribution
        # argument. These companion atoms feed holds_via_rule/5 in the kripke
        # layer for runtime source-chain provenance.
        companion_heads = {"asserts", "endorses"}
        for i, rule in enumerate(ast.rules):
            owner = self._get_block_for_rule(i, ast.rule_blocks)
            if owner:
                trace_msg = self._generate_trace_message(rule, owner.rule_id)
                lines.append(f'%!trace_rule {{"{trace_msg}"}}')
            lines.append(self._emit_rule(rule))

            if owner and rule.head.predicate in companion_heads:
                if len(rule.head.args) != 2:
                    raise EmitterError(
                        f"Expected {rule.head.predicate}/2 head with 2 args "
                        f"(world, proposition) for companion emission; got "
                        f"{len(rule.head.args)} args on rule owned by "
                        f"{owner.rule_id!r}."
                    )
                companion_pred = f"{rule.head.predicate}_rule"
                w_arg = self._sanitize_argument(rule.head.args[0])
                p_arg = self._sanitize_argument(rule.head.args[1])
                if rule.body:
                    body_parts = [self._emit_body_literal(lit) for lit in rule.body]
                    body = ", ".join(body_parts)
                    lines.append(
                        f"{companion_pred}({w_arg}, {p_arg}, {owner.rule_id}) :- {body}."
                    )
                else:
                    lines.append(
                        f"{companion_pred}({w_arg}, {p_arg}, {owner.rule_id})."
                    )

        # Emit constraints
        for constraint in ast.constraints:
            lines.append(self._emit_constraint(constraint))

        # Emit #show directives
        for show in ast.shows:
            self._validate_identifier(show.predicate, "Show predicate")
            lines.append(f"#show {show.predicate}/{show.arity}.")

        # NOTE: We intentionally do NOT auto-generate #show directives.
        # When multiple .lp files are loaded together, auto-generated #show
        # directives restrict clingo output to only declared predicates,
        # hiding atoms from other sources (test programs, external rules).
        # Use explicit @show directives in .hll files when needed.

        return "\n".join(lines)

    @staticmethod
    def _get_block_for_rule(rule_idx: int, blocks: List[RuleBlock]) -> "RuleBlock | None":
        """Find the RuleBlock that owns the ASP rule at the given index.

        Each block owns rules from its first_rule_idx up to (but not including)
        the next block's first_rule_idx.
        """
        owner = None
        for block in blocks:
            if block.first_rule_idx <= rule_idx:
                owner = block
            else:
                break
        return owner

    def _emit_fact(self, fact: Fact) -> str:
        """Emit a single fact."""
        self._validate_identifier(fact.predicate, "Fact predicate")

        if fact.args:
            sanitized_args = [self._sanitize_argument(arg) for arg in fact.args]
            args_str = ", ".join(sanitized_args)
            return f"{fact.predicate}({args_str})."
        return f"{fact.predicate}."

    def _emit_rule(self, rule: Rule) -> str:
        """Emit a single rule."""
        head = self._emit_atom(rule.head)
        if not rule.body:
            return f"{head}."

        body_parts = [self._emit_body_literal(lit) for lit in rule.body]
        body = ", ".join(body_parts)
        return f"{head} :- {body}."

    def _emit_constraint(self, constraint: Constraint) -> str:
        """Emit an integrity constraint."""
        body_parts = [self._emit_body_literal(lit) for lit in constraint.body]
        body = ", ".join(body_parts)
        return f":- {body}."

    def _emit_body_literal(self, lit) -> str:
        """Emit a body literal (atom, comparison, or arithmetic)."""
        if isinstance(lit, Comparison):
            left = self._emit_arith(lit.left)
            right = self._emit_arith(lit.right)
            return f"{left} {lit.op} {right}"
        return self._emit_atom(lit)

    @staticmethod
    def _emit_arith(expr) -> str:
        """Emit an arithmetic expression or plain term."""
        if isinstance(expr, ArithExpr):
            return str(expr)
        if isinstance(expr, Aggregate):
            return str(expr)
        return str(expr)

    def _emit_atom(self, atom: Atom) -> str:
        """Emit a single atom."""
        self._validate_identifier(atom.predicate, "Atom predicate")

        prefix = "not " if atom.negated else ""
        if atom.args:
            sanitized_args = [self._sanitize_argument(arg) for arg in atom.args]
            args_str = ", ".join(sanitized_args)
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
