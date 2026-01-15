"""
ASP Emitter for HLL.
Transforms HLL AST to normalized ASP code.
"""
from core.dsl.compiler.parser import ParseResult, Rule, Fact, Atom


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
        if ast.world or ast.rule_id:
            lines.append("")

        # Emit rule metadata if present
        if ast.rule_id:
            lines.append(f"rule({ast.rule_id}).")

            if ast.world:
                lines.append(f"scope({ast.rule_id}, {ast.world}).")

            if ast.sources:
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
