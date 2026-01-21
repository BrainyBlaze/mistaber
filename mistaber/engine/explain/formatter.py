"""Human-readable explanation formatting."""

from typing import List
from mistaber.engine.explain.derivation import Derivation


class ExplanationFormatter:
    """Formats derivation trees as human-readable text."""

    def __init__(self, indent: str = "  "):
        self.indent = indent

    def format(self, derivation: Derivation) -> str:
        """
        Format a derivation as human-readable text.

        Args:
            derivation: The derivation to format

        Returns:
            Formatted explanation string
        """
        lines = []
        self._format_derivation(derivation, lines, depth=0)
        return "\n".join(lines)

    def _format_derivation(
        self,
        d: Derivation,
        lines: List[str],
        depth: int
    ) -> None:
        """Recursively format a derivation."""
        prefix = self.indent * depth

        # Header
        lines.append(f"{prefix}CONCLUSION: {d.conclusion}")
        lines.append(f"{prefix}World: {d.world}")

        if d.rule_id:
            lines.append(f"{prefix}Rule: {d.rule_id}")

        if d.madrega:
            madrega_display = {
                "d_oraita": "D'Oraita (Biblical)",
                "d_rabanan": "D'Rabanan (Rabbinic)",
                "minhag": "Minhag (Custom)",
                "chumra": "Chumra (Stringency)"
            }.get(d.madrega, d.madrega)
            lines.append(f"{prefix}Madrega: {madrega_display}")

        if d.certainty != "vadai":
            lines.append(f"{prefix}Certainty: {d.certainty}")

        if d.inherited_from:
            lines.append(f"{prefix}Inherited from: {d.inherited_from}")

        if d.interpretation:
            lines.append(f"{prefix}Interpretation: {d.interpretation}")

        # Sources
        if d.makor:
            lines.append(f"{prefix}Sources:")
            for source in d.makor:
                lines.append(f"{prefix}  - {source}")

        # Premises
        if d.premises:
            lines.append(f"{prefix}Premises:")
            for premise in d.premises:
                self._format_derivation(premise, lines, depth + 1)

        lines.append("")  # Blank line between derivations
