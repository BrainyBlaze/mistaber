# dashboard/backend/app/graphql/resolvers/files.py
"""Resolvers for file system queries - lists ontology files."""

import os
from pathlib import Path
from typing import List, Optional

from app.graphql.types.files import OntologyFile, FileType


def _find_ontology_root() -> Path:
    """Find the ontology directory by traversing up to project root."""
    current = Path(__file__).resolve().parent

    for _ in range(10):
        # Check if we're in a worktree
        ontology = current / "mistaber" / "ontology"
        if ontology.exists():
            return ontology

        # Check for .git file (worktree indicator)
        git_path = current / ".git"
        if git_path.exists() and git_path.is_file():
            content = git_path.read_text().strip()
            if content.startswith("gitdir:"):
                main_git = Path(content.split(":", 1)[1].strip())
                main_repo = main_git.parent.parent.parent
                ontology = main_repo / "mistaber" / "ontology"
                if ontology.exists():
                    return ontology

        parent = current.parent
        if parent == current:
            break
        current = parent

    # Fallback
    return Path(__file__).parent.parent.parent.parent.parent / "mistaber" / "ontology"


ONTOLOGY_ROOT = _find_ontology_root()


def _build_file_tree(path: Path, base_path: Path, max_depth: int = 5, current_depth: int = 0) -> Optional[OntologyFile]:
    """Recursively build file tree from directory."""
    if current_depth > max_depth:
        return None

    if not path.exists():
        return None

    name = path.name
    relative_path = str(path.relative_to(base_path))

    if path.is_file():
        # Only include relevant file types
        if not name.endswith(('.lp', '.yaml', '.yml', '.md')):
            return None

        return OntologyFile(
            name=name,
            path=relative_path,
            file_type=FileType.FILE,
            size=path.stat().st_size,
            extension=path.suffix[1:] if path.suffix else None,
            children=None,
        )

    if path.is_dir():
        # Skip hidden directories and __pycache__
        if name.startswith('.') or name == '__pycache__':
            return None

        children = []
        for child in sorted(path.iterdir(), key=lambda p: (p.is_file(), p.name.lower())):
            child_node = _build_file_tree(child, base_path, max_depth, current_depth + 1)
            if child_node:
                children.append(child_node)

        # Skip empty directories
        if not children:
            return None

        return OntologyFile(
            name=name,
            path=relative_path,
            file_type=FileType.DIRECTORY,
            size=None,
            extension=None,
            children=children,
        )

    return None


def get_ontology_files(subpath: Optional[str] = None) -> List[OntologyFile]:
    """
    Get ontology files as a tree structure.

    Args:
        subpath: Optional subdirectory to list (e.g., "corpus", "base")

    Returns:
        List of OntologyFile nodes representing the file tree
    """
    root = ONTOLOGY_ROOT
    if subpath:
        root = root / subpath

    if not root.exists():
        return []

    result = []
    for child in sorted(root.iterdir(), key=lambda p: (p.is_file(), p.name.lower())):
        node = _build_file_tree(child, ONTOLOGY_ROOT)
        if node:
            result.append(node)

    return result


def get_file_content(path: str) -> Optional[str]:
    """
    Get content of a file.

    Args:
        path: Relative path within ontology directory

    Returns:
        File content as string, or None if not found
    """
    file_path = ONTOLOGY_ROOT / path

    # Security: ensure path doesn't escape ontology root
    try:
        file_path = file_path.resolve()
        if not str(file_path).startswith(str(ONTOLOGY_ROOT.resolve())):
            return None
    except Exception:
        return None

    if not file_path.exists() or not file_path.is_file():
        return None

    try:
        return file_path.read_text(encoding='utf-8')
    except Exception:
        return None
