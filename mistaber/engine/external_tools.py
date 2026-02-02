"""Helpers for locating external ASP tools (asprin, xclingo, etc.).

These tools are often installed as console scripts in the active virtualenv.
When invoking pytest via an absolute path (e.g. `.venv/bin/pytest`), the
virtualenv's `bin/` directory is not guaranteed to be on `PATH`, so naive
`subprocess.run(["asprin", ...])` checks can incorrectly conclude the tool is
missing.

This module provides a small, testable lookup that prefers:
1) An explicit env var override (e.g. `MISTABER_ASPRIN_BIN`)
2) The directory next to the current Python executable (venv `bin/`/`Scripts/`)
3) The user's `PATH` (`shutil.which`)
"""

from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path
from typing import Optional


def find_tool(name: str, *, python_executable: Optional[str] = None) -> Optional[str]:
    """Return an absolute path to an external tool, or None if not found.

    Args:
        name: Executable base name (e.g. "asprin", "xclingo")
        python_executable: Override for testability. Defaults to sys.executable.

    Env var override:
        If `MISTABER_<NAME>_BIN` is set and points to an existing file, it is used.
        Example: `MISTABER_ASPRIN_BIN=/opt/asprin/asprin`.
    """
    name = name.strip()
    if not name:
        return None

    env_var = f"MISTABER_{name.upper()}_BIN"
    override = os.environ.get(env_var)
    if override:
        p = Path(override).expanduser()
        if p.is_file():
            return str(p)

    # NOTE: In many virtualenvs, `bin/python` is a symlink to the system Python.
    # Using `resolve()` would follow that symlink and incorrectly search `/usr/bin`
    # instead of the virtualenv's `bin/` directory where console scripts live.
    py = Path(python_executable or sys.executable).absolute()
    bin_dir = py.parent

    candidates = [bin_dir / name]
    if os.name == "nt":
        # Windows console_script wrappers.
        candidates.extend(
            [
                bin_dir / f"{name}.exe",
                bin_dir / f"{name}.cmd",
                bin_dir / f"{name}.bat",
                bin_dir / f"{name}-script.py",
            ]
        )

    for cand in candidates:
        if _is_executable(cand):
            return str(cand)

    which = shutil.which(name)
    return which


def _is_executable(path: Path) -> bool:
    if not path.is_file():
        return False
    if os.name == "nt":
        return True
    return os.access(path, os.X_OK)
