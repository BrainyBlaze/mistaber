"""Tests for World Manager."""

import pytest

from mistaber.engine.kripke.validation import CyclicWorldError
from mistaber.engine.kripke.worlds import WorldManager, WorldNotFoundError


class TestWorldManager:
    """Tests for WorldManager class."""

    def test_add_root_world(self):
        """Can add a root world with no parent."""
        mgr = WorldManager()
        mgr.add_world("base")
        assert "base" in mgr.worlds

    def test_add_child_world(self):
        """Can add a child world with parent."""
        mgr = WorldManager()
        mgr.add_world("base")
        mgr.add_world("mechaber", parent="base")
        assert "mechaber" in mgr.worlds
        assert mgr.get_parents("mechaber") == ["base"]

    def test_add_world_with_missing_parent_raises(self):
        """Adding world with non-existent parent raises error."""
        mgr = WorldManager()
        with pytest.raises(WorldNotFoundError):
            mgr.add_world("mechaber", parent="base")

    def test_get_ancestors(self):
        """get_ancestors returns full inheritance chain."""
        mgr = WorldManager()
        mgr.add_world("base")
        mgr.add_world("rema", parent="base")
        mgr.add_world("ashk_mb", parent="rema")

        ancestors = mgr.get_ancestors("ashk_mb")
        assert ancestors == ["rema", "base"]

    def test_multiple_parents_diamond(self):
        """World can have multiple parents (diamond)."""
        mgr = WorldManager()
        mgr.add_world("base")
        mgr.add_world("mechaber", parent="base")
        mgr.add_world("rema", parent="base")
        mgr.add_world("combined", parents=["mechaber", "rema"])

        parents = mgr.get_parents("combined")
        assert set(parents) == {"mechaber", "rema"}

    def test_cycle_rejected(self):
        """Creating a cycle raises CyclicWorldError."""
        mgr = WorldManager()
        mgr.add_world("a")
        mgr.add_world("b", parent="a")
        with pytest.raises(CyclicWorldError):
            mgr.add_world("a", parent="b")  # Would create cycle

    def test_set_actual_world(self):
        """Can set and get actual world."""
        mgr = WorldManager()
        mgr.add_world("base")
        mgr.add_world("ashk_mb", parent="base")
        mgr.set_actual_world("ashk_mb")
        assert mgr.actual_world == "ashk_mb"

    def test_set_actual_world_not_found_raises(self):
        """Setting non-existent actual world raises error."""
        mgr = WorldManager()
        with pytest.raises(WorldNotFoundError):
            mgr.set_actual_world("nonexistent")
