"""Skip GraphQL tests when dashboard dependencies are not installed."""

import pytest

# These tests require strawberry-graphql and the dashboard backend.
# Skip the entire directory when running in the core library CI.
pytest.importorskip("strawberry", reason="strawberry-graphql not installed (dashboard dep)")
