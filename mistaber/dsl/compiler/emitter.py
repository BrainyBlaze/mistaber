"""
ASP Emitter for HLL.
Transforms HLL AST to normalized ASP code.
"""
from typing import List
from mistaber.dsl.compiler.parser import ParseResult, Rule, Fact, Atom


class EmitterError(Exception):
    """Raised when emission fails due to invalid input."""
    pass


class ASPEmitter:
    """
    Emits ASP code from HLL AST.
    Handles world scoping, makor metadata, and xclingo2 annotations.
    """

    # Characters that could be used for ASP code injection
    DANGEROUS_CHARS = {';', '\n', '\r', '%', '.', ':-', '#'}

    @staticmethod
    def _sanitize_argument(arg: str) -> str:
        """Sanitize an argument to prevent ASP code injection.

        Args:
            arg: Argument string to sanitize

        Returns:
            Sanitized argument string

        Raises:
            EmitterError: If argument contains dangerous characters
        """
        if not arg:
            return arg

        # Check for dangerous characters
        for char in [';', '\n', '\r', '%', '#']:
            if char in arg:
                raise EmitterError(
                    f"Invalid character '{char}' in argument '{arg}'. "
                    f"Arguments cannot contain: ; \\n \\r % # or :-"
                )

        # Check for ASP operators that could inject code
        if ':-' in arg or '.' in arg:
            # Allow dots in numbers and compound terms, but not standalone
            if not (arg.replace('.', '').replace('-', '').isdigit() or '(' in arg):
                raise EmitterError(
                    f"Invalid sequence in argument '{arg}'. "
                    f"Arguments cannot contain ASP operators like ':-' or standalone '.'"
                )

        return arg

    @staticmethod
    def _validate_identifier(identifier: str, context: str) -> None:
        """Validate an identifier (predicate name, world, rule_id, etc.).

        Args:
            identifier: Identifier to validate
            context: Context description for error messages

        Raises:
            EmitterError: If identifier is invalid
        """
        if not identifier:
            raise EmitterError(f"{context} cannot be empty")

        # Check for dangerous characters
        for char in [';', '\n', '\r', '%', '#', '.', ':', '(', ')']:
            if char in identifier:
                raise EmitterError(
                    f"Invalid character '{char}' in {context} '{identifier}'"
                )

        # Identifier should start with lowercase letter or underscore
        if not (identifier[0].islower() or identifier[0] == '_'):
            raise EmitterError(
                f"{context} '{identifier}' must start with lowercase letter or underscore"
            )

    def emit(self, ast: ParseResult) -> str:
        """Emit ASP code from HLL AST.

        Args:
            ast: Parsed HLL program

        Returns:
            String containing ASP code

        Raises:
            EmitterError: If input validation fails or AST is invalid
        """
        # Input validation
        if ast is None:
            raise EmitterError("ParseResult cannot be None")

        if not ast.facts and not ast.rules:
            # Empty programs are allowed, just return empty string
            pass

        lines: List[str] = []

        # Header comment
        if ast.world:
            self._validate_identifier(ast.world, "World identifier")
            lines.append(f"% World: {ast.world}")
        if ast.rule_id:
            self._validate_identifier(ast.rule_id, "Rule ID")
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
                    self._validate_identifier(source_type, "Source type")
                    # Source refs are strings, validate them as arguments
                    self._sanitize_argument(source_ref)
                    lines.append(f'makor({ast.rule_id}, {source_type}("{source_ref}")).')

            if ast.madrega:
                self._validate_identifier(ast.madrega, "Madrega value")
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
        """Emit a single fact.

        Args:
            fact: Fact to emit

        Returns:
            String representation of the fact in ASP syntax

        Raises:
            EmitterError: If fact contains invalid characters
        """
        self._validate_identifier(fact.predicate, "Fact predicate")

        if fact.args:
            # Sanitize all arguments
            sanitized_args = [self._sanitize_argument(arg) for arg in fact.args]
            args_str = ", ".join(sanitized_args)
            return f"{fact.predicate}({args_str})."
        return f"{fact.predicate}."

    def _emit_rule(self, rule: Rule) -> str:
        """Emit a single rule.

        Args:
            rule: Rule to emit

        Returns:
            String representation of the rule in ASP syntax

        Raises:
            EmitterError: If rule contains invalid characters
        """
        head = self._emit_atom(rule.head)
        if not rule.body:
            return f"{head}."

        body_parts = [self._emit_atom(lit) for lit in rule.body]
        body = ", ".join(body_parts)
        return f"{head} :- {body}."

    def _emit_atom(self, atom: Atom) -> str:
        """Emit a single atom.

        Args:
            atom: Atom to emit

        Returns:
            String representation of the atom in ASP syntax

        Raises:
            EmitterError: If atom contains invalid characters
        """
        self._validate_identifier(atom.predicate, "Atom predicate")

        prefix = "not " if atom.negated else ""
        if atom.args:
            # Sanitize all arguments
            sanitized_args = [self._sanitize_argument(arg) for arg in atom.args]
            args_str = ", ".join(sanitized_args)
            return f"{prefix}{atom.predicate}({args_str})"
        return f"{prefix}{atom.predicate}"

    def _generate_trace_message(self, rule: Rule, rule_id: str) -> str:
        """Generate a trace message for xclingo2.

        Args:
            rule: Rule to generate trace message for
            rule_id: ID of the rule

        Returns:
            String containing trace message for xclingo2
        """
        head = rule.head
        if head.predicate == "forbidden":
            return f"{rule_id}: action on food is forbidden"
        elif head.predicate == "permitted":
            return f"{rule_id}: action on food is permitted"
        elif head.predicate == "safek":
            return f"{rule_id}: status is uncertain"
        else:
            return f"{rule_id}: {head.predicate} derived"
