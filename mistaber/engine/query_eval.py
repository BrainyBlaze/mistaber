"""Evaluate query/compare patterns against a set of model atoms.

This module is clingo-free: it operates on the string form of atoms so it can
be unit tested without the solver installed.
"""

from __future__ import annotations

from typing import Dict, List, Optional, Sequence

from mistaber.engine.asp_pattern import Term, parse_term, term_to_source, unify_terms


def query_atoms(pattern: str, atoms: Sequence[str]) -> List[Dict[str, str]]:
    """Return bindings for atoms matching pattern.

    Contract:
    - Pattern "_" returns every atom as {"_atom": "<atom>"}.
    - If the pattern contains no user variables, matches return {"_atom": "<atom>"}.
    - Otherwise returns a dict of variable bindings (as strings).
    """

    pattern = pattern.strip()
    if pattern == "_":
        return [{"_atom": a} for a in atoms]

    pterm = parse_term(pattern)
    has_vars = _has_vars(pterm)

    out: List[Dict[str, str]] = []
    for atom in atoms:
        cterm = parse_term(atom)
        env = unify_terms(pterm, cterm)
        if env is None:
            continue
        if has_vars:
            out.append(env)
        else:
            out.append({"_atom": term_to_source(cterm)})
    return out


def compare_atoms(
    pattern: str, atoms: Sequence[str], worlds: Optional[Sequence[str]] = None
) -> Dict[str, List[Dict[str, str]]]:
    """Compare pattern results across worlds.

    If pattern is `holds(P, W)` we match it directly.
    Otherwise we match `pattern` against the proposition argument of `holds/2`
    atoms and group by the world argument.
    """

    pattern = pattern.strip()
    pterm = parse_term(pattern)
    is_holds_pattern = pterm.kind == "fun" and pterm.name == "holds" and len(pterm.args) == 2

    if worlds is None:
        worlds = [r["X"] for r in query_atoms("world(X)", atoms) if "X" in r]

    grouped: Dict[str, List[Dict[str, str]]] = {w: [] for w in worlds}

    for atom in atoms:
        cterm = parse_term(atom)
        if cterm.kind != "fun":
            continue

        if is_holds_pattern:
            env = unify_terms(pterm, cterm)
            if env is None:
                continue
            if cterm.name != "holds" or len(cterm.args) != 2:
                continue
            world = term_to_source(cterm.args[1])
            if world not in grouped:
                continue
            grouped[world].append({**env, "_world": world} if env else {"_world": world})
            continue

        # Non-holds pattern: match against holds(Prop, World)
        if cterm.name != "holds" or len(cterm.args) != 2:
            continue
        prop, world_term = cterm.args
        world = term_to_source(world_term)
        if world not in grouped:
            continue
        env = unify_terms(pterm, prop)
        if env is None:
            continue
        grouped[world].append({**env, "_world": world} if env else {"_world": world})

    return grouped


def _has_vars(term: Term) -> bool:
    if term.kind == "var":
        return True
    for a in term.args:
        if _has_vars(a):
            return True
    return False

