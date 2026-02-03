# dashboard/backend/app/services/terminal_manager.py
import fcntl
import os
import pty
import select
import signal
import struct
import termios
import asyncio
import re
from typing import Optional
from dataclasses import dataclass


@dataclass
class TerminalSession:
    pid: int
    master_fd: int
    active: bool = True


class TerminalManager:
    """Manages PTY sessions for embedded terminal."""

    MAX_BUFFER_SIZE = 10 * 1024  # 10KB should be enough for session ID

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

            # Set controlling terminal (TIOCSCTTY)
            try:
                fcntl.ioctl(slave_fd, termios.TIOCSCTTY, 0)
            except (OSError, AttributeError):
                pass  # Some systems don't support TIOCSCTTY

            os.dup2(slave_fd, 0)
            os.dup2(slave_fd, 1)
            os.dup2(slave_fd, 2)
            os.close(master_fd)
            os.close(slave_fd)

            # Set terminal environment
            env = os.environ.copy()
            env['TERM'] = 'xterm-256color'
            env['COLORTERM'] = 'truecolor'
            env['LANG'] = 'en_US.UTF-8'

            # Change to working directory if specified
            if cwd:
                os.chdir(cwd)
            os.execvpe(command, [command] + args, env)
        else:
            # Parent process
            os.close(slave_fd)

            # Make master_fd non-blocking
            flags = fcntl.fcntl(master_fd, fcntl.F_GETFL)
            fcntl.fcntl(master_fd, fcntl.F_SETFL, flags | os.O_NONBLOCK)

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
        """Read available data from terminal session (non-blocking)."""
        session = self._sessions.get(session_id)
        if not session or not session.active:
            return None

        try:
            r, _, _ = select.select([session.master_fd], [], [], timeout)
            if r:
                # Non-blocking read with larger buffer for rich TUI output
                try:
                    return os.read(session.master_fd, 65536)
                except BlockingIOError:
                    return None
        except OSError:
            # Check if process is still alive
            if not self.is_alive(session_id):
                session.active = False
        return None

    def is_alive(self, session_id: str) -> bool:
        """Check if terminal session is still alive using waitpid."""
        session = self._sessions.get(session_id)
        if not session:
            return False
        try:
            # Use waitpid with WNOHANG to check without blocking
            pid, status = os.waitpid(session.pid, os.WNOHANG)
            if pid == 0:
                # Process still running
                return True
            else:
                # Process has exited
                session.active = False
                return False
        except ChildProcessError:
            # Process already reaped or doesn't exist
            session.active = False
            return False
        except OSError:
            session.active = False
            return False

    async def read_async(self, session_id: str) -> Optional[bytes]:
        """Async read from terminal session."""
        loop = asyncio.get_running_loop()
        return await loop.run_in_executor(None, self.read, session_id)

    def resize(self, session_id: str, rows: int, cols: int) -> bool:
        """Resize terminal window and send SIGWINCH."""
        session = self._sessions.get(session_id)
        if not session or not session.active:
            return False

        try:
            winsize = struct.pack('HHHH', rows, cols, 0, 0)
            fcntl.ioctl(session.master_fd, termios.TIOCSWINSZ, winsize)
            # Send SIGWINCH to notify the process of the resize
            os.kill(session.pid, signal.SIGWINCH)
            return True
        except Exception:
            return False

    def kill(self, session_id: str) -> bool:
        """Kill terminal session gracefully (SIGTERM then SIGKILL)."""
        session = self._sessions.get(session_id)
        if not session:
            return False

        try:
            # Try graceful termination first
            try:
                os.kill(session.pid, signal.SIGTERM)
                # Give the process a short time to exit gracefully
                for _ in range(10):  # 100ms total
                    pid, _ = os.waitpid(session.pid, os.WNOHANG)
                    if pid != 0:
                        break
                    import time
                    time.sleep(0.01)
                else:
                    # Process didn't exit, force kill
                    os.kill(session.pid, signal.SIGKILL)
                    os.waitpid(session.pid, 0)
            except (ChildProcessError, OSError):
                pass  # Process already exited

            os.close(session.master_fd)
            session.active = False
            del self._sessions[session_id]
            return True
        except Exception:
            return False

    async def capture_claude_session_id(self, session_id: str, timeout: float = 15.0) -> Optional[str]:
        """Read terminal output looking for Claude session ID.

        Claude outputs session info on startup. Look for pattern like:
        "Session: abc123-def456-..."
        """
        if session_id not in self._sessions:
            return None

        pattern = re.compile(r'(?:Session|session):\s*([a-fA-F0-9-]{36})', re.IGNORECASE)
        loop = asyncio.get_running_loop()
        start_time = loop.time()
        buffer = b""

        while (loop.time() - start_time) < timeout:
            data = await self.read_async(session_id)
            if data:
                buffer += data
                if len(buffer) > self.MAX_BUFFER_SIZE:
                    buffer = buffer[-self.MAX_BUFFER_SIZE:]
                text = buffer.decode("utf-8", errors="ignore")
                match = pattern.search(text)
                if match:
                    return match.group(1)
            await asyncio.sleep(0.1)

        return None

    async def cleanup(self):
        """Clean up all terminal sessions."""
        for session_id in list(self._sessions.keys()):
            self.kill(session_id)


# Singleton instance
terminal_manager = TerminalManager()
