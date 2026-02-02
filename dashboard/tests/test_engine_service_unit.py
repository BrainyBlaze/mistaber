"""Unit tests for EngineService that do not require clingo."""


def test_get_atom_count_uses_engine_atoms() -> None:
    from dashboard.api.services.engine_service import EngineService

    class DummyEngine:
        def atoms(self):  # noqa: ANN001 - test double
            return ["a", "b", "c"]

        def query(self, pattern, policy=None):  # noqa: ANN001 - test double
            raise AssertionError("get_atom_count should not call query()")

    service = EngineService.__new__(EngineService)
    service._engine = DummyEngine()  # type: ignore[attr-defined]

    assert service.get_atom_count() == 3

