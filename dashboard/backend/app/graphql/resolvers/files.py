# dashboard/backend/app/graphql/resolvers/files.py
"""Resolvers for file system queries - lists project files from multiple roots."""

import os
from pathlib import Path
from typing import List, Optional

from app.graphql.types.files import FileType, OntologyFile

# File extensions to include (all source files)
ALLOWED_EXTENSIONS = {
    ".lp",
    ".hll",
    ".yaml",
    ".yml",
    ".md",
    ".py",
    ".lark",
}

# Directories to always skip
SKIP_DIRS = {"__pycache__", ".git", ".pytest_cache", "node_modules", ".mypy_cache"}

# Static roots: id -> subdirectory under mistaber/
STATIC_ROOTS = {
    "ontology": "mistaber/ontology",
    "corpus": "mistaber/corpus",
    "dsl": "mistaber/dsl",
    "engine": "mistaber/engine",
}


def _find_main_repo_root() -> Path:
    """Find the main (non-worktree) repo root.

    Worktrees have a .git *file* pointing back to the main repo's
    .git/worktrees/<name>.  We follow that pointer so that security
    checks allow paths under any sibling worktree (e.g. session
    worktrees under .worktrees/sessions/).
    """
    current = Path(__file__).resolve().parent
    for _ in range(10):
        git_path = current / ".git"
        if git_path.exists():
            if git_path.is_file():
                # Worktree — follow pointer to main repo
                content = git_path.read_text().strip()
                if content.startswith("gitdir:"):
                    main_git = Path(content.split(":", 1)[1].strip())
                    main_repo = main_git.parent.parent.parent
                    if main_repo.is_dir():
                        return main_repo
            elif git_path.is_dir():
                return current
        parent = current.parent
        if parent == current:
            break
        current = parent
    return Path(__file__).resolve().parent.parent.parent.parent.parent


# In Docker, MISTABER_ONTOLOGY=/app/mistaber/ontology → repo root is /app
_ont = os.environ.get("MISTABER_ONTOLOGY")
REPO_ROOT = Path(_ont).parent.parent if _ont else _find_main_repo_root()


def _build_file_tree(
    path: Path, base_path: Path, max_depth: int = 20, current_depth: int = 0
) -> Optional[OntologyFile]:
    """Recursively build file tree from directory."""
    if current_depth > max_depth:
        return None

    if not path.exists():
        return None

    name = path.name

    if path.is_file():
        if path.suffix not in ALLOWED_EXTENSIONS:
            return None

        return OntologyFile(
            name=name,
            path=str(path.relative_to(base_path)),
            file_type=FileType.FILE,
            size=path.stat().st_size,
            extension=path.suffix[1:] if path.suffix else None,
            children=None,
        )

    if path.is_dir():
        if name in SKIP_DIRS or name.startswith("."):
            return None

        children = []
        try:
            entries = sorted(path.iterdir(), key=lambda p: (p.is_file(), p.name.lower()))
        except PermissionError:
            return None

        for child in entries:
            child_node = _build_file_tree(child, base_path, max_depth, current_depth + 1)
            if child_node:
                children.append(child_node)

        if not children:
            return None

        return OntologyFile(
            name=name,
            path=str(path.relative_to(base_path)),
            file_type=FileType.DIRECTORY,
            size=None,
            extension=None,
            children=children,
        )

    return None


def _list_root(root_path: Path, base_path: Path) -> List[OntologyFile]:
    """List files under a root directory."""
    if not root_path.exists():
        return []

    result = []
    try:
        entries = sorted(root_path.iterdir(), key=lambda p: (p.is_file(), p.name.lower()))
    except PermissionError:
        return []

    for child in entries:
        node = _build_file_tree(child, base_path)
        if node:
            result.append(node)

    return result


def get_ontology_files(subpath: Optional[str] = None) -> List[OntologyFile]:
    """
    Get project files as a tree structure.

    Args:
        subpath: Which root to list. One of:
            - "ontology", "corpus", "dsl", "engine" (static roots)
            - "artifacts:<worktree_path>" (session artifacts, e.g. "artifacts:.worktrees/sessions/yd-89/")
            - "worktree:<worktree_path>/<subdir>" (worktree project files, e.g. "worktree:.worktrees/sessions/yd-89/corpus")
            - None (returns all 4 static roots as top-level entries)

    Returns:
        List of OntologyFile nodes representing the file tree
    """
    # Session artifacts: "artifacts:/path/to/worktree"
    if subpath and subpath.startswith("artifacts:"):
        worktree_rel = subpath[len("artifacts:") :]
        artifacts_dir = REPO_ROOT / worktree_rel / ".mistaber-artifacts"
        if not artifacts_dir.exists():
            return []
        # Security: verify path is under project root
        try:
            resolved = artifacts_dir.resolve()
            if not str(resolved).startswith(str(REPO_ROOT.resolve())):
                return []
        except Exception:
            return []
        return _list_root(artifacts_dir, artifacts_dir)

    # Worktree files: "worktree:<worktree_path>/<subdir>"
    # e.g. "worktree:.worktrees/sessions/yd-89/corpus"
    #   -> worktree_rel=".worktrees/sessions/yd-89", sub_dir="corpus"
    #   -> target = REPO_ROOT / .worktrees/sessions/yd-89 / mistaber / corpus
    if subpath and subpath.startswith("worktree:"):
        rest = subpath[len("worktree:") :]
        # rsplit on last "/" to separate worktree path from subdirectory
        if "/" in rest:
            worktree_rel, sub_dir = rest.rsplit("/", 1)
        else:
            worktree_rel, sub_dir = rest, ""
        target = REPO_ROOT / worktree_rel / "mistaber"
        if sub_dir:
            target = target / sub_dir
        if not target.exists():
            return []
        # Security: verify path is under project root
        try:
            resolved = target.resolve()
            if not str(resolved).startswith(str(REPO_ROOT.resolve())):
                return []
        except Exception:
            return []
        return _list_root(target, target)

    # Single static root
    if subpath and subpath in STATIC_ROOTS:
        root_path = REPO_ROOT / STATIC_ROOTS[subpath]
        return _list_root(root_path, root_path)

    # Legacy: subpath within ontology (backwards compat)
    if subpath:
        root_path = REPO_ROOT / "mistaber" / "ontology" / subpath
        base_path = REPO_ROOT / "mistaber" / "ontology"
        if root_path.exists():
            return _list_root(root_path, base_path)
        return []

    # No subpath: return all static roots as top-level entries
    result = []
    for root_id, rel_path in STATIC_ROOTS.items():
        root_path = REPO_ROOT / rel_path
        if root_path.exists():
            children = _list_root(root_path, root_path)
            result.append(
                OntologyFile(
                    name=root_id,
                    path=rel_path,
                    file_type=FileType.DIRECTORY,
                    size=None,
                    extension=None,
                    children=children if children else None,
                )
            )
    return result


def get_file_content(path: str) -> Optional[str]:
    """
    Get content of a file.

    Args:
        path: Relative path within the project (e.g., "mistaber/ontology/base/sorts.lp")
              or an absolute path under the repo root (for session artifact files).

    Returns:
        File content as string, or None if not found
    """
    p = Path(path)
    file_path = p if p.is_absolute() else REPO_ROOT / path

    # Security: ensure path doesn't escape repo root
    try:
        file_path = file_path.resolve()
        if not str(file_path).startswith(str(REPO_ROOT.resolve())):
            return None
    except Exception:
        return None

    # Security: reject symlinks in the path chain
    check_path = file_path
    repo_resolved = REPO_ROOT.resolve()
    while check_path != repo_resolved:
        if check_path.is_symlink():
            return None
        parent = check_path.parent
        if parent == check_path:
            break
        check_path = parent

    if not file_path.exists() or not file_path.is_file():
        return None

    # Check extension
    if file_path.suffix not in ALLOWED_EXTENSIONS:
        return None

    try:
        return file_path.read_text(encoding="utf-8")
    except Exception:
        return None
