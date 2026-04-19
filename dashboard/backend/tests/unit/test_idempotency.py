"""POST idempotency cache."""

from app.middleware.idempotency import IdempotencyCache


def test_cache_miss_then_hit():
    c = IdempotencyCache(maxsize=100, ttl_sec=60)
    assert c.get(("s", "k")) is None
    c.set(("s", "k"), (201, b'{"ok":true}'))
    assert c.get(("s", "k")) == (201, b'{"ok":true}')


def test_cache_expires_after_ttl(monkeypatch):
    import app.middleware.idempotency as mod

    t = [1000.0]
    monkeypatch.setattr(mod.time, "monotonic", lambda: t[0])
    c = mod.IdempotencyCache(maxsize=100, ttl_sec=60)
    c.set(("s", "k"), (201, b"v"))
    t[0] = 1070.0
    assert c.get(("s", "k")) is None


def test_cache_evicts_lru():
    c = IdempotencyCache(maxsize=2, ttl_sec=60)
    c.set(("s", "a"), (201, b"a"))
    c.set(("s", "b"), (201, b"b"))
    c.set(("s", "c"), (201, b"c"))  # should evict ("s", "a")
    assert c.get(("s", "a")) is None
    assert c.get(("s", "b")) == (201, b"b")
    assert c.get(("s", "c")) == (201, b"c")


def test_cache_access_updates_recency():
    c = IdempotencyCache(maxsize=2, ttl_sec=60)
    c.set(("s", "a"), (201, b"a"))
    c.set(("s", "b"), (201, b"b"))
    _ = c.get(("s", "a"))  # touch a, so b is now oldest
    c.set(("s", "c"), (201, b"c"))  # should evict b, not a
    assert c.get(("s", "a")) == (201, b"a")
    assert c.get(("s", "b")) is None
    assert c.get(("s", "c")) == (201, b"c")
