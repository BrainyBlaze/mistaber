"""Certainty propagation through derivation chains."""

from enum import IntEnum
from typing import List, TYPE_CHECKING

if TYPE_CHECKING:
    from mistaber.engine.explain.derivation import Derivation


class Certainty(IntEnum):
    """Certainty levels with ordering."""
    SFEK_SFEIKA = 1  # Double doubt (most lenient)
    SAFEK = 2        # Single doubt
    VADAI = 3        # Certain


class CertaintyPropagator:
    """
    Propagates certainty through derivation chains.

    Rules:
    - All vadai premises -> vadai conclusion
    - Any safek premise -> safek conclusion
    - Two independent safek premises -> sfek_sfeika
    """

    def compute_certainty(
        self,
        premises: List["Derivation"],
        independent_doubts: bool = False
    ) -> Certainty:
        """
        Compute certainty of conclusion from premises.

        Args:
            premises: List of premise derivations
            independent_doubts: If True and multiple safeks, produce sfek_sfeika

        Returns:
            Computed certainty level
        """
        if not premises:
            return Certainty.VADAI

        # Count safek premises
        safek_count = sum(
            1 for p in premises
            if p.certainty == "safek" or p.certainty == Certainty.SAFEK
        )

        sfek_sfeika_count = sum(
            1 for p in premises
            if p.certainty == "sfek_sfeika" or p.certainty == Certainty.SFEK_SFEIKA
        )

        # Any sfek_sfeika propagates
        if sfek_sfeika_count > 0:
            return Certainty.SFEK_SFEIKA

        # Two independent safeks -> sfek_sfeika
        if safek_count >= 2 and independent_doubts:
            return Certainty.SFEK_SFEIKA

        # Any safek -> safek
        if safek_count > 0:
            return Certainty.SAFEK

        return Certainty.VADAI
