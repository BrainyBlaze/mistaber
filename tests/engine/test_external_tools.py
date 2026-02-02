# tests/engine/test_external_tools.py

from __future__ import annotations

import os
from pathlib import Path

from mistaber.engine.external_tools import find_tool


def _write_executable(path: Path, content: str) -> None:
    path.write_text(content)
    path.chmod(0o755)


def test_find_tool_prefers_env_override(monkeypatch, tmp_path: Path) -> None:
    tool = tmp_path / "asprin"
    _write_executable(tool, "#!/usr/bin/env bash\necho asprin\n")
    monkeypatch.setenv("MISTABER_ASPRIN_BIN", str(tool))
    assert find_tool("asprin") == str(tool)


def test_find_tool_finds_sibling_next_to_python_executable(tmp_path: Path) -> None:
    venv_bin = tmp_path / "venv" / "bin"
    venv_bin.mkdir(parents=True)
    python = venv_bin / "python"
    python.write_text("#!/usr/bin/env bash\n")
    tool = venv_bin / "xclingo"
    _write_executable(tool, "#!/usr/bin/env bash\necho xclingo\n")

    found = find_tool("xclingo", python_executable=str(python))
    assert found == str(tool)


def test_find_tool_falls_back_to_path(monkeypatch, tmp_path: Path) -> None:
    tool_dir = tmp_path / "bin"
    tool_dir.mkdir()
    tool = tool_dir / "asprin"
    _write_executable(tool, "#!/usr/bin/env bash\necho asprin\n")

    # Ensure PATH contains our tool, even if the python sibling lookup fails.
    monkeypatch.setenv("PATH", str(tool_dir) + os.pathsep + os.environ.get("PATH", ""))
    found = find_tool("asprin", python_executable=str(tmp_path / "nope" / "python"))
    assert found == str(tool)

