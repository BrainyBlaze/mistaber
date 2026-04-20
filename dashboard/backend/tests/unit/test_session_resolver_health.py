"""Tests for Session GraphQL type health and soft-delete fields."""

import pytest

from app.graphql.enums.health_state import HealthState
from app.graphql.types.session import Session as SessionGQL


def test_session_gql_type_has_health_fields():
    """Session GraphQL type should have health and soft-delete fields."""
    fields = {f.name for f in SessionGQL.__strawberry_definition__.fields}
    assert "health" in fields
    assert "health_detail" in fields
    assert "last_health_check" in fields
    assert "deleted_at" in fields
    assert "deletion_reason" in fields


def test_health_state_enum_wired():
    """health field should be typed as HealthState."""
    hf = next(f for f in SessionGQL.__strawberry_definition__.fields
              if f.name == "health")
    # Strawberry wraps enums in StrawberryEnumDefinition, check wrapped_cls
    assert hf.type.wrapped_cls == HealthState or hf.type == HealthState
