# mistaber/cli/__init__.py
"""HSRS Command Line Interface package.

This package provides a Click-based CLI for the Halachic Symbolic Reasoning
System (HSRS). It allows users to query, compare, analyze, and explain
halachic rulings from the command line.

Available Commands:
    query     - Query for atoms matching a pattern
    compare   - Compare query results across multiple worlds
    analyze   - Analyze a scenario (push mode)
    explain   - Generate an explanation for why an atom holds
    machloket - Find disputes between halachic authorities

Usage:
    from mistaber.cli import cli

    # Or use the main() entry point
    from mistaber.cli import main
    main()

Example CLI Usage:
    mistaber --ontology ./mistaber/ontology query "world(X)"
    mistaber -o ./mistaber/ontology -f json compare "status(X, Y)"
"""

from mistaber.cli.main import cli, main

__all__ = ["cli", "main"]
