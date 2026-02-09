# mistaber/engine/config.py
"""Runtime configuration for MistaberEngine."""

from dataclasses import dataclass, field
from typing import Dict, List


def _is_asp_ident(value: str) -> bool:
    """Return True if value is a safe, unquoted ASP identifier."""
    if not value:
        return False
    if not ("a" <= value[0] <= "z"):
        return False
    for ch in value[1:]:
        if ch.isalnum() or ch == "_":
            continue
        return False
    return True


def _require_asp_ident(value: str, *, field_name: str) -> str:
    if not _is_asp_ident(value):
        raise ValueError(
            f"{field_name} must be a lowercase ASP identifier (letters/digits/_), got: {value!r}"
        )
    return value


@dataclass
class EngineConfig:
    """
    Runtime configuration for MistaberEngine.

    Attributes:
        world: Default world for queries
        interpretation_precedence: Ordered list of commentators (first = lowest priority)
        safek_resolution: How to resolve doubt ("madrega", "chumra", "kula")
        context: Normative context ("lechatchila", "bediavad")
        policy: Policy parameter overrides
    """

    world: str = "base"
    interpretation_precedence: List[str] = field(default_factory=lambda: ["taz", "shach"])
    safek_resolution: str = "madrega"
    context: str = "lechatchila"
    policy: Dict[str, str] = field(
        default_factory=lambda: {
            "safek_issur": "strict",
            "shiur_system": "chazon_ish",
            "minhag_region": "ashkenaz",
        }
    )

    def to_asp_facts(self) -> str:
        """
        Convert configuration to ASP facts for solver injection.

        Returns:
            String of ASP facts
        """
        facts = []

        # World configuration
        facts.append(f"config_world({_require_asp_ident(self.world, field_name='world')}).")

        # Context configuration
        facts.append(f"config_context({_require_asp_ident(self.context, field_name='context')}).")

        # Safek resolution
        facts.append(
            "config_safek_resolution("
            f"{_require_asp_ident(self.safek_resolution, field_name='safek_resolution')}"
            ")."
        )

        # Policy parameters
        for key in sorted(self.policy.keys()):
            value = self.policy[key]
            facts.append(
                "config_policy("
                f"{_require_asp_ident(key, field_name='policy key')},"
                f" {_require_asp_ident(value, field_name='policy value')}"
                ")."
            )

        # Interpretation precedence (index = priority, higher = wins)
        for i, comm in enumerate(self.interpretation_precedence):
            facts.append(
                "config_interp_precedence("
                f"{_require_asp_ident(comm, field_name='interpretation_precedence')}, {i + 1}"
                ")."
            )

        return "\n".join(facts)
