# dashboard/backend/tests/unit/test_health_state_enum.py
from app.graphql.enums.health_state import HealthState


def test_health_state_values():
    assert {m.value for m in HealthState} == {
        "healthy",
        "stale",
        "missing_worktree",
        "missing_branch",
        "unrecoverable",
        "deleted",
    }
