# dashboard/backend/tests/integration/test_terminal_websocket.py
from app.main import app


def test_terminal_websocket_endpoint_exists():
    routes = [r.path for r in app.routes]
    assert any("/terminal" in r for r in routes), f"No terminal route found in {routes}"
