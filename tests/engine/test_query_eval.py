from mistaber.engine.query_eval import compare_atoms, query_atoms


def test_query_atoms_binds_variables() -> None:
    atoms = ["world(base)", "world(mechaber)", "accessible(mechaber,base)"]
    got = query_atoms("world(X)", atoms)
    assert sorted(got, key=lambda r: r["X"]) == [{"X": "base"}, {"X": "mechaber"}]


def test_query_atoms_enforces_constants() -> None:
    atoms = ["world(base)", "world(mechaber)"]
    assert query_atoms("world(rema)", atoms) == []


def test_query_atoms_returns_atom_for_ground_match() -> None:
    atoms = ["world(base)", "world(mechaber)"]
    assert query_atoms("world(base)", atoms) == [{"_atom": "world(base)"}]


def test_query_atoms_supports_wildcard_pattern() -> None:
    atoms = ["world(base)", "world(mechaber)"]
    assert query_atoms("_", atoms) == [{"_atom": "world(base)"}, {"_atom": "world(mechaber)"}]


def test_compare_atoms_groups_by_world_for_non_holds_pattern() -> None:
    atoms = [
        "world(base)",
        "world(mechaber)",
        "world(rema)",
        "holds(issur(achiila,m1,sakana),mechaber)",
        "holds(heter(achiila,m1),rema)",
    ]

    got = compare_atoms("issur(achiila,m1,sakana)", atoms, worlds=["mechaber", "rema"])
    assert got["mechaber"] == [{"_world": "mechaber"}]
    assert got["rema"] == []

