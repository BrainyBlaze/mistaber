"""Entrypoint for running xclingo with Mistaber compatibility patches.

This is executed in a subprocess via:
  python -m mistaber.engine._xclingo_runner <xclingo-args>

We patch xclingo in-process (for clingo AST compatibility) before delegating to
xclingo's CLI main.
"""

from __future__ import annotations

import sys


def main() -> int:
    # Apply compatibility patches before importing the rest of xclingo.
    from mistaber.engine.xclingo_compat import ensure_xclingo_compat

    ensure_xclingo_compat()

    import xclingo.__main__ as xmain

    # Make xclingo believe it's running as its own CLI.
    sys.argv = ["xclingo", *sys.argv[1:]]
    return int(xmain.main() or 0)


if __name__ == "__main__":
    raise SystemExit(main())

