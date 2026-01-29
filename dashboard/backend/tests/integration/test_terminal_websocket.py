# dashboard/backend/tests/integration/test_terminal_websocket.py
import pytest
import sys
sys.path.insert(0, '/home/dev/prj/hsrs')


def test_terminal_websocket_endpoint_exists():
    from dashboard.api.main import app
    # Check that a /ws/terminal route exists
    routes = [r.path for r in app.routes]
    assert any("/terminal" in r for r in routes), f"No terminal route found in {routes}"
