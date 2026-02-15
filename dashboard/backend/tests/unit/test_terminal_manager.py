# dashboard/backend/tests/unit/test_terminal_manager.py

from unittest.mock import MagicMock, patch

import pytest

from app.services.terminal_manager import TerminalManager


@pytest.fixture
def terminal_mgr():
    return TerminalManager()


@pytest.fixture
def mock_pty():
    with patch("app.services.terminal_manager.pty") as mock_pty_mod, \
         patch("app.services.terminal_manager.fcntl") as mock_fcntl, \
         patch("app.services.terminal_manager.termios") as mock_termios, \
         patch("app.services.terminal_manager.os") as mock_os:
        mock_pty_mod.openpty.return_value = (10, 11)
        mock_fcntl.fcntl.return_value = 0
        mock_os.environ.copy.return_value = {}
        yield mock_pty_mod


@pytest.fixture
def mock_popen(mock_pty):
    with patch("app.services.terminal_manager.subprocess.Popen") as m:
        proc = MagicMock()
        proc.pid = 12345
        m.return_value = proc
        yield m


def test_terminal_manager_can_be_instantiated():
    from app.services.terminal_manager import TerminalManager

    tm = TerminalManager()
    assert tm is not None


def test_terminal_manager_has_spawn_method():
    from app.services.terminal_manager import TerminalManager

    tm = TerminalManager()
    assert hasattr(tm, "create_attach")
    assert callable(tm.create_attach)


def test_terminal_manager_has_read_write_methods():
    from app.services.terminal_manager import TerminalManager

    tm = TerminalManager()
    assert hasattr(tm, "read")
    assert hasattr(tm, "write")
    assert hasattr(tm, "read_async")


def test_terminal_manager_has_resize_method():
    from app.services.terminal_manager import TerminalManager

    tm = TerminalManager()
    assert hasattr(tm, "resize")


def test_terminal_manager_has_kill_method():
    from app.services.terminal_manager import TerminalManager

    tm = TerminalManager()
    assert hasattr(tm, "detach")


def test_create_attach_with_command_list(terminal_mgr, mock_popen, mock_pty):
    """Command passed as list should be used directly (no bash -c wrapper)."""
    terminal_mgr.create_attach("test-list", command=["claude", "--resume", "abc123"])
    mock_popen.assert_called_once()
    cmd_arg = mock_popen.call_args[0][0]
    assert cmd_arg == ["claude", "--resume", "abc123"]
