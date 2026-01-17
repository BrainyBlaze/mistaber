"""Safek policy definitions and resolution."""

from enum import Enum
from typing import Dict, Optional


class SafekResolution(Enum):
    """Resolution strategy for safek."""
    L_CHUMRA = "l_chumra"  # Stringent
    L_KULA = "l_kula"      # Lenient


class SafekPolicy:
    """
    Manages safek resolution policies.

    Default policies:
    - d_oraita: l_chumra (safek d'oraita l'chumra)
    - d_rabanan: l_kula (safek d'rabanan l'kula)
    - sfek_sfeika: l_kula (double doubt is lenient)
    """

    DEFAULT_POLICIES: Dict[str, SafekResolution] = {
        "d_oraita": SafekResolution.L_CHUMRA,
        "d_rabanan": SafekResolution.L_KULA,
        "minhag": SafekResolution.L_KULA,
        "chumra": SafekResolution.L_KULA,
        "sfek_sfeika": SafekResolution.L_KULA,
    }

    def __init__(self, overrides: Optional[Dict[str, SafekResolution]] = None):
        """
        Initialize with optional policy overrides.

        Args:
            overrides: Dict mapping madrega to resolution
        """
        self._policies = self.DEFAULT_POLICIES.copy()
        if overrides:
            self._policies.update(overrides)

    def resolve(self, madrega: str) -> SafekResolution:
        """
        Get resolution strategy for a given madrega.

        Args:
            madrega: Obligation level (d_oraita, d_rabanan, etc.)

        Returns:
            SafekResolution strategy

        Raises:
            ValueError: If madrega is unknown
        """
        if madrega not in self._policies:
            raise ValueError(f"Unknown madrega: {madrega}")
        return self._policies[madrega]

    def set_policy(self, madrega: str, resolution: SafekResolution) -> None:
        """Set policy for a specific madrega."""
        self._policies[madrega] = resolution
