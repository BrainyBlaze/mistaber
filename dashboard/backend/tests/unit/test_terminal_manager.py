# dashboard/backend/tests/unit/test_terminal_manager.py

from unittest.mock import MagicMock, patch

import pytest
from app.services.terminal_manager import TerminalManager


@pytest.fixture
def terminal_mgr():
    return TerminalManager()


@pytest.fixture
def mock_pty():
    with (
        patch("app.services.terminal_manager.pty") as mock_pty_mod,
        patch("app.services.terminal_manager.fcntl") as mock_fcntl,
        patch("app.services.terminal_manager.termios"),
        patch("app.services.terminal_manager.os") as mock_os,
    ):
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


class TestGetActiveHandle:
    """Tests for PTY persistence across WebSocket disconnects."""

    def test_returns_none_when_no_handle(self, terminal_mgr):
        """No handle stored → returns None."""
        assert terminal_mgr.get_active_handle("nonexistent") is None

    def test_returns_handle_when_process_alive(self, terminal_mgr, mock_popen):
        """Returns the existing handle when the process is still running."""
        handle = terminal_mgr.create_attach("s1", command=["bash"])
        with patch.object(handle, "is_alive", return_value=True):
            result = terminal_mgr.get_active_handle("s1")
            assert result is handle
            assert result.pid == 12345

    def test_returns_none_and_cleans_up_when_process_dead(self, terminal_mgr, mock_popen):
        """Returns None and removes the stale handle when process has exited."""
        handle = terminal_mgr.create_attach("s1", command=["bash"])
        with patch.object(handle, "is_alive", return_value=False):
            with patch("app.services.terminal_manager.os.close"):
                result = terminal_mgr.get_active_handle("s1")
                assert result is None
        # Handle was cleaned up
        assert "s1" not in terminal_mgr._handles


class TestAttachHandleIsAlive:
    """Tests for AttachHandle.is_alive() process liveness check."""

    def test_alive_when_process_running(self):
        from app.services.terminal_manager import AttachHandle

        handle = AttachHandle(pid=99999, master_fd=10)
        with patch("app.services.terminal_manager.os.waitpid", return_value=(0, 0)):
            assert handle.is_alive() is True
            assert handle.active is True

    def test_dead_when_process_exited(self):
        from app.services.terminal_manager import AttachHandle

        handle = AttachHandle(pid=99999, master_fd=10)
        with patch("app.services.terminal_manager.os.waitpid", return_value=(99999, 0)):
            assert handle.is_alive() is False
            assert handle.active is False

    def test_dead_when_already_inactive(self):
        from app.services.terminal_manager import AttachHandle

        handle = AttachHandle(pid=99999, master_fd=10, active=False)
        assert handle.is_alive() is False
