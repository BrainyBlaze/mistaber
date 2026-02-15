# dashboard/backend/tests/unit/test_terminal_manager.py


def test_terminal_manager_can_be_instantiated():
    from app.services.terminal_manager import TerminalManager

    tm = TerminalManager()
    assert tm is not None


def test_terminal_manager_has_spawn_method():
    from app.services.terminal_manager import TerminalManager

    tm = TerminalManager()
    assert hasattr(tm, "create_attach")
    assert callable(tm.create_attach)


def test_terminal_manager_has_read_write_methods():
    from app.services.terminal_manager import TerminalManager

    tm = TerminalManager()
    assert hasattr(tm, "read")
    assert hasattr(tm, "write")
    assert hasattr(tm, "read_async")


def test_terminal_manager_has_resize_method():
    from app.services.terminal_manager import TerminalManager

    tm = TerminalManager()
    assert hasattr(tm, "resize")


def test_terminal_manager_has_kill_method():
    from app.services.terminal_manager import TerminalManager

    tm = TerminalManager()
    assert hasattr(tm, "detach")
