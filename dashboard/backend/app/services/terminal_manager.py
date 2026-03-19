# dashboard/backend/app/services/terminal_manager.py
"""Terminal manager using direct PTY shells for Claude Code sessions.

Architecture:
- Each session gets a direct PTY subprocess
- On disconnect, the PTY stays alive (process keeps running)
- On reconnect, the WebSocket re-attaches to the existing PTY
- Only when a session is explicitly closed (or process exits) is the PTY killed
"""

import asyncio
import fcntl
import logging
import os
import pty
import select
import signal
import struct
import subprocess
import termios
from dataclasses import dataclass
from typing import Optional, Union

logger = logging.getLogger(__name__)


@dataclass
class AttachHandle:
    """A PTY handle to a subprocess for one WebSocket connection."""

    pid: int
    master_fd: int
    active: bool = True

    def is_alive(self) -> bool:
        """Check if the underlying process is still running."""
        if not self.active:
            return False
        try:
            pid, status = os.waitpid(self.pid, os.WNOHANG)
            if pid != 0:
                # Process has exited
                self.active = False
                return False
            return True
        except (ChildProcessError, OSError):
            self.active = False
            return False

    def close(self):
        """Kill the process and close the PTY."""
        if not self.active:
            return
        self.active = False
        try:
            os.kill(self.pid, signal.SIGTERM)
        except (ProcessLookupError, OSError):
            pass
        try:
            os.waitpid(self.pid, os.WNOHANG)
        except (ChildProcessError, OSError):
            pass
        try:
            os.close(self.master_fd)
        except OSError:
            pass


class TerminalManager:
    """Manages terminal sessions via direct PTY subprocesses."""

    def __init__(self):
        self._handles: dict[str, AttachHandle] = {}

    def ensure_session(
        self,
        session_id: str,
        cwd: Optional[str] = None,
        command: Optional[Union[str, list]] = None,
        rows: int = 24,
        cols: int = 80,
    ) -> bool:
        """No-op — session created in create_attach.

        Returns True (always 'new' since we spawn fresh each time).
        """
        return True

    def get_active_handle(self, session_id: str) -> Optional[AttachHandle]:
        """Return an existing live handle, or None if no live handle exists.

        Cleans up dead handles automatically.
        """
        handle = self._handles.get(session_id)
        if handle is None:
            return None
        if handle.is_alive():
            return handle
        # Process died — clean up the stale handle
        logger.info(f"Process for {session_id} has exited, cleaning up stale handle")
        self._handles.pop(session_id, None)
        try:
            os.close(handle.master_fd)
        except OSError:
            pass
        return None

    def create_attach(
        self,
        session_id: str,
        rows: int = 24,
        cols: int = 80,
        cwd: Optional[str] = None,
        command: Optional[Union[str, list]] = None,
        extra_env: Optional[dict] = None,
    ) -> AttachHandle:
        """Spawn a process directly via PTY."""
        old_handle = self._handles.pop(session_id, None)
        if old_handle:
            old_handle.close()

        # Fallback to /app if cwd doesn't exist
        worktree_missing = False
        if cwd and not os.path.isdir(cwd):
            logger.warning(f"CWD {cwd} does not exist, falling back to /app")
            worktree_missing = True
            cwd = "/app"

        master_fd, slave_fd = pty.openpty()
        winsize = struct.pack("HHHH", rows, cols, 0, 0)
        fcntl.ioctl(slave_fd, termios.TIOCSWINSZ, winsize)

        env = os.environ.copy()
        env["TERM"] = "xterm-256color"
        env["COLORTERM"] = "truecolor"
        env["LANG"] = "en_US.UTF-8"
        if extra_env:
            env.update(extra_env)
        if worktree_missing:
            env["WORKTREE_MISSING"] = "1"

        if command:
            cmd = command if isinstance(command, list) else ["bash", "-c", command]
        else:
            cmd = ["bash"]

        proc = subprocess.Popen(
            cmd,
            stdin=slave_fd,
            stdout=slave_fd,
            stderr=slave_fd,
            cwd=cwd,
            env=env,
            start_new_session=True,
            close_fds=True,
        )
        os.close(slave_fd)

        flags = fcntl.fcntl(master_fd, fcntl.F_GETFL)
        fcntl.fcntl(master_fd, fcntl.F_SETFL, flags | os.O_NONBLOCK)

        handle = AttachHandle(pid=proc.pid, master_fd=master_fd)
        self._handles[session_id] = handle
        logger.info(f"Spawned shell for {session_id} (pid={proc.pid}, cmd={command or 'bash'})")
        return handle

    def write(self, session_id: str, data: bytes) -> bool:
        """Write data to the attach handle."""
        handle = self._handles.get(session_id)
        if not handle or not handle.active:
            return False
        try:
            os.write(handle.master_fd, data)
            return True
        except OSError:
            handle.active = False
            return False

    def read(self, session_id: str, timeout: float = 0.05) -> Optional[bytes]:
        """Read from attach handle (blocking with timeout)."""
        handle = self._handles.get(session_id)
        if not handle or not handle.active:
            return None
        try:
            r, _, _ = select.select([handle.master_fd], [], [], timeout)
            if r:
                try:
                    return os.read(handle.master_fd, 65536)
                except BlockingIOError:
                    return None
        except OSError:
            handle.active = False
        return None

    async def read_async(self, session_id: str) -> Optional[bytes]:
        """Async read from attach handle."""
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(None, self.read, session_id)

    def resize(self, session_id: str, rows: int, cols: int) -> bool:
        """Resize the PTY."""
        handle = self._handles.get(session_id)
        if handle and handle.active:
            try:
                winsize = struct.pack("HHHH", rows, cols, 0, 0)
                fcntl.ioctl(handle.master_fd, termios.TIOCSWINSZ, winsize)
                os.kill(handle.pid, signal.SIGWINCH)
                return True
            except Exception:
                pass
        return False

    def detach(self, session_id: str):
        """Close the attach handle (kills the process)."""
        handle = self._handles.pop(session_id, None)
        if handle:
            handle.close()
            logger.info(f"Killed session {session_id}")

    async def cleanup(self):
        """Close all attach handles."""
        for session_id in list(self._handles.keys()):
            self.detach(session_id)


# Singleton instance
terminal_manager = TerminalManager()
