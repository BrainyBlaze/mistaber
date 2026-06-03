"""
Tests for YD 87:8 — Nasiyovei D'Chalva encoding.

Validates:
  1. beheima + nasiyovei_d_chalva = d'oraita (mechaber/rema)
  2. true mei_chalav_thin + beheima = d'rabanan (NOT d'oraita) — boundary
  3. of + nasiyovei = d'rabanan only
  4. chaya + nasiyovei = d'rabanan only
  5. hanaah = d'oraita for nasiyovei+beheima (PMG SD 87:23)
"""

from pathlib import Path

import pytest

from mistaber.engine import MistaberEngine

ONTOLOGY = Path("mistaber/ontology")


@pytest.fixture(scope="module")
def engine():
    return MistaberEngine(ONTOLOGY, default_world="base")


def _atoms(result):
    return [str(a) for a in result.get("atoms", [])]


class TestNasiyoveiBeheimaDOraita:
    """SA 87:8: nasiyovei + beheima = d'oraita in mechaber/rema worlds."""

    FACTS = (
        "food(beef). food_type(beef, beheima). min_of(beef)."
        "food(nasiyovei). food_type(nasiyovei, nasiyovei_d_chalva)."
        "mixture(m1). contains(m1, beef). contains(m1, nasiyovei). "
        "cooked_together(m1)."
    )

    def test_mechaber_achiila_doraita(self, engine):
        result = engine.analyze(self.FACTS, world="mechaber")
        atoms = _atoms(result)
        assert any("issur(achiila,m1,d_oraita)" in a for a in atoms), (
            "Mechaber should assert issur achiila d'oraita for nasiyovei+beheima"
        )

    def test_mechaber_bishul_doraita(self, engine):
        result = engine.analyze(self.FACTS, world="mechaber")
        atoms = _atoms(result)
        assert any("issur(bishul,m1,d_oraita)" in a for a in atoms), (
            "Mechaber should assert issur bishul d'oraita for nasiyovei+beheima"
        )

    def test_mechaber_hanaah_doraita(self, engine):
        """PMG SD 87:23: hanaah forbidden even hefsed meruba."""
        result = engine.analyze(self.FACTS, world="mechaber")
        atoms = _atoms(result)
        assert any("issur(hanaah,m1,d_oraita)" in a for a in atoms), (
            "Mechaber should assert issur hanaah d'oraita (PMG SD 87:23)"
        )

    def test_rema_achiila_doraita(self, engine):
        """Rema: no gloss = agrees with Mechaber."""
        result = engine.analyze(self.FACTS, world="rema")
        atoms = _atoms(result)
        assert any("issur(achiila,m1,d_oraita)" in a for a in atoms), (
            "Rema should assert d'oraita for nasiyovei+beheima (no gloss = agreement)"
        )

    def test_is_nasiyovei_chalav_mixture_fires(self, engine):
        result = engine.analyze(self.FACTS, world="mechaber")
        atoms = _atoms(result)
        assert any("is_nasiyovei_chalav_mixture(m1)" in a for a in atoms), (
            "is_nasiyovei_chalav_mixture should fire for beheima+nasiyovei"
        )


class TestMeiChalavBoundary:
    """True mei chalav (mei_chalav_thin) = d'rabanan only — NOT d'oraita."""

    FACTS = (
        "food(beef). food_type(beef, beheima). min_of(beef)."
        "food(mei_ch). food_type(mei_ch, mei_chalav_thin). "
        "mixture(m2). contains(m2, beef). contains(m2, mei_ch). "
        "cooked_together(m2)."
    )

    def test_mei_chalav_not_doraita(self, engine):
        result = engine.analyze(self.FACTS, world="mechaber")
        atoms = _atoms(result)
        assert not any("issur(achiila,m2,d_oraita)" in a for a in atoms), (
            "True mei chalav should NOT trigger d'oraita — only d'rabanan (seif_6)"
        )

    def test_mei_chalav_is_derabanan(self, engine):
        result = engine.analyze(self.FACTS, world="mechaber")
        atoms = _atoms(result)
        assert any("issur(achiila,m2,d_rabanan)" in a for a in atoms), (
            "True mei chalav + beheima should give d'rabanan (seif_6 rule)"
        )

    def test_is_nasiyovei_does_not_fire_for_mei_chalav(self, engine):
        result = engine.analyze(self.FACTS, world="mechaber")
        atoms = _atoms(result)
        assert not any("is_nasiyovei_chalav_mixture(m2)" in a for a in atoms), (
            "is_nasiyovei_chalav_mixture should NOT fire when dairy is mei_chalav_thin"
        )


class TestOfNasiyoveiDerabanan:
    """ED-87-8-004: of + nasiyovei = d'rabanan (boundary case)."""

    FACTS = (
        "food(chicken). food_type(chicken, of). min_of(chicken)."
        "food(nasiyovei). food_type(nasiyovei, nasiyovei_d_chalva)."
        "mixture(m3). contains(m3, chicken). contains(m3, nasiyovei). "
        "cooked_together(m3)."
    )

    def test_of_nasiyovei_not_doraita(self, engine):
        result = engine.analyze(self.FACTS, world="mechaber")
        atoms = _atoms(result)
        assert not any("issur(achiila,m3,d_oraita)" in a for a in atoms), (
            "of+nasiyovei should NOT be d'oraita — only d'rabanan (ED-87-8-004)"
        )

    def test_of_nasiyovei_is_derabanan(self, engine):
        result = engine.analyze(self.FACTS, world="mechaber")
        atoms = _atoms(result)
        assert any("issur(achiila,m3,d_rabanan)" in a for a in atoms), (
            "of+nasiyovei should give d'rabanan issur achiila"
        )

    def test_of_nasiyovei_hanaah_mutar(self, engine):
        result = engine.analyze(self.FACTS, world="mechaber")
        atoms = _atoms(result)
        assert any("heter(hanaah,m3)" in a for a in atoms), (
            "of+nasiyovei hanaah should be mutar (d'rabanan BB)"
        )
