# dashboard/backend/app/services/terminal_manager.py
"""Terminal manager using tmux for persistent, reconnectable sessions.

Architecture:
- Each session gets a tmux session (persists across backend restarts)
- Each WebSocket connection creates a `tmux attach` PTY handle
- On disconnect, the attach dies but tmux session lives on
- On reconnect, new attach gets full screen content immediately
"""
import fcntl
import logging
import os
import pty
import select
import struct
import subprocess
import signal
import termios
import asyncio
from typing import Optional
from dataclasses import dataclass, field

logger = logging.getLogger(__name__)


@dataclass
class AttachHandle:
    """A PTY handle to a `tmux attach` process for one WebSocket connection."""
    pid: int
    master_fd: int
    active: bool = True

    def close(self):
        """Kill the attach process and close the PTY."""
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
    """Manages terminal sessions via tmux.

    tmux sessions persist across:
    - Page refreshes (WebSocket reconnect)
    - Backend restarts (tmux is independent)
    - Network disconnections
    """

    def __init__(self):
        self._handles: dict[str, AttachHandle] = {}

    @staticmethod
    def _tmux_session_exists(session_name: str) -> bool:
        """Check if a tmux session exists."""
        result = subprocess.run(
            ["tmux", "has-session", "-t", session_name],
            capture_output=True,
        )
        return result.returncode == 0

    @staticmethod
    def _create_tmux_session(session_name: str, cwd: str = None, rows: int = 24, cols: int = 80):
        """Create a new detached tmux session."""
        cmd = [
            "tmux", "new-session",
            "-d",  # detached
            "-s", session_name,
            "-x", str(cols),
            "-y", str(rows),
        ]
        if cwd:
            cmd.extend(["-c", cwd])
        env = os.environ.copy()
        env["TERM"] = "xterm-256color"
        subprocess.run(cmd, env=env, check=True)
        logger.info(f"Created tmux session: {session_name} (cwd={cwd})")

    @staticmethod
    def _send_tmux_keys(session_name: str, keys: str):
        """Send keys to a tmux session (for initial command)."""
        subprocess.run(
            ["tmux", "send-keys", "-t", session_name, keys, "Enter"],
            check=True,
        )

    def ensure_session(
        self,
        session_id: str,
        cwd: str = None,
        command: str = None,
        rows: int = 24,
        cols: int = 80,
    ) -> bool:
        """Ensure a tmux session exists, create if needed.

        Returns True if session was newly created.
        """
        if self._tmux_session_exists(session_id):
            logger.info(f"tmux session {session_id} already exists, reattaching")
            return False

        self._create_tmux_session(session_id, cwd=cwd, rows=rows, cols=cols)
        if command:
            self._send_tmux_keys(session_id, command)
        return True

    def is_alive(self, session_id: str) -> bool:
        """Check if a tmux session is alive."""
        return self._tmux_session_exists(session_id)

    def create_attach(self, session_id: str, rows: int = 24, cols: int = 80) -> AttachHandle:
        """Create a PTY running `tmux attach` for a WebSocket connection.

        Each WebSocket gets its own attach handle. When the WebSocket
        disconnects, the handle is closed but the tmux session lives on.
        """
        # Close any existing handle for this session
        old_handle = self._handles.pop(session_id, None)
        if old_handle:
            old_handle.close()

        master_fd, slave_fd = pty.openpty()

        # Set terminal size
        winsize = struct.pack("HHHH", rows, cols, 0, 0)
        fcntl.ioctl(slave_fd, termios.TIOCSWINSZ, winsize)

        env = os.environ.copy()
        env["TERM"] = "xterm-256color"
        env["COLORTERM"] = "truecolor"
        env["LANG"] = "en_US.UTF-8"

        proc = subprocess.Popen(
            ["tmux", "attach", "-t", session_id],
            stdin=slave_fd,
            stdout=slave_fd,
            stderr=slave_fd,
            env=env,
            start_new_session=True,
            close_fds=True,
        )
        os.close(slave_fd)

        # Make master_fd non-blocking
        flags = fcntl.fcntl(master_fd, fcntl.F_GETFL)
        fcntl.fcntl(master_fd, fcntl.F_SETFL, flags | os.O_NONBLOCK)

        handle = AttachHandle(pid=proc.pid, master_fd=master_fd)
        self._handles[session_id] = handle
        logger.info(f"Created tmux attach for {session_id} (pid={proc.pid})")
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
        """Resize the tmux session and the attach PTY."""
        try:
            # Resize the tmux window (affects all attached clients)
            subprocess.run(
                ["tmux", "resize-window", "-t", session_id, "-x", str(cols), "-y", str(rows)],
                capture_output=True,
            )
        except Exception:
            pass

        # Also resize the attach PTY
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
        """Close the attach handle (tmux session stays alive)."""
        handle = self._handles.pop(session_id, None)
        if handle:
            handle.close()
            logger.info(f"Detached from tmux session {session_id}")

    def kill(self, session_id: str) -> bool:
        """Kill tmux session entirely."""
        self.detach(session_id)
        try:
            subprocess.run(
                ["tmux", "kill-session", "-t", session_id],
                capture_output=True,
            )
            logger.info(f"Killed tmux session {session_id}")
            return True
        except Exception:
            return False

    def spawn_shell(self, session_id: str, command: str = "bash", cwd: str = None, rows: int = 24, cols: int = 80):
        """Backwards-compatible: ensure tmux session + create attach handle."""
        self.ensure_session(session_id, cwd=cwd, rows=rows, cols=cols)
        return self.create_attach(session_id, rows=rows, cols=cols)

    async def cleanup(self):
        """Close all attach handles (tmux sessions stay alive)."""
        for session_id in list(self._handles.keys()):
            self.detach(session_id)


# Singleton instance
terminal_manager = TerminalManager()
