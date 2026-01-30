# dashboard/backend/app/services/terminal_manager.py
import fcntl
import os
import pty
import select
import struct
import termios
import asyncio
from typing import Optional
from dataclasses import dataclass


@dataclass
class TerminalSession:
    pid: int
    master_fd: int
    active: bool = True


class TerminalManager:
    """Manages PTY sessions for embedded terminal."""

    def __init__(self):
        self._sessions: dict[str, TerminalSession] = {}

    def spawn_shell(
        self,
        session_id: str,
        command: str = "bash",
        args: list[str] = None,
        cwd: str = None,
        rows: int = 24,
        cols: int = 80
    ) -> TerminalSession:
        """Spawn a new PTY shell session."""
        if args is None:
            args = []

        master_fd, slave_fd = pty.openpty()

        # Set initial terminal size BEFORE fork
        winsize = struct.pack('HHHH', rows, cols, 0, 0)
        fcntl.ioctl(slave_fd, termios.TIOCSWINSZ, winsize)

        pid = os.fork()
        if pid == 0:
            # Child process
            os.setsid()
            os.dup2(slave_fd, 0)
            os.dup2(slave_fd, 1)
            os.dup2(slave_fd, 2)
            os.close(master_fd)
            os.close(slave_fd)

            # Set terminal environment
            os.environ['TERM'] = 'xterm-256color'
            os.environ['COLORTERM'] = 'truecolor'
            os.environ['LANG'] = 'en_US.UTF-8'

            # Change to working directory if specified
            if cwd:
                os.chdir(cwd)
            os.execvp(command, [command] + args)
        else:
            # Parent process
            os.close(slave_fd)
            session = TerminalSession(pid=pid, master_fd=master_fd)
            self._sessions[session_id] = session
            return session

    def write(self, session_id: str, data: bytes) -> bool:
        """Write data to terminal session."""
        session = self._sessions.get(session_id)
        if not session or not session.active:
            return False
        try:
            os.write(session.master_fd, data)
            return True
        except OSError:
            session.active = False
            return False

    def read(self, session_id: str, timeout: float = 0.05) -> Optional[bytes]:
        """Read available data from terminal session."""
        session = self._sessions.get(session_id)
        if not session or not session.active:
            return None

        try:
            r, _, _ = select.select([session.master_fd], [], [], timeout)
            if r:
                # Read larger buffer for rich TUI output
                return os.read(session.master_fd, 65536)
        except OSError as e:
            # Check if process is still alive
            try:
                os.kill(session.pid, 0)
            except OSError:
                session.active = False
        return None

    def is_alive(self, session_id: str) -> bool:
        """Check if terminal session is still alive."""
        session = self._sessions.get(session_id)
        if not session:
            return False
        try:
            os.kill(session.pid, 0)
            return True
        except OSError:
            session.active = False
            return False

    async def read_async(self, session_id: str) -> Optional[bytes]:
        """Async read from terminal session."""
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(None, self.read, session_id)

    def resize(self, session_id: str, rows: int, cols: int) -> bool:
        """Resize terminal window."""
        session = self._sessions.get(session_id)
        if not session or not session.active:
            return False

        try:
            winsize = struct.pack('HHHH', rows, cols, 0, 0)
            fcntl.ioctl(session.master_fd, termios.TIOCSWINSZ, winsize)
            return True
        except Exception:
            return False

    def kill(self, session_id: str) -> bool:
        """Kill terminal session."""
        session = self._sessions.get(session_id)
        if not session:
            return False

        try:
            os.kill(session.pid, 9)
            os.close(session.master_fd)
            session.active = False
            del self._sessions[session_id]
            return True
        except Exception:
            return False
