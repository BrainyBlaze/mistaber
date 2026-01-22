# mistaber/engine/config.py
"""Runtime configuration for HsrsEngine."""

from dataclasses import dataclass, field
from typing import Dict, List


@dataclass
class EngineConfig:
    """
    Runtime configuration for HsrsEngine.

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
        facts.append(f'config_world("{self.world}").')

        # Context configuration
        facts.append(f'config_context("{self.context}").')

        # Safek resolution
        facts.append(f'config_safek_resolution("{self.safek_resolution}").')

        # Policy parameters
        for key, value in self.policy.items():
            facts.append(f'config_policy("{key}", "{value}").')

        # Interpretation precedence (index = priority, higher = wins)
        for i, comm in enumerate(self.interpretation_precedence):
            facts.append(f'config_interp_precedence("{comm}", {i + 1}).')

        return "\n".join(facts)
